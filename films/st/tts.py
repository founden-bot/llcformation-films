import re,json,os,base64,subprocess,sys,time,concurrent.futures as cf,urllib.request
from plan import *
FF=T+'/../ff/node_modules/ffmpeg-static/ffmpeg'
def spoken(s): return re.sub(r'\s+',' ',re.sub(r'\[([^|\]]*)\|([^\]]*)\]',r'\2',s)).strip()
def one(a):
    c,k,t=a; t=spoken(t); out=f"{T}/audio/{c}-{k}.mp3"; key=out[:-3]+'txt'
    if os.path.exists(out) and os.path.exists(key) and open(key).read()==t: return 0
    for i in range(4):
        try:
            q=urllib.request.Request(f"{os.environ['FOUNDEN_BACKEND_URL']}/enterprise/companies/{os.environ['FOUNDEN_COMPANY_ID']}/tools/suprsonic/tts",data=json.dumps({'text':t}).encode(),headers={'Authorization':'Bearer '+os.environ['FOUNDEN_API_TOKEN'],'Content-Type':'application/json'})
            d=json.load(urllib.request.urlopen(q,timeout=90)); open(out,'wb').write(base64.b64decode(d['data']['audio_base64'])); open(key,'w').write(t); return d.get('founden',{}).get('credits',0)
        except Exception as e: err=e; time.sleep(3*(i+1))
    print('FAILED',c,k,err,flush=True); return 0
if __name__=='__main__':
    jobs=[(c,k,t) for c in (sys.argv[1:] or ORDER) for k,t in segs(c)]; n=0; cr=0
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(one,jobs):
            n+=1; cr+=r
            if n%50==0: print(n,'of',len(jobs),cr,'credits',time.strftime('%H:%M:%S'),flush=True)
    print('done',n,cr,'credits',flush=True)
