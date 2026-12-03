import ctypes,time
u=ctypes.windll.user32
u.GetForegroundWindow.restype=ctypes.c_void_p
print("Place-toi sur le tapis, face au garage. Clique dans le jeu. Depart dans 10 secondes.",flush=True)
time.sleep(10)
h=u.GetForegroundWindow()
buf=ctypes.create_unicode_buffer(256)
u.GetWindowTextW(ctypes.c_void_p(h),buf,256)
if 'rob' not in buf.value.lower().replace(' ','') or 'run' not in buf.value.lower():raise SystemExit("Rob Run hors focus: "+buf.value)
def check():
    if u.GetForegroundWindow()!=h or u.GetAsyncKeyState(0x77)&0x8000:raise RuntimeError("Arret F8 ou focus perdu")
def key(k,d):u.keybd_event(0,k,8 if d else 10,0)
def walk(k,t):
    check();key(k,True)
    try:
        end=time.monotonic()+t
        while time.monotonic()<end:check();time.sleep(.02)
    finally:key(k,False)
def turn(n):
    for i in range(abs(n)):
        check();u.mouse_event(1,18 if n>0 else -18,0,0,0);time.sleep(.025)
def pause():time.sleep(.8);check()
try:
    print("Garage",flush=True);walk(17,.85);pause()
    print("Voiture",flush=True);turn(-18);walk(17,1.15);pause()
    print("Table",flush=True);turn(34);walk(17,1.35);pause()
    print("Etagere",flush=True);turn(23);walk(17,.95);turn(-18);pause()
    print("Fin du test",flush=True)
except RuntimeError as e:print(e,flush=True)
finally:
    for k in (17,30,31,32):key(k,False)
    if u.GetForegroundWindow()==h:
        u.keybd_event(91,0,0,0);u.keybd_event(68,0,0,0);u.keybd_event(68,0,2,0);u.keybd_event(91,0,2,0)
