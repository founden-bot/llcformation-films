import sys,os,concurrent.futures as cf
from plan import *
sys.path.insert(1,os.environ['TMPDIR']+'/st')
import importlib.util
s=importlib.util.spec_from_file_location('sttts',os.environ['TMPDIR']+'/st/tts.py'); m=importlib.util.module_from_spec(s)
sys.modules_plan=sys.modules.pop('plan'); sys.path.insert(0,os.environ['TMPDIR']+'/st'); s.loader.exec_module(m); m.T=T
with cf.ThreadPoolExecutor(6) as ex: print(sum(ex.map(m.one,[('ALL',k,t) for k,t in SEGS])),'credits')
