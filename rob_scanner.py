import ctypes as C,time,pathlib,json,shutil,subprocess
import cv2 as cv
import numpy as np
import mss
u=C.windll.user32
root=pathlib.Path.home()/'RobRun_Scans'/time.strftime('%Y%m%d_%H%M%S')
images=root/'images'; images.mkdir(parents=True)
print('Retourne dans le jeu. F8 = STOP. Depart dans 15 s.',flush=True)
time.sleep(15)
hwnd=u.GetForegroundWindow(); s=mss.mss()
orb=cv.ORB_create(1800); matcher=cv.BFMatcher(cv.NORM_HAMMING)
records=[]; views=[]; yaw=0; pitch=0; count=0
class Stop(Exception): pass
def check():
 if u.GetAsyncKeyState(119)&32768 or u.GetForegroundWindow()!=hwnd: raise Stop()
def wait(t):
 end=time.monotonic()+t
 while time.monotonic()<end: check(); time.sleep(.025)
def turn(x,y=0):
 global yaw,pitch
 check(); u.mouse_event(1,x,y,0,0); yaw+=x; pitch+=y; wait(.35)
def walk(k,t):
 check(); u.keybd_event(0,k,8,0)
 try: wait(t)
 finally: u.keybd_event(0,k,10,0)
 wait(.35)
def grab():
 check(); a=np.array(s.grab(s.monitors[1]))[:,:,:3].copy()
 g=cv.cvtColor(a,cv.COLOR_BGR2GRAY); h,w=g.shape
 return a,cv.resize(g[int(h*.12):int(h*.82),int(w*.12):int(w*.88)],(640,360))
def similarity(a,b):
 if a is None or b is None or len(b)<2:return 0.
 pairs=matcher.knnMatch(a,b,k=2)
 return sum(len(p)==2 and p[0].distance<.75*p[1].distance for p in pairs)/max(1,len(a))
def capture(force=False):
 global count
 a,g=grab(); d=orb.detectAndCompute(g,None)[1]
 sharp=float(cv.Laplacian(g,cv.CV_64F).var())
 novelty=1-max((similarity(d,v) for v in views[-120:]),default=0)
 if sharp>18 and (force or novelty>.25):
  count+=1; name=f'{count:06d}.png'
  cv.imwrite(str(images/name),a,[cv.IMWRITE_PNG_COMPRESSION,2])
  views.append(d); records.append(dict(image=name,yaw_input=yaw,pitch_input=pitch,sharpness=sharp,novelty=novelty))
  (root/'scan.json').write_text(json.dumps(records,indent=2)); print(count,'images',flush=True)
 return g,d,novelty
def explore():
 stagnant=0
 for step in range(180):
  candidates=[]
  for dx in (-150,0,150):
   turn(dx); _,_,n=capture(); candidates.append((n,yaw)); turn(-dx)
  target=max(candidates,key=lambda x:x[0])[1]; turn(target-yaw)
  before,_,_=capture(True); walk(17,.28); after,_,_=capture(True)
  if float(np.mean(cv.absdiff(before,after)))<2.5:
   stagnant+=1; walk(31,.16); turn(230 if stagnant%2 else -350)
  else: stagnant=0
  if step%5==0:
   for dy in (-65,65,65,-65): turn(0,dy); capture(True)
  if stagnant>=8 or shutil.disk_usage(root).free<2*1024**3: break
try: explore()
except (Stop,KeyboardInterrupt): print('Capture arretee')
finally:
 for k in (17,30,31,32):u.keybd_event(0,k,10,0)
print('Images:',images,flush=True)
colmap=shutil.which('colmap')
if colmap and count>=15:
 sparse=root/'sparse'; sparse.mkdir(); db=root/'database.db'
 for args in [['feature_extractor','--database_path',str(db),'--image_path',str(images),'--ImageReader.single_camera','1'],['sequential_matcher','--database_path',str(db)],['mapper','--database_path',str(db),'--output_path',str(sparse),'--image_path',str(images)]]:
  subprocess.run([colmap,*args],check=True)
else: print('COLMAP absent ou images insuffisantes.')
