# make.py <lang>: one finished film: timing, narration, frames, encode, then what was exported is heard before its frames go.
import sys,os,json,re,subprocess,shutil,time
from build import *
l=sys.argv[1];F=film(l);tot=F['total'];v=f"{T}/{l}-voice.m4a";out=f"{T}/out/{NAME[l]}.mp4";n=len(F['segs']);t0=time.time()
a=[FF,'-hide_banner','-loglevel','error','-y']
for s in F['segs']: a+=['-i',f"{T}/audio/{l}-{s['k']}.mp3"]
f=''.join(f"[{i}:a]aresample=48000,adelay={int((s['start']+.3)*1000)}:all=1[a{i}];" for i,s in enumerate(F['segs']))+''.join(f'[a{i}]' for i in range(n))+f"amix=inputs={n}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur={tot:.3f}[o]"
if not(os.path.exists(v) and os.path.getsize(v)>100000 and abs(secs(v)-tot)<.5 and all(os.path.getmtime(v)>os.path.getmtime(f"{T}/audio/{l}-{s['k']}.mp3") for s in F['segs'])): subprocess.run(a+['-filter_complex',f,'-map','[o]','-ar','48000','-ac','2','-c:a','aac','-b:a','128k',v],check=True);assert abs(secs(v)-tot)<.5
subprocess.run(['node','render.mjs',l],check=True,cwd=T);print('drawn',l,f"{time.time()-t0:.0f}s",flush=True)
subprocess.run([FF,'-nostdin','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',f"{T}/frames/{l}/frames.txt",'-i',v,'-map','0:v','-map','1:a','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','fast','-tune','stillimage','-crf','19','-g','120','-threads','4','-c:a','copy','-movflags','+faststart','-t',f"{tot:.3f}",out],check=True)
e=subprocess.run([FF,'-hide_banner','-i',out,'-map','0:a','-af','silencedetect=noise=-45dB:d=2','-f','null','-'],capture_output=True,text=True).stderr
heard=[int(h)*3600+int(m)*60+float(s) for h,m,s in re.findall(r'time=(\d+):(\d+):([\d.]+)',e)][-1];sil=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)]
assert abs(heard-tot)<.5 and all(x>tot-4.4 for x in sil),(heard,tot,sil)
print('OK',l,os.path.getsize(out)//10**4/100,'MB',tot,'s sound',heard,f"{time.time()-t0:.0f}s",flush=True);shutil.rmtree(f"{T}/frames/{l}")
