# finish.py <set> <film>: the cover picture and a sheet of stills of a state film, to look at before it goes out
import sys,os,json,subprocess,glob
from PIL import Image
d,c=sys.argv[1:];H=os.path.dirname(os.path.abspath(__file__));os.chdir(H+'/'+d);os.makedirs('thumbs',exist_ok=True)
FF=H+'/ff/node_modules/ffmpeg-static/ffmpeg';mp4=glob.glob('out/*.mp4')[0]
subprocess.run(['node','render.mjs','thumb',c],check=True,env={**os.environ,'PAGE':'all.html' if d.startswith('all') else 'index.html'})
Image.open(f'thumbs/{c}.png').convert('RGB').resize((1280,720),Image.LANCZOS).save(mp4[:-4]+'.jpg',quality=92)
S=json.load(open(f'films/{c}.json'))['segs'];n=len(S);W=Image.new('RGB',(1920,540*((n+1)//2)))
for i,s in enumerate(S):
    subprocess.run([FF,'-nostdin','-loglevel','error','-y','-ss',f"{s['start']+s['dur']+.2:.2f}",'-i',mp4,'-frames:v','1','-vf','scale=960:-1','s.jpg'],check=True);W.paste(Image.open('s.jpg'),((i%2)*960,i//2*540))
W.save(f'out/stills-{d}-{c}.jpg',quality=80)
