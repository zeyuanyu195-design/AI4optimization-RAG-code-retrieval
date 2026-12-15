"""Request-bound cache; explicit, auditable compatibility for migrated paid reviews."""
from pathlib import Path
import runtime as rt
from api_transport import diagnostics

class MissingCachedResponse(RuntimeError):pass

class ResponseCache:
    def __init__(self,root,key=None,offline=False):
        self.root=Path(root);self.key=key;self.offline=offline

    def get(self,request,path):
        path=Path(path);rel=path.relative_to(self.root)
        receipt=self.root/'cache_receipts'/rel
        wire=self.root/'cache_requests'/rel
        expected=rt.digest(request)
        if path.exists():
            if receipt.exists():
                record=rt.read(receipt)
                if record['compatible_request_hash']!=expected or record['response_sha256']!=rt.sha(path):
                    raise ValueError('Cached request/response fingerprint mismatch: '+str(rel))
            elif wire.exists() and rt.digest(rt.read(wire))==expected:
                # API response was saved just before a crash writing its receipt.
                rt.save(receipt,{'compatible_request_hash':expected,'wire_request_hash':expected,'response_sha256':rt.sha(path),'origin':'recovered_after_response_commit'})
            else:raise ValueError('Unbound cache: refusing to reuse a response without its request: '+str(rel))
            return rt.read(path)
        if self.offline:raise MissingCachedResponse('Missing saved response: '+str(rel))
        if wire.exists() and rt.digest(rt.read(wire))!=expected:raise ValueError('Request changed: '+str(rel))
        rt.save(wire,request)
        with diagnostics(self.root/'api_attempts'/rel.parent/rel.stem):
            response=rt.call_api(request,self.key)
        rt.save(path,response)  # Paid response is committed before local interpretation.
        rt.save(receipt,{'compatible_request_hash':expected,'wire_request_hash':expected,'response_sha256':rt.sha(path),'origin':'fresh_api'})
        return response
