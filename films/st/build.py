# build.py: timings, rows, quotes, captions and the upload sheet of each film -> films/<CODE>.json, out/<name>.srt
import subprocess
from plan import *
from tts import spoken,FF
import datetime
os.makedirs(T+'/films',exist_ok=True)
# where a card's figure stands on two of the state's pages, or on its filing site, that is what the card names
HOSTS={('SC','f'):'scstatehouse.gov and scdgs.sc.gov',('AL','f'):'alabamainteractive.org/sos'}
HOST=lambda u:(u.split('/')[2] if u else '').replace('www.','')
def clean(q):
    q=re.sub(r'[\u200b]','',q).replace('\xa0',' '); q=re.sub(r'\.{4,}|(?:\. ){4,}',' … ',q); q=re.sub(r'\s*\|\s*',' · ',q.strip().strip('|')); q=re.sub(r'\s+',' ',q).strip(' ·')
    return q
# A long or tabled quote is shown by the part that carries the fee: always a run of the state's own words, never a rewrite.
CUT={('IL','f'):'Articles of Organization',('MA','f'):'Certificate of Organization (Professional) $500.00',('MA','y'):'Annual Report $500.00',('IN','f'):'Seventy-five dollars ($75) for an electronic filing.',('IN','y'):'Twenty dollars ($20), in the case of a for-profit entity.',('IA','y'):'The fee is $30* by online filing or $45* by paper.',('RI','f'):'Articles of Organization, a filing fee of $150',('NM','f'):'for filing the original articles of organization and issuing a certificate of organization, fifty dollars ($50.00)',('MO','f'):'$50.00 online versus $105.00 by paper',('OK','f'):None,('WY','y'):'*Annual Report License tax is $60 or two-tenths of one mill on the dollar ($.0002) whichever is greater',('NE','f'):'FILING FEE: $110.00 (In-Office) / $100.00 (Online)',('TN','f'):None,('PA','y'):None}
LIST={('SC','f'):'Articles of Organization: $110. Electronic Records Access charge, online: $15',('AL','f'):'$100.00 County Fee, $100.00 Secretary of State Fee. Total Fee through Alabama.gov: $208.00',('NH','f'):'Certificate of Formation: $100. Handling charge on a fee paid online: $2.00',('NH','y'):'Annual Report: $100. Handling charge on a fee paid online: $2.00',('DC','y'):'Biennial report: $300.00',('MS','f'):'MS LLC Certificate of Formation: $50',('MS','y'):'MS LLC Annual Report: $0',('WI','y'):'Domestic (WI) Limited Liability Company: $25.00 per year',('MA','f'):'Certificate of Organization: $500.00, plus $20.00 expedite fee',('MA','y'):'Annual Report: $500.00, plus $20.00 expedite fee',('WA','f'):'Filing Fee: $180, in addition to an online processing fee. Online processing fee: $20',('HI','f'):'Articles of Organization: $50.00. Additional State Archives fee: $1.00',('RI','f'):'Articles of Organization: $150.00, enhanced fee $6.00',('WV','f'):'Filing fee: $100. Additional online processing fee: $1.00',('WV','y'):'If received by June 30: $25.00. Additional online processing fee: $1.00',('AK','y'):'Biennial report: $100.00',('AZ','f'):'Articles of Organization: $50.00',('TN','f'):'Articles of Organization (SS-4270): $300',('OK','f'):'Articles of Organization, Oklahoma LLC: $100.00',('OK','y'):'Annual Certificates, Oklahoma/Foreign LLC: $25.00',('IL','y'):'LLC 50.1, Limited Liability Company Annual Report: $75'}
NONE={('NM','y'),('OH','y')}
CUT[('NV','y')]='In addition, you must pay the $200.00 State Business License fee.'
def quoteof(c,k,fee,label):
    raw=fee.get('quote'); lst=lambda x:dict(head='What the state lists',text=x,host=HOSTS.get((c,k)) or HOST(fee.get('url')))
    if (c,k) in LIST: return lst(LIST[(c,k)])
    if (c,k)==('NV','y'): return dict(head="In the state's own words",text=CUT[(c,k)],host=HOST(fee['url']))
    if raw and fee.get('usd') and '$' not in raw: return lst(f"{label}: {usd(fee['usd'])}")

    if not raw: return lst(f"{label}: {usd(fee['usd'])}")
    q=clean(raw); cut=CUT.get((c,k))
    if (c,k)==('IL','f'): return dict(head='What the state lists',text='LLC 5.5, Articles of Organization: $150',host=HOST(fee['url']))
    if cut: assert cut in q,(c,k,q); q=cut
    if re.fullmatch(r'· ?\$?[\d.,]+|\$?[\d.,]+',q): return dict(head='What the state lists',text=f"{label}: {q.strip('· ')}",host=HOST(fee['url']))
    q=re.sub(r' [·…] (?=\$)|(?<=\$)$',': ',q).replace('::',':').strip(' *,:')
    return dict(head='What the state lists' if '·' in q or '…' in q or raw.count('|')>1 or '....' in raw else "In the state's own words",text=q,host=HOST(fee['url']))
def dur(p):
    e=subprocess.run([FF,'-hide_banner','-i',p],capture_output=True,text=True).stderr; h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',e).groups(); return int(h)*3600+int(m)*60+float(s)
def at(t,sub,d,nth=0):  # when a word is spoken: its place in the text, by share of characters
    i=-1
    for _ in range(nth+1):
        i=t.find(sub,i+1)
        if i<0: return None
    return round(.3+d*i/len(t),2)
def day(iso): x=datetime.date.fromisoformat(iso); return f"{x:%B} {x.day}, {x.year}"
def srt(ts): h=int(ts//3600);m=int(ts%3600//60);s=ts%60; return f"{h:02}:{m:02}:{int(s):02},{int(round((s%1)*1000))%1000:03}"
def film(c):
    s=D[c];w=W[c];L=s['llc'];G=segs(c);y1=Y[c];yr=s['cost']['yearly'];t0=0;S=[];subs=[]
    for k,text in G:
        sp=spoken(text);d=dur(f"{T}/audio/{c}-{k}.mp3");seg=dict(k=k,start=round(t0,3),dur=d,marks={})
        if k=='hook': seg['numAt']=at(sp,'$',d); seg['afterAt']=at(sp,'$',d,1) or at(sp,'no yearly',d) or at(sp,'newspaper',d)
        if k=='f' and w.get('xl'): seg['marks']['x']={'AL':at(sp,'Then you file',d),'CA':at(sp,'Within 90',d),'NE':at(sp,'Then you publish',d),'NV':at(sp,'$150',d),'NY':at(sp,'file a Certificate of Pub',d)}[c]
        if k=='tot': seg['marks']=dict(after=min(1.2,.3+d*.12),agent=at(sp,'add a registered',d))
        if k=='end': seg['marks']=dict(addr=at(sp,'It is at',d))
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
    q['f']['read']=day(ff.get('readOn') or s['readOn'])
    if 'y' in q: q['y']['read']=day(yq.get('readOn') or s['readOn'])
    fy=(L.get('tax') or {}).get('firstYear')
    if fy and y1-s['cost']['oneTime']<yr:
        t="the annual tax to this state in the amount of four hundred dollars ($400) for its first taxable year."; assert t in fy['quote'],c
        q['y']['text']=clean(L['tax']['quote']); q['t']=dict(head='The law, for 2027 to 2029',text='… '+t,host=HOST(fy['url']),read=day(fy['readOn']))
    for a in q.values(): a['size']=46 if len(a['text'])<60 else 40 if len(a['text'])<110 else 34
    x=None
    if w.get('xl'): xf=lines.get('before') or lines.get('initial'); x=dict(l=w['xl'],v=usd(xf['usd']))
    main=dict(l=w['fl'],v=usd(ff['usd']))
    rows=dict(f=x if before else main,x=(main if before else x),y=dict(l=w['yl'],v=usd(yr) if yr else '$0',per='a year' if yr else ''))
    if 't' in q: rows['y1']=dict(l=w['y1l'],v=usd(y1-s['cost']['oneTime']))
    lo,hi=rank(c);full=s['row']['complete']
    head=(f"Among the four cheapest" if lo==0 else "The most expensive state" if hi==0 else f"{lo if lo>1 else 'One'} cost{'s' if lo==1 else ''} less, {hi if hi>1 else 'one'} cost{'s' if hi==1 else ''} more") if full else "The newspaper comes on top"
    bars=sorted(((x,Y[x]) for x in (FULL if full else FULL+[c])),key=lambda z:(z[1],D[z[0]]['name']))
    n=name(s);ti='An LLC in<br>'+n.replace(' ','&nbsp;')
    F=dict(code=c,map=s['name'],name='D.C.' if c=='DC' else n,short=short(s),title=ti,h1=132 if len(n)<12 else 116,y1=y1,yr=yr,atLeast=not full,agent=s['agent']['usd'],afterX=640 if len(usd(y1))<5 else 760 if len(usd(y1))<7 else 860,rows=rows,q=q,kh=w['kh'],ks=w['ks'],bars=bars,rankHead=head,read=day(max([s['readOn']]+[l.get('readOn') or '' for l in lines.values()]+([fy['readOn']] if 't' in q else []))),segs=S,total=round(t0,3))
    if not full: F['afterX']=960
    json.dump(F,open(f"{T}/films/{c}.json",'w'))
    base=f"llcformation-llc-cost-{s['slug']}"
    open(f"{T}/out/{base}.srt",'w').write('\n'.join(f"{i+1}\n{srt(a)} --> {srt(b)}\n{l}\n" for i,(a,b,l) in enumerate(subs)))
    return base,F
if __name__=='__main__':
    for c in (sys.argv[1:] or ORDER):
        b,F=film(c); print(c,round(F['total'],1),'s |',F['q']['f']['text'][:90],'|',F['q'].get('y',{}).get('text','(same card)')[:100])
