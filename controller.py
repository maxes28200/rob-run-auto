import tkinter as tk
import ctypes
u=ctypes.windll.user32
r=tk.Tk()
r.title('ROB RUN - MANETTE V5')
r.attributes('-topmost',True)
W=min(600,r.winfo_screenwidth()-24)
r.geometry(f'{W}x300+8+{max(0,r.winfo_screenheight()-340)}')
r.configure(bg='#171717')
held=set()
keys=set()
move=set()
def key(k,d):
    u.keybd_event(0,k,8 if d else 10,0)
def release():
    held.clear()
    move.clear()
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
c=tk.Canvas(top,bg='#171717',highlightthickness=0,width=140,height=140);c.grid(row=0,column=2,sticky='nsew')
def draw(dx=0,dy=0):
    c.delete('all')
    x,y=c.winfo_width()/2,c.winfo_height()/2
    rad=min(x,y)-5
    c.create_oval(x-rad,y-rad,x+rad,y+rad,fill='#666666',outline='#999999')
    c.create_oval(x+dx-18,y+dy-18,x+dx+18,y+dy+18,fill='#dddddd',outline='')
def joy(e):
    x,y=e.x-c.winfo_width()/2,e.y-c.winfo_height()/2
    want=set()
    if x>12:want.add(32)
    if x<-12:want.add(30)
    if y>12:want.add(31)
    if y<-12:want.add(17)
    for k in move-want:key(k,False);keys.discard(k)
    for k in want-move:key(k,True);keys.add(k)
    move.clear();move.update(want)
    draw(max(-35,min(35,x)),max(-35,min(35,y)))
def neutral(e=None):
    for k in list(move):key(k,False);keys.discard(k)
    move.clear();draw()
c.bind('<Configure>',lambda e:draw())
c.bind('<ButtonPress-1>',joy);c.bind('<B1-Motion>',joy);c.bind('<ButtonRelease-1>',neutral)
def desktop():
    release()
    u.keybd_event(91,0,0,0);u.keybd_event(68,0,0,0);u.keybd_event(68,0,2,0);u.keybd_event(91,0,2,0)
bottom=tk.Frame(r,bg='#171717');bottom.pack(fill='x',padx=4,pady=4)
for i in range(4):bottom.columnconfigure(i,weight=1,uniform='bottom')
buttons=[btn(bottom,'TIRER',lambda:u.mouse_event(2,0,0,0,0),lambda:u.mouse_event(4,0,0,0,0)),btn(bottom,'VISER',lambda:u.mouse_event(8,0,0,0,0),lambda:u.mouse_event(16,0,0,0,0)),kb(bottom,'COURIR',42),kb(bottom,'ACCROUPI',29),kb(bottom,'INVENTAIRE',15),kb(bottom,'CARTE',50),kb(bottom,'MENU',1),btn(bottom,'BUREAU',desktop,bg='#ffca00')]
for i,b in enumerate(buttons):b.grid(row=i//4,column=i%4,sticky='nsew',padx=2,pady=3,ipady=8)
r.update_idletasks()
hwnd=u.GetParent(r.winfo_id())
u.SetWindowLongW(hwnd,-20,u.GetWindowLongW(hwnd,-20)|0x08000000)
r.protocol('WM_DELETE_WINDOW',lambda:(release(),r.destroy()))
try:
    tick();r.mainloop()
finally:release()
