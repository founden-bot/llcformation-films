# stills.py <set> <film>: the last picture of every scene on one sheet, to look at before a film goes out
import sys,os,json,subprocess
d,l=sys.argv[1:];os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),d));sys.path.insert(0,os.getcwd())
from build import NAME,FF
from PIL import Image
F=json.load(open(f"films/{l}.json"));S=F['segs'];n=len(S);W=Image.new('RGB',(1920,540*((n+1)//2)))
for i,s in enumerate(S):
    subprocess.run([FF,'-nostdin','-loglevel','error','-y','-ss',f"{s['start']+s['dur']+.2:.2f}",'-i',f"out/{NAME[l]}.mp4",'-frames:v','1','-vf','scale=960:-1','s.jpg'],check=True);W.paste(Image.open('s.jpg'),((i%2)*960,i//2*540))
W.save(f"out/stills-{d}-{l}.jpg",quality=80)
if d=='svc':
    subprocess.run(['node','render.mjs','thumb',l],check=True);Image.open(f"thumbs/{l}.png").convert('RGB').resize((1280,720),Image.LANCZOS).save(f"out/{NAME[l]}.jpg",quality=90)
