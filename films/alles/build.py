import re,subprocess,json,os,time,shutil
from plan import *
sys.path.append(os.environ['TMPDIR']+'/st')
FF=T+'/../ff/node_modules/ffmpeg-static/ffmpeg'
from tts import spoken
def secs(p):
    e=subprocess.run([FF,'-hide_banner','-i',p],capture_output=True,text=True).stderr; h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',e).groups(); return int(h)*3600+int(m)*60+float(s)
def srt(ts): h=int(ts//3600);m=int(ts%3600//60);s=ts%60; return f"{h:02}:{m:02}:{int(s):02},{int(round((s%1)*1000))%1000:03}"
ES=dict(DC='Washington, D.C.',HI='Hawái',LA='Luisiana',MO='Misuri',MS='Misisipi',NC='Carolina del Norte',ND='Dakota del Norte',NH='Nuevo Hampshire',NJ='Nueva Jersey',NM='Nuevo México',NY='Nueva York',PA='Pensilvania',SC='Carolina del Sur',SD='Dakota del Sur',WV='Virginia Occidental',MI='Míchigan')
nm=lambda c:ES.get(c,D[c]['name'])
R=lambda L:[[nm(c),usd(Y[c])] for c in L]
X=dict(
 t1=dict(tier=0,on=T1,kick='Tasas del estado, primer año',head='$600 o más',rows=R(T1),note='Los informes de cada dos años cuentan a la mitad.',noteAt=3.0),
 t2=dict(tier=1,on=T2,kick='Tasas del estado, primer año',head='De $500 a $575',rows=R(T2),note='California: si la LLC empieza en 2027. Después, $810 al año.',noteAt=1e9),
 t3=dict(tier=2,on=T3,kick='Tasas del estado, primer año',head='De $300 a $400',rows=R(T3)),
 t4=dict(tier=3,on=T4,kick='Tasas del estado, primer año',head='De $200 a $270',rows=R(T4)),
 t5=dict(tier=4,on=T5,kick='Tasas del estado, primer año',head='De $100 a $195',rows=R(T5)),
 t6=dict(tier=5,on=T6,kick='Tasas del estado, primer año',head='Menos de $100',rows=R(T6)),
 news=dict(tier=9,on=['NY','NE'],kick='Sin contar el aviso en el periódico',head='Los dos con periódico',rows=[[nm(c),'desde '+usd(Y[c])] for c in ('NY','NE')]),
 later=dict(tier=9,on=FREE,kick='Tasas del estado después del primer año',head='$0 al año en diez estados',rows=[[nm(c),'$0'] for c in FREE],note='En Texas y Alabama, si la LLC es pequeña y no llega a pagar impuesto allí.',noteAt=6.5))
assert X['t5']['head'].endswith(usd(max(Y[c] for c in T5))) and max(Y[c] for c in T4)==270
def film():
    t0=0;S=[];subs=[]
    for k,text in SEGS:
        sp=spoken(text);d=secs(f"{T}/audio/ALL-{k}.mp3");at=lambda w:round(.3+d*sp.index(w)/len(sp),2)
        s=dict(k=k,start=round(t0,3),dur=d,**X.get(k,{}))
        if k=='hook': s['m1']=at('Entre')
        if k=='t2': s['noteAt']=at('Y California')
        if k=='agent': s['m1']=at('El precio más bajo')
        if k=='end': s['m1']=at('Está en')
        if k=='trap': s['cards']=[dict(at=.5,k='Vives fuera, sin oficina ni empleados allí',t='Puedes elegir cualquier estado'),dict(at=at('Pero si trabajas'),k='Trabajas desde un estado',t='Casi siempre te conviene ese'),dict(at=at('Si formas'),k='Formada en Wyoming, llevada desde California',r=[['Wyoming, primer año',usd(Y['WY'])],['Registro en California','$70'],['Impuesto de California, año 1','$400'],['Cada año después','$800']])]
        S.append(s);cap=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',text);lines=[];cur=''
        for w in cap.split(' '):
            if len(cur)+len(w)>78 or (len(cur)>34 and re.search(r'[.?:]$',cur)): lines.append(cur);cur=w
            else: cur=(cur+' '+w).strip()
        lines.append(cur);n=sum(map(len,lines));u=t0+.3
        for l in lines: e=u+d*len(l)/n; subs.append((u,e-.04,l)); u=e
        t0+=.3+d+(.5 if k!='end' else 3.2)
    tierOf={c:i for i,L in enumerate((T1,T2,T3,T4,T5,T6)) for c in L}
    F=dict(segs=S,total=round(t0,3),tierOf=tierOf,codeOf={D[c]['name']:c for c in D},nameOf={c:D[c]['name'] for c in D},now='#C47A1A')
    json.dump(F,open(T+'/films/ALL.json','w')); open(T+'/out/llcformation-costo-llc-todos-los-estados.srt','w').write('\n'.join(f"{i+1}\n{srt(a)} --> {srt(b)}\n{l}\n" for i,(a,b,l) in enumerate(subs))); return F
if __name__=='__main__':
    F=film(); print(F['total'],[(s['k'],round(s['start'],1)) for s in F['segs']])
