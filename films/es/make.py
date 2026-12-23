# make.py CODES: one finished film each: frames, narration, encode, and what was exported is heard before its frames are deleted.
import json,os,re,shutil,subprocess,sys,time
from plan import *
from tts import FF
import build
def secs(p):
    e=subprocess.run([FF,'-hide_banner','-i',p],capture_output=True,text=True).stderr; h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',e).groups(); return int(h)*3600+int(m)*60+float(s)
def one(c):
    t0=time.time();base,F=build.film(c);tot=F['total'];out=f"{T}/out/{base}.mp4";fd=f"{T}/frames/{c}";v=f"{T}/audio/{c}-voice.m4a"
    a=[FF,'-hide_banner','-loglevel','error','-y']
    for s in F['segs']: a+=['-i',f"{T}/audio/{c}-{s['k']}.mp3"]
    n=len(F['segs']);f=''.join(f"[{i}:a]aresample=48000,adelay={int((s['start']+.3)*1000)}:all=1[a{i}];" for i,s in enumerate(F['segs']))+''.join(f'[a{i}]' for i in range(n))+f"amix=inputs={n}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur={tot:.3f}[o]"
    subprocess.run(a+['-filter_complex',f,'-map','[o]','-ar','48000','-ac','2','-c:a','aac','-b:a','128k',v],check=True)
    assert abs(secs(v)-tot)<.5,(c,'narration',secs(v),tot)
    while not os.path.exists(fd+'/frames.txt'): time.sleep(1)
    time.sleep(.5)
    subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',f"{fd}/frames.txt",'-i',v,'-map','0:v','-map','1:a','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','fast','-tune','stillimage','-crf','19','-g','120','-threads','4','-c:a','copy','-movflags','+faststart','-t',f"{tot:.3f}",out],check=True)
    e=subprocess.run([FF,'-hide_banner','-i',out,'-map','0:a','-af','silencedetect=noise=-45dB:d=2','-f','null','-'],capture_output=True,text=True).stderr
    heard=[int(h)*3600+int(m)*60+float(s) for h,m,s in re.findall(r'time=(\d+):(\d+):([\d.]+)',e)][-1]
    sil=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)]
    assert abs(heard-tot)<.5,(c,'sound',heard,tot); assert all(x>tot-4.2 for x in sil),(c,'silence',sil,tot)
    shutil.rmtree(fd); os.remove(v); print(c,base,f"{tot:.0f}s {os.path.getsize(out)/1e6:.1f}MB sound {heard:.1f}/{tot:.1f} made in {time.time()-t0:.0f}s",time.strftime('%H:%M:%S',time.gmtime()),flush=True)
if __name__=='__main__':
    C=sys.argv[1:]
    for c in C: shutil.rmtree(f"{T}/frames/{c}",ignore_errors=True); build.film(c)
    R=subprocess.Popen(['node','render.mjs',*C],cwd=T,stdout=open(f"{T}/frames-{C[0]}.log",'w'),stderr=subprocess.STDOUT)
    for c in C:
        while not os.path.exists(f"{T}/frames/{c}/frames.txt"):
            if R.poll() is not None and not os.path.exists(f"{T}/frames/{c}/frames.txt"): print('FAILED: drawing stopped at',c,flush=True); sys.exit(1)
            time.sleep(1)
        try: one(c)
        except Exception as x: print('FAILED',c,repr(x)[:300],flush=True)
    print('ALL DONE',len(C),time.strftime('%H:%M:%S',time.gmtime()),flush=True)
