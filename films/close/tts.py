# tts.py [langs]: every passage is spoken in short pieces; each piece is transcribed and redone until it says its words, then joined. audio/<l>-<k>.json keeps the piece starts.
import re,json,os,sys,base64,time,subprocess,unicodedata,difflib,concurrent.futures as cf,urllib.request
from words import L,T
FF=T+'/../ff/node_modules/ffmpeg-static/ffmpeg'
V=[25000,2027,2028,249,510,110,149,160,756,209,309,129,899,400,100,89,60,50,54,72,15,18,4]
W=dict(fr="vingt-cinq mille|deux mille vingt-sept|deux mille vingt-huit|deux cent quarante-neuf|cinq cent dix|cent dix|cent quarante-neuf|cent soixante|sept cent cinquante-six|deux cent neuf|trois cent neuf|cent vingt-neuf|huit cent quatre-vingt-dix-neuf|quatre cents|cent|quatre-vingt-neuf|soixante|cinquante|cinquante-quatre|soixante-douze|quinze|dix-huit|quatre",
 it="venticinquemila|duemilaventisette|duemilaventotto|duecentoquarantanove|cinquecentodieci|centodieci|centoquarantanove|centosessanta|settecentocinquantasei|duecentonove|trecentonove|centoventinove|ottocentonovantanove|quattrocento|cento|ottantanove|sessanta|cinquanta|cinquantaquattro|settantadue|quindici|diciotto|quattro",
 de="fünfundzwanzigtausend|zweitausendsiebenundzwanzig|zweitausendachtundzwanzig|zweihundertneunundvierzig|fünfhundertzehn|hundertzehn|hundertneunundvierzig|hundertsechzig|siebenhundertsechsundfünfzig|zweihundertneun|dreihundertneun|hundertneunundzwanzig|achthundertneunundneunzig|vierhundert|hundert|neunundachtzig|sechzig|fünfzig|vierundfünfzig|zweiundsiebzig|fünfzehnten|achtzehnten|vier")
def plain(s): return re.sub(r'\s+',' ',re.sub(r'\[([^|\]]*)\|([^\]]*)\]',r'\2',s)).strip()
def spoken(s,l):
    s=plain(s)
    if l=='de': s=s.replace('15. April','15 April').replace('18. April','18 April')
    if l in W:
        m=dict(zip(map(str,V),W[l].split('|')));s=re.sub(r'\d+',lambda x:m[x.group()],s)
    return re.sub(r'\bLLC\b','L L C',s) if l=='es' else s
def pieces(s,l):
    P=[];c=''
    for q in re.split(r'(?<=[.?:!]) (?=\S)',spoken(s,l)):
        if c and len(c)+len(q)>240: P.append(c);c=q
        else: c=(c+' '+q).strip()
    return P+[c]
def call(p,b):
    for i in range(6):
        try:
            q=urllib.request.Request(f"{os.environ['FOUNDEN_BACKEND_URL']}/enterprise/companies/{os.environ['FOUNDEN_COMPANY_ID']}/tools/suprsonic/{p}",data=json.dumps(b).encode(),headers={'Authorization':'Bearer '+os.environ['FOUNDEN_API_TOKEN'],'Content-Type':'application/json'})
            return json.load(urllib.request.urlopen(q,timeout=60))['data']
        except Exception as e: err=e;time.sleep(2+2*i)
    raise err
import threading
SEM=threading.Semaphore(3)
NUM={'zero':'0'}
def sq(s,l):
    s=s.lower().replace('zero dollars','0').replace('zero dollar','0').replace('incfile','inkfile').replace('inc ','ink ').replace('incorporated','ink').replace('zenind','zen ind').replace('zen end','zen ind').replace('zenn','zen')
    if l in W:
        for v,w in sorted(zip(V,W[l].split('|')),key=lambda x:-len(x[1])): s=re.sub(r'(?<!\w)'+w+r'(?!\w)',str(v),s)
    s=re.sub(r'(?<!\w)(xxein|eine|einer|einem|un|une|uno|una|zwei|deux|due|dos|funf|fünf|cinq|cinque|cinco|vier|quatre|quattro|cuatro|[1-9]|1re|première|prima|primo|primera|primer|erste|ersten|1[ºªo]?|null|zéro|zero|cero|0)(?!\w)','',s)
    s=re.sub(r'(\d+)[ºª]|\b1re\b|\b1o\b','',s);s=''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn')
    return re.sub(r'[^a-z0-9]','',s)
def one(a):
    l,k,i,t=a;out=f"{T}/audio/p-{l}-{k}-{i}.mp3";key=out[:-3]+'txt'
    if os.path.exists(out) and os.path.exists(key) and open(key).read()==t: return None
    best=(-1,None,None);b={'text':t}
    if L[l]['voice']: b['voice_model']=L[l]['voice']
    for n in range(4):
        au=call('tts',b)['audio_base64'];SEM.acquire()
        try: h=call('stt',{'audio_base64':au,'language':'en'})['transcript']
        finally: SEM.release()
        r=difflib.SequenceMatcher(None,sq(t,l),sq(h,l),autojunk=False).ratio()
        if r>best[0]: best=(r,au,h)
        if r>=.955: break
    open(out,'wb').write(base64.b64decode(best[1]));open(key,'w').write(t);return (round(best[0],3),n+1,l,k,i,t,best[2])
def secs(p):
    e=subprocess.run([FF,'-hide_banner','-i',p],capture_output=True,text=True).stderr;h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',e).groups();return int(h)*3600+int(m)*60+float(s)
def join(l,k):
    P=pieces(L[l][k],l);F=[f"{T}/audio/p-{l}-{k}-{i}.mp3" for i in range(len(P))];t=0;st=[]
    for f in F: d=secs(f);st.append([round(t,3),round(d,3)]);t+=d+.22
    a=[FF,'-hide_banner','-loglevel','error','-y']
    for f in F: a+=['-i',f]
    g=''.join(f"[{i}:a]aresample=48000,apad=pad_len=10560[a{i}];" for i in range(len(F)))+''.join(f'[a{i}]' for i in range(len(F)))+f"concat=n={len(F)}:v=0:a=1[o]"
    subprocess.run(a+['-filter_complex',g,'-map','[o]','-b:a','160k',f"{T}/audio/{l}-{k}.mp3"],check=True);json.dump(dict(pieces=P,at=st),open(f"{T}/audio/{l}-{k}.json",'w'),ensure_ascii=False)
if __name__=='__main__':
    ls=sys.argv[1:] or list(L);J=[(l,k,i,t) for l in ls for k in L[l]['order'] for i,t in enumerate(pieces(L[l][k],l))];print(len(J),'pieces',flush=True)
    with cf.ThreadPoolExecutor(8) as ex:
        for r in ex.map(one,J):
            if r and r[0]<.955: print(r,flush=True)
    for l in ls:
        for k in L[l]['order']: join(l,k)
    print('done',time.strftime('%H:%M:%S',time.gmtime()),flush=True)
