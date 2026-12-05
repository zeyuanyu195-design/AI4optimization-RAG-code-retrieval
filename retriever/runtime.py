"""Shared API transport, model validation and HiGHS solver for v2."""
import argparse,collections,hashlib,json,math,os,random,re,sys,time,urllib.request,urllib.error
import http.client,threading,warnings
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RAG=ROOT.parent/'LP_MILP_RAG_600_五要素增补检索版_20261113'
CORPUS=ROOT.parent/'data/corpus_v3.jsonl'
CACHE=Path('E:/codex/2026-11-06/new-chat/outputs/lp_milp_rag/data/model_cache')

def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8');tmp.replace(p)
def parse_response(s):
 s=s.strip()
 if s.startswith('```'):s=re.sub(r'^```(?:json)?\s*|\s*```$','',s)
 return json.loads(s)
def finite(v):
 if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):raise ValueError('Expected finite number')
 return float(v)
def solve(d,limit=1800):
 import numpy as np
 from scipy.optimize import Bounds,LinearConstraint,milp
 from scipy.sparse import coo_matrix
 vs=d['variables'];rs=d['constraints'];ob=d['objective'];n=len(vs)
 if not 0<n<=20000 or len(rs)>100000:raise ValueError('Model size limit')
 names=[v['name'] for v in vs]
 if len(set(names))!=n or any(not isinstance(x,str) for x in names):raise ValueError('Duplicate/invalid names')
 ix={v:i for i,v in enumerate(names)};lb=[];ub=[];integ=[]
 for v in vs:
  if v['type'] not in ['continuous','integer','binary']:raise ValueError('Unknown domain')
  lo=-np.inf if v['lb'] is None else finite(v['lb']);hi=np.inf if v['ub'] is None else finite(v['ub'])
  if v['type']=='binary' and (lo!=0 or hi!=1):raise ValueError('Binary bounds must be0,1')
  if lo>hi:raise ValueError('Reversed bounds')
  lb.append(lo);ub.append(hi);integ.append(int(v['type']!='continuous'))
 c=np.zeros(n)
 for name,value in ob['coefficients'].items():c[ix[name]]=finite(value)
 if ob['sense'] not in ['min','max']:raise ValueError('Unknown objective sense')
 constant=finite(ob['constant']);ii=[];jj=[];aa=[];rl=[];ru=[]
 for i,r in enumerate(rs):
  rhs=finite(r['rhs']);sense=r['sense']
  if sense not in ['<=','>=','=']:raise ValueError('Unknown constraint sense')
  for name,v in r['coefficients'].items():ii.append(i);jj.append(ix[name]);aa.append(finite(v))
  rl.append(rhs if sense in ['>=','='] else -np.inf);ru.append(rhs if sense in ['<=','='] else np.inf)
 A=coo_matrix((aa,(ii,jj)),shape=(len(rs),n)).tocsc();sign=1 if ob['sense']=='min' else -1
 started=time.monotonic()
 # scipy forwards this native HiGHS option; each process owns one solver thread.
 with warnings.catch_warnings():
  warnings.filterwarnings('ignore',message="Unrecognized options detected:.*threads.*",category=RuntimeWarning)
  res=milp(sign*c,integrality=integ,bounds=Bounds(lb,ub),constraints=LinearConstraint(A,rl,ru),options={'time_limit':float(limit),'mip_rel_gap':0,'threads':1})
 out={'solver_status':int(res.status),'solver_message':str(res.message),'optimal':res.status==0,'objective':None,'solver':'SciPy/HiGHS','threads':1,'time_limit_seconds':limit,'elapsed_seconds':time.monotonic()-started,'worker_pid':os.getpid()}
 if res.x is not None:
  x=res.x;activity=A@x;rv=float(max(np.max(np.maximum(np.asarray(rl)-activity,0),initial=0),np.max(np.maximum(activity-np.asarray(ru),0),initial=0)));bv=float(max(np.max(np.maximum(np.asarray(lb)-x,0)),np.max(np.maximum(x-np.asarray(ub),0))));iv=float(max((abs(x[i]-round(x[i])) for i,t in enumerate(integ) if t),default=0));obj=float(c@x+constant)
  scaled=np.maximum(np.maximum(np.asarray(rl)-activity,activity-np.asarray(ru)),0)<=1e-6+1e-7*(1+abs(A)@abs(x))
  out.update(objective=obj,solution=dict(zip(names,map(float,x))),max_row_violation=rv,max_bound_violation=bv,max_integer_violation=iv,vector_valid=bool(np.all(scaled) and bv<=1e-5 and iv<=1e-5))
 return out
def grade(result,gold):return bool(result.get('optimal') and result.get('vector_valid') and abs(result['objective']-gold)<=max(0.01,1e-6*abs(gold)))
class FatalAPI(Exception):pass
class TransientAPI(RuntimeError):pass
API_STOP=threading.Event()

def read_stream(stream):
 from api_transport import read_stream as implementation
 return implementation(stream)
def call_api(payload,key):
 from api_transport import call_api as implementation
 return implementation(payload,key)

def get_key(path):
 s=os.environ.get('DEEPSEEK_API_KEY') or path.read_text(encoding='utf-8-sig').strip()
 if not re.fullmatch(r'sk-[A-Za-z0-9_-]+',s):raise ValueError('Key file must contain exactly the API key; contents are never logged.')
 return s
