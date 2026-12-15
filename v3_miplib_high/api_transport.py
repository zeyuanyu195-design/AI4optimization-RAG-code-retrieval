"""Same retry/timeout parameters; preserve stream progress and diagnostic details."""
import contextlib
import contextvars
import json
import re
import time
import uuid
from pathlib import Path
import runtime as rt

LOG=contextvars.ContextVar('api_diagnostics',default=None)

@contextlib.contextmanager
def diagnostics(path):
    token=LOG.set(Path(path))
    try:yield
    finally:LOG.reset(token)

def redact(text,key=''):
    text=str(text)
    if key:text=text.replace(key,'[REDACTED]')
    text=re.sub(r'sk-[A-Za-z0-9_-]+','[REDACTED]',text)
    return re.sub(r'(https?://)[^\s/@]+:[^\s/@]+@',r'\1[REDACTED]@',text)

def read_stream(stream,checkpoint=None):
    content=[];reasoning=[];meta={};finish=None;done=False;last=0.;chunks=0
    def snapshot():
        return dict(meta,object='chat.completion',stream_complete=done,
                    choices=[{'index':0,'finish_reason':finish,'message':{'role':'assistant','content':''.join(content),'reasoning_content':''.join(reasoning)}}])
    try:
        for line in stream:
            line=line.decode('utf-8').strip()
            if not line.startswith('data:'):continue
            data=line[5:].strip()
            if data=='[DONE]':done=True;break
            try:chunk=json.loads(data)
            except json.JSONDecodeError:raise rt.TransientAPI('Malformed streaming event') from None
            chunks+=1
            if 'error' in chunk:raise rt.TransientAPI('Server streaming error: '+str(chunk['error']))
            for key in ['id','model','created','system_fingerprint']:
                if key in chunk:meta[key]=chunk[key]
            if chunk.get('usage') is not None:meta['usage']=chunk['usage']
            for choice in chunk.get('choices',[]):
                if choice.get('index',0)!=0:continue
                delta=choice.get('delta',{})
                if delta.get('content'):content.append(delta['content'])
                if delta.get('reasoning_content'):reasoning.append(delta['reasoning_content'])
                if choice.get('finish_reason') is not None:finish=choice['finish_reason']
            if checkpoint and time.monotonic()-last>=10:
                checkpoint(dict(snapshot(),received_chunks=chunks));last=time.monotonic()
        if not done or finish is None:raise rt.TransientAPI('Incomplete streaming response: DONE='+str(done)+', finish_reason='+str(finish))
        if finish in ['aborted','insufficient_system_resource']:raise rt.TransientAPI('Server interrupted generation: '+finish)
        result=snapshot();result.pop('stream_complete')
        return result
    finally:
        if checkpoint:checkpoint(dict(snapshot(),received_chunks=chunks))

def call_api(payload,key):
    folder=LOG.get()
    invocation=str(time.time_ns())+'_'+uuid.uuid4().hex[:8]
    for attempt in range(3):
        if rt.API_STOP.is_set():raise rt.FatalAPI('Requests stopped after a fatal API error')
        prefix=folder/(invocation+f'_{attempt+1}') if folder else None
        started=time.monotonic()
        checkpoint=(lambda value:rt.save(prefix.with_suffix('.partial.json'),value)) if prefix else None
        try:
            req=rt.urllib.request.Request('https://api.deepseek.com/chat/completions',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            with rt.urllib.request.urlopen(req,timeout=600) as stream:
                response=read_stream(stream,checkpoint) if payload.get('stream') else json.load(stream)
            if prefix:rt.save(prefix.with_suffix('.json'),{'status':'complete','attempt':attempt+1,'seconds':time.monotonic()-started,'request_hash':rt.digest(payload),'response_id':response.get('id')})
            return response
        except (rt.urllib.error.URLError,TimeoutError,ConnectionError,rt.http.client.HTTPException,rt.TransientAPI,UnicodeDecodeError,json.JSONDecodeError) as exc:
            http_status=exc.code if isinstance(exc,rt.urllib.error.HTTPError) else None
            retryable=http_status is None or http_status in [402,408,429] or http_status>=500
            detail={'status':'api_error','attempt':attempt+1,'exception_type':type(exc).__name__,
                    'message':redact(exc,key)[:2000],'reason_type':type(getattr(exc,'reason',None)).__name__,
                    'reason':redact(getattr(exc,'reason',''),key)[:1000],'http_status':http_status,
                    'retryable':retryable,'seconds':time.monotonic()-started,'request_hash':rt.digest(payload),
                    'partial_response_path':str(prefix.with_suffix('.partial.json')) if prefix else None}
            if prefix:rt.save(prefix.with_suffix('.json'),detail)
            message=f"{detail['exception_type']}: {detail['message']} (attempt {attempt+1}/3)"
            if not retryable:
                rt.API_STOP.set();raise rt.FatalAPI(message) from None
            if attempt==2:raise rt.TransientAPI(message) from None
        rt.time.sleep(2**(attempt+1))
