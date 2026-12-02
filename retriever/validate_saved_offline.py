"""Replay the real pipeline while forbidding API and credential access."""
import sys
from unittest.mock import patch
import runtime as rt
import evaluate as ev
if __name__=='__main__':
    sys.argv=['evaluate.py','--offline-replay','--retry-api-errors','--output',str(rt.ROOT/'runs/full194')]
    with patch.object(rt,'get_key',side_effect=AssertionError('No key access')), \
         patch.object(rt,'call_api',side_effect=AssertionError('No API')), \
         patch.object(rt.urllib.request,'urlopen',side_effect=AssertionError('No network')):
        ev.main()
