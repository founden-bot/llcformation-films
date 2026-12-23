# build.py [langs]: times every scene from its narration -> films/<l>.json and out/<name>.srt
import re,subprocess,json,os,sys
from words import L,T
from tts import spoken,K
FF=T+'/../ff/node_modules/ffmpeg-static/ffmpeg'
NAME=dict(en='llcformation-us-llc-cost-living-abroad',es='llcformation-costo-llc-si-vives-fuera',de='llcformation-us-llc-gruenden-kosten',fr='llcformation-creer-llc-usa-cout',it='llcformation-aprire-llc-america-costo')
def secs(p):
    e=subprocess.run([FF,'-hide_banner','-i',p],capture_output=True,text=True).stderr;h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',e).groups();return int(h)*3600+int(m)*60+float(s)
def srt(ts): h=int(ts//3600);m=int(ts%3600//60);s=ts%60;return f"{h:02}:{m:02}:{int(s):02},{int(round((s%1)*1000))%1000:03}"
def film(l):
    x=L[l];t=x['t'];M=x['money'];t0=0;S=[];subs=[]
    for k in K:
        d=secs(f"{T}/audio/{l}-{k}.mp3");J=json.load(open(f"{T}/audio/{l}-{k}.json"));sp=' '.join(J['pieces']);p=-1;at=[]
        def when(p):
            q=0
            for t,(a,b) in zip(J['pieces'],J['at']):
                if p<q+len(t)+1: return round(.3+a+b*max(0,p-q)/len(t),2)
                q+=len(t)+1
        for m in x['marks'][k]: p=sp.index(spoken(m,l),p+1);at.append(when(p))
        S.append(dict(k=k,start=round(t0,3),dur=d,at=at))
        cap=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',x[k]);lines=[];cur=''
        for w in cap.split(' '):
            if len(cur)+len(w)>78 or (len(cur)>34 and re.search(r'[.?:]$',cur)): lines.append(cur);cur=w
            else: cur=(cur+' '+w).strip()
        lines.append(cur);n=sum(map(len,lines));u=t0+.3
        for q in lines: e=u+d*len(q)/n;subs.append((u,e-.04,q));u=e
        t0+=.3+d+(.5 if k!='end' else 3.4)
    assert 160+4*209==996 and 160+4*309==1396 and 100+60+89==249 and 60+89==149 and 110+400==510
    fig=dict(wy=M(249),de=M(510),st=[['NM','New Mexico' if l in('en','de') else dict(es='Nuevo México',fr='Nouveau-Mexique',it='Nuovo Messico')[l],M(50),M(0)],['WY','Wyoming',M(160),M(60)],['DE','Delaware',M(510),M(400)]],ag=M(89),sum=[M(100),M(60),M(89),M(0)],y1=M(249),y2=M(149),svc=[[M(160),M(209),M(996),996],[M(160),M(309),M(1396),1396]],f=[M(25000),x['r5472'],M(0)])
    F=dict(lang=l,segs=S,total=round(t0,3),t=t,fig=fig,opens=x['opens'],shot=l)
    json.dump(F,open(f"{T}/films/{l}.json",'w'),ensure_ascii=False)
    open(f"{T}/out/{NAME[l]}.srt",'w').write('\n'.join(f"{i+1}\n{srt(a)} --> {srt(b)}\n{q}\n" for i,(a,b,q) in enumerate(subs)));return F
if __name__=='__main__':
    for l in (sys.argv[1:] or L): F=film(l);print(l,F['total'],[(s['k'],round(s['start']),s['at']) for s in F['segs']])
