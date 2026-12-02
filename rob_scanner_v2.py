import ctypes as C,time,pathlib,subprocess
import cv2 as cv,numpy as np,mss
u=C.windll.user32
r=pathlib.Path.home()/'RobRun_Scans'/('V2_'+time.strftime('%Y%m%d_%H%M%S'))
im=r/'images'; im.mkdir(parents=True)
print('15 secondes pour masquer la manette et retourner dans le jeu',flush=True)
time.sleep(15)
hwnd=u.GetForegroundWindow()
s=mss.mss()
orb=cv.ORB_create(2000)
bf=cv.BFMatcher(cv.NORM_HAMMING)
last=None
n=0
class Stop(Exception):pass
def check():
 if u.GetAsyncKeyState(119)&32768 or u.GetForegroundWindow()!=hwnd:raise Stop()
def wait(t):
 end=time.monotonic()+t
 while time.monotonic()<end:check();time.sleep(.03)
def walk(k,t):
 check();u.keybd_event(0,k,8,0)
 try:wait(t)
 finally:u.keybd_event(0,k,10,0)
 wait(.4)
def turn(x):
 check();u.mouse_event(1,x,0,0,0);wait(.4)
def capture():
 global last,n
 check()
 a=np.array(s.grab(s.monitors[1]))[:,:,:3].copy()
 h,w=a.shape[:2]
 a=a[int(h*.15):int(h*.84),int(w*.15):int(w*.85)].copy()
 g=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
 d=orb.detectAndCompute(g,None)[1]
 if d is None or len(d)<100:return False
 if cv.Laplacian(g,cv.CV_64F).var()<20:return False
 if last is not None:
  pairs=bf.knnMatch(last,d,k=2)
  ratio=sum(len(p)==2 and p[0].distance<.75*p[1].distance for p in pairs)/len(last)
  print('Correspondances:',round(ratio,2),flush=True)
  if ratio<.12:return False
 n+=1;cv.imwrite(str(im/f'{n:05d}.png'),a);last=d
 print('Capture',n,'/ 50',flush=True)
 return True
try:
 capture()
 for i in range(90):
  if n>=50:break
  k=32 if (i//6)%2==0 else 30
  walk(k,.15)
  if not capture():
   walk(30 if k==32 else 32,.15)
   turn(35 if i%2 else -35)
   capture()
  if i%6==5:
   walk(17,.22);capture();turn(40);capture()
except (Stop,KeyboardInterrupt):pass
finally:
 for k in (17,30,31,32):u.keybd_event(0,k,10,0)
 u.keybd_event(91,0,0,0);u.keybd_event(68,0,0,0);u.keybd_event(68,0,2,0);u.keybd_event(91,0,2,0)
print('Captures:',n,im,flush=True)
if n>=10:
 import pycolmap as p
 out=r/'sparse';out.mkdir()
 db=str(r/'database.db')
 p.extract_features(db,str(im),camera_mode=p.CameraMode.SINGLE)
 p.match_sequential(db)
 opts=p.IncrementalPipelineOptions()
 opts.multiple_models=False
 models=p.incremental_mapping(db,str(im),str(out),options=opts)
 for k,v in models.items():
  print(v.summary());v.export_PLY(str(r/f'maison_{k}.ply'))
else:print('Pas assez de captures valides')
