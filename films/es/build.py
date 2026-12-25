# build.py: timings, rows, quotes, captions and the upload sheet of each film -> films/<CODE>.json, out/<name>.srt
import subprocess
from plan import *
from tts import spoken,FF
import datetime
H1='Lo que publica el estado, en inglés';H2='Así lo dice el estado, en inglés'
MES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
os.makedirs(T+'/films',exist_ok=True)
HOST=lambda u:(u.split('/')[2] if u else '').replace('www.','')
def clean(q):
    q=re.sub(r'[\u200b]','',q).replace('\xa0',' '); q=re.sub(r'\.{4,}|(?:\. ){4,}',' … ',q); q=re.sub(r'\s*\|\s*',' · ',q.strip().strip('|')); q=re.sub(r'\s+',' ',q).strip(' ·')
    return q
# A long or tabled quote is shown by the part that carries the fee: always a run of the state's own words, never a rewrite.
CUT={('IL','f'):'Articles of Organization',('MA','f'):'Certificate of Organization (Professional) $500.00',('MA','y'):'Annual Report $500.00',('IN','f'):'Seventy-five dollars ($75) for an electronic filing.',('IN','y'):'Twenty dollars ($20), in the case of a for-profit entity.',('IA','y'):'The fee is $30* by online filing or $45* by paper.',('RI','f'):'Articles of Organization, a filing fee of $150',('NM','f'):'for filing the original articles of organization and issuing a certificate of organization, fifty dollars ($50.00)',('MO','f'):'$50.00 online versus $105.00 by paper',('OK','f'):None,('WY','y'):'*Annual Report License tax is $60 or two-tenths of one mill on the dollar ($.0002) whichever is greater',('SC','f'):'articles of organization of a limited liability company: one hundred ten dollars.',('NE','f'):'FILING FEE: $110.00 (In-Office) / $100.00 (Online)',('TN','f'):None,('PA','y'):None}
LIST={('CA','f'):'Articles of Organization: $70.00',('DC','y'):'Biennial report: $300.00',('MS','f'):'MS LLC Certificate of Formation: $50',('MS','y'):'MS LLC Annual Report: $0',('WI','y'):'Domestic (WI) Limited Liability Company: $25.00 per year',('MA','f'):'Limited Liability Company, Certificate of Organization: $500.00',('AK','y'):'Biennial report: $100.00',('AZ','f'):'Articles of Organization: $50.00',('TN','f'):'Articles of Organization (SS-4270): $300',('OK','f'):'Articles of Organization, Oklahoma LLC: $100.00',('OK','y'):'Annual Certificates, Oklahoma/Foreign LLC: $25.00',('IL','y'):'LLC 50.1, Limited Liability Company Annual Report: $75'}
NONE={('NM','y'),('OH','y')}
CUT[('NV','y')]='In addition, you must pay the $200.00 State Business License fee.'
def quoteof(c,k,fee,label):
    raw=fee.get('quote'); lst=lambda x:dict(head=H1,text=x,host=HOST(fee.get('url')))
    if (c,k) in LIST: return lst(LIST[(c,k)])
    if (c,k)==('NV','y'): return dict(head=H2,text=CUT[(c,k)],host=HOST(fee['url']))
    if raw and fee.get('usd') and '$' not in raw: return lst(f"{label}: {usd(fee['usd'])}")

    if not raw: return lst(f"{label}: {usd(fee['usd'])}")
    q=clean(raw); cut=CUT.get((c,k))
    if (c,k)==('IL','f'): return dict(head=H1,text='LLC 5.5, Articles of Organization: $150',host=HOST(fee['url']))
    if cut: assert cut in q,(c,k,q); q=cut
    if re.fullmatch(r'· ?\$?[\d.,]+|\$?[\d.,]+',q): return dict(head=H1,text=f"{label}: {q.strip('· ')}",host=HOST(fee['url']))
    q=re.sub(r' [·…] (?=\$)|(?<=\$)$',': ',q).replace('::',':').strip(' *,:')
    return dict(head=H1 if '·' in q or '…' in q or raw.count('|')>1 or '....' in raw else H2,text=q,host=HOST(fee['url']))
def dur(p):
    e=subprocess.run([FF,'-hide_banner','-i',p],capture_output=True,text=True).stderr; h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',e).groups(); return int(h)*3600+int(m)*60+float(s)
def at(t,sub,d,nth=0):  # when a word is spoken: its place in the text, by share of characters
    i=-1
    for _ in range(nth+1):
        i=t.find(sub,i+1)
        if i<0: return None
    return round(.3+d*i/len(t),2)
def day(iso): x=datetime.date.fromisoformat(iso); return f"{x.day} de {MES[x.month-1]} de {x.year}"
def srt(ts): h=int(ts//3600);m=int(ts%3600//60);s=ts%60; return f"{h:02}:{m:02}:{int(s):02},{int(round((s%1)*1000))%1000:03}"
def film(c):
    s=D[c];w=W[c];L=s['llc'];G=segs(c);y1=Y[c];yr=s['cost']['yearly'];t0=0;S=[];subs=[]
    for k,text in G:
        sp=spoken(text);d=dur(f"{T}/audio/{c}-{k}.mp3");seg=dict(k=k,start=round(t0,3),dur=d,marks={})
        if k=='hook': seg['numAt']=at(sp,spoken(m(y1)),d); seg['afterAt']=(at(sp,'y '+spoken(m(yr)),d) if yr and s['row']['complete'] else at(sp,'ninguna tasa',d) or at(sp,'periódicos',d)); assert seg['numAt'] and seg['afterAt'],c
        if k=='f' and w.get('xl'): seg['marks']['x']={'CA':at(sp,'En los primeros',d),'NV':at(sp,'150 dólares',d),'NY':at(sp,'presentas un certificado',d)}[c]
        if k=='tot': seg['marks']=dict(after=min(1.2,.3+d*.12),agent=at(sp,'suma un agente',d))
        if k=='end': seg['marks']=dict(addr=at(sp,'Está en',d))
        S.append(seg); cap=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',text)
        words=cap.split(' ');lines=[];cur=''
        for x in words:
            if len(cur)+len(x)>78 or (len(cur)>34 and re.search(r'[.?:]$',cur)): lines.append(cur);cur=x
            else: cur=(cur+' '+x).strip()
        lines.append(cur);n=sum(map(len,lines));u=t0+.3
        for l in lines: e=u+d*len(l)/n; subs.append((u,e-.04,l)); u=e
        t0+=.3+d+(.45 if k!='end' else 3.2)
    lines={l['key']:l['fee'] for l in s['cost']['lines'] if not l['excluded']}
    before='before' in lines; ff=lines['formation']; q=dict(f=quoteof(c,'f',ff,w['fl']))
    yq=next((x for x in (lines.get('tax'),lines.get('report')) if x and x['usd']),None) or L.get('report') or {}
    if c=='TX': yq=L['tax']
    if c=='AL': yq=L['tax']
    if (yq.get('quote') or (yq.get('usd') and yq.get('url'))) and (c,'y') not in NONE: q['y']=quoteof(c,'y',yq,w['yl'])
    for a in q.values(): a['read']=day(s['readOn'])
    fy=(L.get('tax') or {}).get('firstYear')
    if fy and y1-s['cost']['oneTime']<yr:
        t="the annual tax to this state in the amount of four hundred dollars ($400) for its first taxable year."; assert t in fy['quote'],c
        q['t']=dict(head='La ley, en inglés, de 2027 a 2029',text='… '+t,host=HOST(fy['url']),read=day(fy['readOn']))
    for a in q.values(): a['size']=46 if len(a['text'])<60 else 40 if len(a['text'])<110 else 34
    x=None
    if w.get('xl'): xf=lines.get('before') or lines.get('initial'); x=dict(l=w['xl'],v=usd(xf['usd']))
    main=dict(l=w['fl'],v=usd(ff['usd']))
    rows=dict(f=x if before else main,x=(main if before else x),y=dict(l=w['yl'],v=usd(yr) if yr else '$0',per='al año' if yr else ''))
    if 't' in q: rows['y1']=dict(l=w['y1l'],v=usd(y1-s['cost']['oneTime']))
    lo,hi=rank(c);full=s['row']['complete']
    head=("Entre los cuatro más baratos" if lo==0 else f"{lo} cuestan menos, {hi if hi>1 else 'uno'} cuesta{'n' if hi>1 else ''} más") if full else "El periódico va aparte"
    bars=sorted(((x,Y[x]) for x in (FULL if full else FULL+[c])),key=lambda z:(z[1],D[z[0]]['name']))
    n=NAME[c];ti='Una LLC en<br>'+n.replace(' ','&nbsp;')
    F=dict(code=c,map=s['name'],name=n,short=SHORT[c],title=ti,h1=132 if len(n)<12 else 116,y1=y1,yr=yr,atLeast=not full,agent=s['agent']['usd'],afterX=640 if len(usd(y1))<5 else 760 if len(usd(y1))<7 else 860,rows=rows,q=q,kh=w['kh'],ks=w['ks'],bars=bars,rankHead=head,read=day(max([s['readOn']]+([fy['readOn']] if 't' in q else []))),segs=S,total=round(t0,3))
    if not full: F['afterX']=960
    json.dump(F,open(f"{T}/films/{c}.json",'w'))
    base=f"llcformation-costo-llc-{s['slug']}"
    open(f"{T}/out/{base}.srt",'w').write('\n'.join(f"{i+1}\n{srt(a)} --> {srt(b)}\n{l}\n" for i,(a,b,l) in enumerate(subs)))
    return base,F
if __name__=='__main__':
    for c in (sys.argv[1:] or ORDER):
        b,F=film(c); print(c,round(F['total'],1),'s |',F['q']['f']['text'][:90],'|',F['q'].get('y',{}).get('text','(same card)')[:100])
