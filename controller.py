import tkinter as tk
import ctypes
u=ctypes.windll.user32
r=tk.Tk()
r.title('ROB RUN - MANETTE')
r.attributes('-topmost',True)
r.geometry('560x300+5+600')
speed=tk.IntVar(value=90)
held=set()
keys=set()
def key(k,d):
    u.keybd_event(0,k,8 if d else 10,0)
def release():
    held.clear()
    for k in list(keys):key(k,False)
    keys.clear()
    u.mouse_event(4|16,0,0,0,0)
def tick():
    x=int('RIGHT' in held)-int('LEFT' in held)
    y=int('DOWN' in held)-int('UP' in held)
    if x or y:u.mouse_event(1,int(x*speed.get()/5),int(y*speed.get()/5),0,0)
    r.after(25,tick)
def button(parent,label,down,up,row,col):
    b=tk.Button(parent,text=label,width=10,height=2)
    b.grid(row=row,column=col,sticky='nsew')
    b.bind('<ButtonPress-1>',lambda e:down())
    b.bind('<ButtonRelease-1>',lambda e:up())
    return b
def kb(parent,label,k,row,col):
    def down():
        keys.add(k)
        key(k,True)
    def up():
        keys.discard(k)
        key(k,False)
    button(parent,label,down,up,row,col)
a=tk.Frame(r);a.pack(side='top')
for label,d,y,x in [('HAUT','UP',0,1),('GAUCHE','LEFT',1,0),('DROITE','RIGHT',1,2),('BAS','DOWN',2,1)]:
    button(a,label,lambda d=d:held.add(d),lambda d=d:held.discard(d),y,x)
for label,k,y,x in [('AVANCE',17,0,4),('GAUCHE',30,1,3),('DROITE',32,1,5),('RECULE',31,2,4)]:
    kb(a,label,k,y,x)
b=tk.Frame(r);b.pack()
for i,(label,k) in enumerate([('INTERAGIR',18),('SAUTER',57),('RECHARGER',19),('COURIR',42),('ACCROUPI',29),('INVENTAIRE',15),('CARTE',50),('MENU',1)]):
    kb(b,label,k,i//4,i%4)
button(b,'TIRER',lambda:u.mouse_event(2,0,0,0,0),lambda:u.mouse_event(4,0,0,0,0),2,0)
button(b,'VISER',lambda:u.mouse_event(8,0,0,0,0),lambda:u.mouse_event(16,0,0,0,0),2,1)
tk.Button(b,text='STOP',command=release).grid(row=2,column=2)
tk.Scale(r,from_=20,to=180,orient='horizontal',variable=speed,label='Vitesse camera').pack(fill='x')
r.update_idletasks()
hwnd=u.GetParent(r.winfo_id())
u.SetWindowLongW(hwnd,-20,u.GetWindowLongW(hwnd,-20)|0x08000000)
r.protocol('WM_DELETE_WINDOW',lambda:(release(),r.destroy()))
try:
    tick()
    r.mainloop()
finally:release()
