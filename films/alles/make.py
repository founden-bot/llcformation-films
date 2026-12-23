import build; from build import *
F=film();tot=F['total'];v=T+'/voice.m4a';out=T+'/out/llcformation-costo-llc-todos-los-estados.mp4';n=len(F['segs']);t0=time.time()
a=[FF,'-hide_banner','-loglevel','error','-y']
for s in F['segs']: a+=['-i',f"{T}/audio/ALL-{s['k']}.mp3"]
f=''.join(f"[{i}:a]aresample=48000,adelay={int((s['start']+.3)*1000)}:all=1[a{i}];" for i,s in enumerate(F['segs']))+''.join(f'[a{i}]' for i in range(n))+f"amix=inputs={n}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur={tot:.3f}[o]"
subprocess.run(a+['-filter_complex',f,'-map','[o]','-ar','48000','-ac','2','-c:a','aac','-b:a','128k',v],check=True); assert abs(secs(v)-tot)<.5
subprocess.run(['node','render.mjs','ALL'],check=True,cwd=T,env={**os.environ,'PAGE':'all.html'})
subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',T+'/frames/ALL/frames.txt','-i',v,'-map','0:v','-map','1:a','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','fast','-tune','stillimage','-crf','19','-g','120','-threads','4','-c:a','copy','-movflags','+faststart','-t',f"{tot:.3f}",out],check=True)
e=subprocess.run([FF,'-hide_banner','-i',out,'-map','0:a','-af','silencedetect=noise=-45dB:d=2','-f','null','-'],capture_output=True,text=True).stderr
heard=[int(h)*3600+int(m)*60+float(s) for h,m,s in re.findall(r'time=(\d+):(\d+):([\d.]+)',e)][-1]; sil=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)]
assert abs(heard-tot)<.5 and all(x>tot-4.2 for x in sil),(heard,tot,sil)
print('OK',out,os.path.getsize(out)/1e6,'MB',tot,'s sound',heard,f"{time.time()-t0:.0f}s"); shutil.rmtree(T+'/frames/ALL')
