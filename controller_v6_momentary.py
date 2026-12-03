import tkinter as tk
import ctypes
u=ctypes.windll.user32
r=tk.Tk()
r.title('ROB RUN - MANETTE V6 ENTREE')
r.attributes('-topmost',True)
r.attributes('-alpha',0.65)
W=min(760,r.winfo_screenwidth()-24)
r.geometry(f'{W}x410+8+{max(0,r.winfo_screenheight()-450)}')
r.configure(bg='#171717')
held=set()
keys=set()
move=set()
def key(k,d):
    u.keybd_event(0,k,8 if d else 10,0)
def release():
    held.clear()
    move.clear()
    for button in navbuttons.values():
        try:button.configure(bg='white')
        except tk.TclError:pass
    for k in list(keys):key(k,False)
    keys.clear()
    u.mouse_event(20,0,0,0,0)
def tick():
    x=int('R' in held)-int('L' in held)
    y=int('D' in held)-int('U' in held)
    if x or y:u.mouse_event(1,x*18,y*18,0,0)
    r.after(25,tick)
def btn(parent,label,down,up=None,bg='white'):
    b=tk.Button(parent,text=label,bg=bg,fg='black',relief='flat',font=('Arial',10,'bold'))
    if up is None:b.configure(command=down)
    else:
        b.bind('<ButtonPress-1>',lambda e:down())
        b.bind('<ButtonRelease-1>',lambda e:up())
    return b
def kb(parent,label,k):
    def down():
        keys.add(k);key(k,True)
    def up():
        keys.discard(k);key(k,False)
    return btn(parent,label,down,up)
top=tk.Frame(r,bg='#171717');top.pack(fill='both',expand=True,padx=4,pady=4)
for i in range(3):top.columnconfigure(i,weight=1,uniform='top')
cam=tk.Frame(top,bg='#171717');cam.grid(row=0,column=0,sticky='nsew')
for i in range(3):cam.columnconfigure(i,weight=1);cam.rowconfigure(i,weight=1)
for label,d,y,x in [('↑','U',0,1),('←','L',1,0),('→','R',1,2),('↓','D',2,1)]:
    btn(cam,label,lambda d=d:held.add(d),lambda d=d:held.discard(d)).grid(row=y,column=x,sticky='nsew',padx=2,pady=2)
mid=tk.Frame(top,bg='#171717');mid.grid(row=0,column=1,sticky='nsew',padx=8)
for label,k in [('INTERAGIR',18),('SAUTER',57),('RECHARGER',19)]:kb(mid,label,k).pack(fill='both',expand=True,pady=3)
nav=tk.Frame(top,bg='#171717');nav.grid(row=0,column=2,sticky='nsew')
navbuttons={}
def stopmove():
    for k in list(move):
        key(k,False);keys.discard(k)
    move.clear()
    for button in navbuttons.values():button.configure(bg='white')
def toggle(k):
    active=k in move
    stopmove()
    if not active:
        move.add(k);keys.add(k);key(k,True)
        navbuttons[k].configure(bg='#62d98b')
for i in range(3):
    nav.columnconfigure(i,weight=1);nav.rowconfigure(i,weight=1)
for label,k,y,x in [('AVANT',17,0,1),('GAUCHE',30,1,0),('DROITE',32,1,2),('ARRIERE',31,2,1)]:
    button=btn(nav,label,lambda k=k:toggle(k),stopmove)
    button.bind('<Leave>',lambda e:stopmove())
    navbuttons[k]=button
    button.grid(row=y,column=x,sticky='nsew',padx=2,pady=2)
btn(nav,'STOP',stopmove,bg='#ffca00').grid(row=1,column=1,sticky='nsew',padx=2,pady=2)
def desktop():
    release()
    u.keybd_event(91,0,0,0);u.keybd_event(68,0,0,0);u.keybd_event(68,0,2,0);u.keybd_event(91,0,2,0)
bottom=tk.Frame(r,bg='#171717');bottom.pack(fill='x',padx=4,pady=4)
for i in range(4):bottom.columnconfigure(i,weight=1,uniform='bottom')
buttons=[btn(bottom,'TIRER',lambda:u.mouse_event(2,0,0,0,0),lambda:u.mouse_event(4,0,0,0,0)),btn(bottom,'VISER',lambda:u.mouse_event(8,0,0,0,0),lambda:u.mouse_event(16,0,0,0,0)),kb(bottom,'COURIR',42),kb(bottom,'ACCROUPI',29),kb(bottom,'INVENTAIRE',15),kb(bottom,'CARTE',50),kb(bottom,'MENU',1),btn(bottom,'BUREAU',desktop,bg='#ffca00')]
for i,b in enumerate(buttons):b.grid(row=i//4,column=i%4,sticky='nsew',padx=2,pady=3,ipady=8)
def cmd_key(paste_only):
    release()
    u.GetForegroundWindow.restype=ctypes.c_void_p
    h=u.GetForegroundWindow()
    buf=ctypes.create_unicode_buffer(512)
    u.GetWindowTextW(ctypes.c_void_p(h),buf,len(buf))
    title=buf.value
    if not title.lower().endswith('command prompt'):
        button=paste if paste_only else enter
        label='COLLER DANS CMD' if paste_only else 'ENTRÉE CMD'
        button.configure(text='CLIQUER SUR CMD')
        r.after(1800,lambda:button.configure(text=label))
        return
    if title.lower().startswith('select '):
        key(1,True);key(1,False)
    if u.GetForegroundWindow()!=h:
        return
    if paste_only:
        key(29,True)
        try:
            key(47,True)
        finally:
            key(47,False);key(29,False)
    else:
        try:
            key(28,True)
        finally:
            key(28,False)
paste=btn(bottom,'COLLER DANS CMD',lambda:cmd_key(True),bg='#9eddff')
enter=btn(bottom,'ENTRÉE CMD',lambda:cmd_key(False),bg='#b9e8bc')
for row,button in enumerate((paste,enter),2):
    button.grid(row=row,column=0,columnspan=4,sticky='nsew',padx=2,pady=3,ipady=6)
opacity_levels=[0.35,0.65,1.0]
opacity_index=1
def change_opacity():
    global opacity_index
    opacity_index=(opacity_index+1)%len(opacity_levels)
    value=opacity_levels[opacity_index]
    r.attributes('-alpha',value)
    opacity_button.configure(text=f'OPACITE {int(value*100)}%')
opacity_button=btn(bottom,'OPACITE 65%',change_opacity,bg='#dddddd')
opacity_button.grid(row=4,column=0,columnspan=4,sticky='nsew',padx=2,pady=2)
r.update_idletasks()
hwnd=u.GetParent(r.winfo_id())
u.SetWindowLongW(hwnd,-20,u.GetWindowLongW(hwnd,-20)|0x08000000)
r.protocol('WM_DELETE_WINDOW',lambda:(release(),r.destroy()))
try:
    tick();r.mainloop()
finally:release()