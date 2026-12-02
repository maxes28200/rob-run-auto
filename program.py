import cv2,mss,numpy as np,ctypes,time,tkinter as tk,threading
u=ctypes.windll.user32
p=cv2.imread('interaction.png')
refs=[cv2.imread(f) for f in ('frigo.png','frigo_proche.png','frigo_complet.png')]
assert p is not None and all(x is not None for x in refs),'Reference manquante'
models=[[cv2.resize(t,None,fx=k,fy=k) for k in np.arange(.25,2.51,.25) if min(t.shape[:2])*k>18] for t in refs]
r=tk.Tk()
r.title('AUTO VISION V11')
r.geometry('340x110+170+5')
r.attributes('-topmost',True)
status=tk.StringVar(value='PRET')
cancel=threading.Event()
worker=None
def msg(s):
    r.after(0,lambda:status.set(s))
def key(k,d):
    u.keybd_event(0,k,8 if d else 10,0)
def wait(t):
    if cancel.wait(t):raise InterruptedError()
def tap(k):
    key(k,True)
    wait(.09)
    key(k,False)
def mouse(dx):
    u.mouse_event(1,int(dx),0,0,0)
def release():
    for k in (17,18,1):key(k,False)
    u.mouse_event(4,0,0,0,0)
def stop():
    cancel.set()
    release()
    status.set('STOP')
def grab(s):
    if cancel.is_set():raise InterruptedError()
    return cv2.cvtColor(np.array(s.grab(s.monitors[1])),cv2.COLOR_BGRA2BGR)
def detect(im):
    H,W=im.shape[:2]
    roi=im[int(H*.12):int(H*.72),:]
    best=(0,W/2)
    for q in models[2]:
        if cancel.is_set():raise InterruptedError()
        h,w=q.shape[:2]
        if h>roi.shape[0] or w>W:continue
        scores=cv2.matchTemplate(roi,q,cv2.TM_CCOEFF_NORMED)
        _,v,_,loc=cv2.minMaxLoc(scores)
        if v<.80:continue
        x,y=loc
        crop=roi[y:y+h,x:x+w]
        # Compare upper and lower portions independently.
        n=max(1,h//3)
        scores2=[]
        for aa,bb in ((crop[:n],q[:n]),(crop[n:],q[n:])):
            scores2.append(float(cv2.matchTemplate(aa,bb,cv2.TM_CCOEFF_NORMED)[0,0]))
        if min(scores2)<.72:continue
        if v>best[0]:best=(v,x+w/2)
    return best
def prompt(im):
    H,W=im.shape[:2]
    roi=im[int(H*.15):int(H*.85),int(W*.15):int(W*.95)]
    if p.shape[0]>roi.shape[0] or p.shape[1]>roi.shape[1]:return False
    return cv2.minMaxLoc(cv2.matchTemplate(roi,p,cv2.TM_CCOEFF_NORMED))[1]>=.85
def drag(a,b,W,H):
    u.SetCursorPos(int(a[0]*W),int(a[1]*H))
    wait(.2)
    u.mouse_event(2,0,0,0,0)
    for i in range(1,21):
        f=i/20
        u.SetCursorPos(int((a[0]+(b[0]-a[0])*f)*W),int((a[1]+(b[1]-a[1])*f)*H))
        wait(.025)
    u.mouse_event(4,0,0,0,0)
    wait(.5)
def patch(im,xy):
    H,W=im.shape[:2]
    x,y=int(xy[0]*W),int(xy[1]*H)
    d=max(5,int(W*.017))
    return im[y-d:y+d,x-d:x+d].copy()
def change(a,b):
    return float(np.mean(cv2.absdiff(a,b)))
def run():
    try:
        msg('DEPART 3s')
        wait(3)
        with mss.mss() as s:
            deadline=time.monotonic()+90
            locked=0
            found=False
            while time.monotonic()<deadline:
                im=grab(s)
                H,W=im.shape[:2]
                if locked>=2 and prompt(im):
                    found=True
                    break
                key(17,False)
                v,x=detect(im)
                if v==0:
                    locked=0
                    msg('RECHERCHE FRIGO')
                    for j in range(12):
                        mouse(18)
                        wait(.025)
                    wait(.12)
                    continue
                dx=x-W/2
                msg('FRIGO '+str(round(v*100))+'%')
                if abs(dx)>W*.07:
                    locked=0
                    for j in range(5):
                        mouse(max(-18,min(18,dx*.12)))
                        wait(.025)
                    wait(.10)
                    continue
                locked+=1
                if locked<2:
                    wait(.1)
                    continue
                msg('APPROCHE CONFIRMEE')
                key(17,True)
                for i in range(6):
                    wait(.08)
                    if prompt(grab(s)):
                        found=True
                        break
                key(17,False)
                if found:break
            release()
            if not found:
                msg('FRIGO NON ATTEINT')
                return
            msg('OUVERTURE')
            tap(18)
            wait(1.5)
            im=grab(s)
            H,W=im.shape[:2]
            src=(.319,.365)
            dst=(.461,.365)
            before1=patch(im,src)
            before2=patch(im,dst)
            msg('TRANSFERT LIASSE')
            drag(src,dst,W,H)
            im=grab(s)
            if change(before1,patch(im,src))<7 or change(before2,patch(im,dst))<7:
                msg('TRANSFERT NON CONFIRME')
                return
            tap(1)
            wait(1)
            if not prompt(grab(s)):
                msg('REOUVERTURE NON CONFIRMEE')
                return
            tap(18)
            wait(1.5)
            msg('RETOUR LIASSE')
            drag(dst,src,W,H)
            im=grab(s)
            if change(before1,patch(im,src))>18 or change(before2,patch(im,dst))>18:
                msg('RETOUR NON CONFIRME')
                return
            tap(1)
            msg('SEQUENCE TERMINEE')
    except InterruptedError:
        msg('STOP')
    except Exception as e:
        print(e)
        msg('ERREUR')
    finally:release()
def start():
    global worker
    if worker and worker.is_alive():return
    cancel.clear()
    worker=threading.Thread(target=run,daemon=True)
    worker.start()
tk.Button(r,text='START',bg='lightgreen',width=18,height=2,command=start).grid(row=0,column=0)
tk.Button(r,text='STOP',bg='red',fg='white',width=18,height=2,command=stop).grid(row=0,column=1)
tk.Label(r,textvariable=status).grid(row=1,column=0,columnspan=2)
r.update_idletasks()
hwnd=u.GetParent(r.winfo_id())
u.SetWindowLongW(hwnd,-20,u.GetWindowLongW(hwnd,-20)|0x08000000)
def close():
    stop()
    r.destroy()
r.protocol('WM_DELETE_WINDOW',close)
try:r.mainloop()
finally:release()
