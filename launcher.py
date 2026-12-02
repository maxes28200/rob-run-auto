import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import urllib.request, subprocess, sys, shutil, threading, ast
ROOT=Path.home()
FILE=ROOT/'rob_run_auto.py'
BACK=ROOT/'rob_run_auto.previous.py'
URL='https://raw.githubusercontent.com/maxes28200/rob-run-auto/main/program.py'
proc=None
r=tk.Tk()
r.title('ROB RUN - Launcher')
r.attributes('-topmost',True)
status=tk.StringVar(value='Ready')
def update():
    def work():
        try:
            with urllib.request.urlopen(URL,timeout=15) as response:
                data=response.read(500000).decode('utf-8')
            ast.parse(data)
            if FILE.exists(): shutil.copy2(FILE,BACK)
            tmp=FILE.with_suffix('.tmp')
            tmp.write_text(data,encoding='utf-8')
            tmp.replace(FILE)
            r.after(0,lambda:status.set('Update ready - review before PLAY'))
        except Exception as e:
            msg=str(e)
            r.after(0,lambda:status.set(msg))
    threading.Thread(target=work,daemon=True).start()
def play():
    global proc
    if proc and proc.poll() is None:return
    if not FILE.exists():
        status.set('Update first')
        return
    if messagebox.askyesno('Run','Run the downloaded Python program?'):
        proc=subprocess.Popen([sys.executable,str(FILE)],cwd=str(ROOT))
        status.set('Running')
def stop():
    if proc and proc.poll() is None:
        status.set('Use STOP in the program to release input safely')
    else:status.set('Not running')
def rollback():
    if proc and proc.poll() is None:return
    if BACK.exists():
        shutil.copy2(BACK,FILE)
        status.set('Previous version restored')
for name,fn in [('UPDATE',update),('PLAY',play),('STOP',stop),('ROLLBACK',rollback)]:
    tk.Button(r,text=name,command=fn,width=14).pack(padx=8,pady=3)
tk.Label(r,textvariable=status,wraplength=280).pack(padx=8,pady=8)
r.mainloop()
