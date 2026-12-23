# build.py [films]: times every scene from its narration -> films/<k>.json and out/<name>.srt
import re,subprocess,json,os,sys
from words import L,T
from tts import spoken,FF,secs
NAME={k:('llcformation-free-llc-real-cost' if k=='free' else f'llcformation-{k}-llc-cost') for k in L}
def srt(ts): h=int(ts//3600);m=int(ts%3600//60);s=ts%60;return f"{h:02}:{m:02}:{int(s):02},{int(round((s%1)*1000))%1000:03}"
def film(l):
    x=L[l];t0=0;S=[];subs=[]
    for k in x['order']:
        d=secs(f"{T}/audio/{l}-{k}.mp3");J=json.load(open(f"{T}/audio/{l}-{k}.json"));sp=' '.join(J['pieces']);p=-1;at=[]
        def when(p):
            q=0
            for t,(a,b) in zip(J['pieces'],J['at']):
                if p<q+len(t)+1: return round(.3+a+b*max(0,p-q)/len(t),2)
                q+=len(t)+1
        for m in x['marks'][k]: p=sp.index(spoken(m,'en'),p+1);at.append(when(p))
        S.append(dict(k=k,start=round(t0,3),dur=d,at=at));cap=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',x[k]);lines=[];cur=''
        for w in cap.split(' '):
            if len(cur)+len(w)>78 or (len(cur)>34 and re.search(r'[.?:]$',cur)): lines.append(cur);cur=w
            else: cur=(cur+' '+w).strip()
        lines.append(cur);n=sum(map(len,lines));u=t0+.3
        for q in lines: e=u+d*len(q)/n;subs.append((u,e-.04,q));u=e
        t0+=.3+d+(.5 if k!='end' else 3.4)
    fig=dict(x['fig'],zero=x['nums'].get('plan')==0);F=dict(kind=x['kind'],name=x['name'],segs=S,total=round(t0,3),fig=fig,opens=x['opens'],shot=l,only={'stripe-atlas':'Next to the other services','firstbase':'Both states, next to the other services'}.get(l))
    json.dump(F,open(f"{T}/films/{l}.json",'w'),ensure_ascii=False)
    open(f"{T}/out/{NAME[l]}.srt",'w').write('\n'.join(f"{i+1}\n{srt(a)} --> {srt(b)}\n{q}\n" for i,(a,b,q) in enumerate(subs)));return F
if __name__=='__main__':
    for l in (sys.argv[1:] or L): F=film(l);print(l,F['total'],[(s['k'],round(s['start']),s['at']) for s in F['segs']])
