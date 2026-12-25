import re,subprocess,json,os,time,shutil
from plan import *
sys.path.append(os.environ['TMPDIR']+'/st')
FF=T+'/../ff/node_modules/ffmpeg-static/ffmpeg'
def spoken(s): return re.sub(r'\s+',' ',re.sub(r'\[([^|\]]*)\|([^\]]*)\]',r'\2',s)).strip()
def secs(p):
    e=subprocess.run([FF,'-hide_banner','-i',p],capture_output=True,text=True).stderr; h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',e).groups(); return int(h)*3600+int(m)*60+float(s)
def srt(ts): h=int(ts//3600);m=int(ts%3600//60);s=ts%60; return f"{h:02}:{m:02}:{int(s):02},{int(round((s%1)*1000))%1000:03}"
nm=lambda c:'Washington, D.C.' if c=='DC' else D[c]['name']
R=lambda L:[[nm(c),usd(Y[c])] for c in L]
X=dict(
 t1=dict(tier=0,on=T1,kick='LLC state fees, first year',head='$600 and up',rows=R(T1),note='Reports due every two years are counted at half.',noteAt=3.0),
 t2=dict(tier=1,on=T2,kick='LLC state fees, first year',head='$500 to $575',rows=R(T2),note='California: if the LLC starts in 2027. After that, $810 a year.',noteAt=1e9),
 t3=dict(tier=2,on=T3,kick='LLC state fees, first year',head='$300 to $400',rows=R(T3)),
 t4=dict(tier=3,on=T4,kick='LLC state fees, first year',head='$200 to $270',rows=R(T4)),
 t5=dict(tier=4,on=T5,kick='LLC state fees, first year',head='$100 to $195',rows=R(T5)),
 t6=dict(tier=5,on=T6,kick='LLC state fees, first year',head='Under $100',rows=R(T6)),
 news=dict(tier=9,on=['NY','NE'],kick='Before the newspaper notice',head='The two with a newspaper',rows=[[nm(c),'from '+usd(Y[c])] for c in ('NY','NE')]),
 later=dict(tier=9,on=FREE,kick='LLC state fees after the first year',head='$0 a year in ten states',rows=[[nm(c),'$0'] for c in FREE],note='In Texas and Alabama, for an LLC small enough to owe no tax there.',noteAt=6.5))
assert X['t5']['head'].endswith(usd(max(Y[c] for c in T5))) and max(Y[c] for c in T4)==270
def film():
    t0=0;S=[];subs=[]
    for k,text in SEGS:
        sp=spoken(text);d=secs(f"{T}/audio/ALL-{k}.mp3");at=lambda w:round(.3+d*sp.index(w)/len(sp),2)
        s=dict(k=k,start=round(t0,3),dur=d,**X.get(k,{}))
        if k=='hook': s['m1']=at('Between')
        if k=='t2': s['noteAt']=at('And California')
        if k=='agent': s['m1']=at('The lowest price')
        if k=='end': s['m1']=at('It is at')
        if k=='trap': s['cards']=[dict(at=at('If you form'),k='Formed in Wyoming, run from California',r=[['Wyoming, first year',usd(Y['WY'])],['Register in California','$70'],['California LLC tax, first year','$400'],['Each year after that','$800']]),dict(at=at('So for most'),k='For most people',t='The right state is the one you live in'),dict(at=at('If you live outside'),k='Living outside the US, no office or staff there',t='You can pick any state')]
        S.append(s);cap=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',text);lines=[];cur=''
        for w in cap.split(' '):
            if len(cur)+len(w)>78 or (len(cur)>34 and re.search(r'[.?:]$',cur)): lines.append(cur);cur=w
            else: cur=(cur+' '+w).strip()
        lines.append(cur);n=sum(map(len,lines));u=t0+.3
        for l in lines: e=u+d*len(l)/n; subs.append((u,e-.04,l)); u=e
        t0+=.3+d+(.5 if k!='end' else 3.2)
    tierOf={c:i for i,L in enumerate((T1,T2,T3,T4,T5,T6)) for c in L}
    F=dict(segs=S,total=round(t0,3),tierOf=tierOf,codeOf={D[c]['name']:c for c in D},nameOf={c:D[c]['name'] for c in D},now='#C47A1A')
    json.dump(F,open(T+'/films/ALL.json','w')); open(T+'/out/llcformation-llc-cost-all-states.srt','w').write('\n'.join(f"{i+1}\n{srt(a)} --> {srt(b)}\n{l}\n" for i,(a,b,l) in enumerate(subs))); return F
if __name__=='__main__':
    F=film(); print(F['total'],[(s['k'],round(s['start'],1)) for s in F['segs']])
