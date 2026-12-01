"""DarkPulse native Windows companion UI. Browser events are collected only by the explicitly installed extension."""
import json, threading, urllib.request, urllib.error, webbrowser, subprocess, sys
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from urllib.parse import urlparse, parse_qs, unquote

ROOT=Path(__file__).resolve().parent
BASE='http://127.0.0.1:5000'
APP_ICON=ROOT/'DarkPulse_icon.ico'
BG='#070b14'; PANEL='#0d1524'; PANEL2='#111d30'; BORDER='#22334a'; TEXT='#e8f0ff'; MUTED='#91a4bf'; RED='#ff405b'; GREEN='#39e6a0'; PURPLE='#9b72ff'; AMBER='#ffbf5c'

def api(path, timeout=2):
    req=urllib.request.Request(BASE+path, headers={'Accept':'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))

def search_term(raw):
    try:
        u=urlparse(raw); q=parse_qs(u.query)
        if u.hostname and ('google.' in u.hostname or u.hostname in ('www.bing.com','bing.com')):
            return (q.get('q') or q.get('query') or [''])[0]
        if u.hostname and 'duckduckgo.com' in u.hostname: return (q.get('q') or [''])[0]
        if u.hostname and 'search.yahoo.com' in u.hostname: return (q.get('p') or [''])[0]
    except Exception: pass
    return ''

class DarkPulseApp:
 def __init__(self, root):
    self.root=root; root.title('DarkPulse | Personal Cyber Defense'); root.geometry('1180x760'); root.minsize(980,650); root.configure(bg=BG)
    # Use the bundled DarkPulse shield as the real Windows title-bar/taskbar icon.
    try:
      if APP_ICON.exists(): root.iconbitmap(str(APP_ICON))
    except Exception:
      pass
    self._style(); self._build(); self.root.after(500,self.refresh)
 def _style(self):
    s=ttk.Style(); s.theme_use('clam'); s.configure('Treeview',background=PANEL,foreground=TEXT,fieldbackground=PANEL,rowheight=29,borderwidth=0); s.configure('Treeview.Heading',background=PANEL2,foreground=MUTED,relief='flat'); s.map('Treeview',background=[('selected','#31245b')],foreground=[('selected','white')]); s.configure('TCombobox',fieldbackground=PANEL,background=PANEL,foreground=TEXT)
 def label(self,parent,text,size=10,color=TEXT,bold=False): return tk.Label(parent,text=text,bg=parent.cget('bg'),fg=color,font=('Segoe UI',size,'bold' if bold else 'normal'))
 def _build(self):
    head=tk.Frame(self.root,bg='#090f1c',height=74); head.pack(fill='x'); head.pack_propagate(False)
    tk.Label(head,text='⬡',font=('Segoe UI Symbol',32,'bold'),fg=RED,bg='#090f1c').pack(side='left',padx=(20,8))
    brand=tk.Frame(head,bg='#090f1c'); brand.pack(side='left',pady=13); self.label(brand,'DARKPULSE',19,TEXT,True).pack(anchor='w'); self.label(brand,'PERSONAL CYBER DEFENSE',8,MUTED,True).pack(anchor='w')
    self.status=tk.Label(head,text='● CONNECTING TO LOCAL SECURITY SERVICE',bg='#090f1c',fg=AMBER,font=('Segoe UI',10,'bold')); self.status.pack(side='right',padx=24)
    body=tk.Frame(self.root,bg=BG); body.pack(fill='both',expand=True)
    side=tk.Frame(body,bg='#090f1c',width=205); side.pack(side='left',fill='y'); side.pack_propagate(False)
    self.page='Protection'; self.nav={}
    for name,ico in [('Protection','◈'),('Browser Activity','◎'),('Threat Events','⚠'),('Device Health','▦'),('Settings','⚙')]:
      b=tk.Button(side,text=f'  {ico}   {name}',anchor='w',command=lambda n=name:self.show_page(n),bg='#090f1c',fg=TEXT,activebackground='#281c4d',activeforeground='white',relief='flat',font=('Segoe UI',10),padx=14,pady=14); b.pack(fill='x',padx=8,pady=2); self.nav[name]=b
    tk.Frame(side,bg=BORDER,height=1).pack(fill='x',padx=12,pady=(22,12)); self.label(side,'LOCAL-FIRST MONITORING',8,MUTED,True).pack(anchor='w',padx=17); self.label(side,'Browser URLs are checked locally.\nNo keystroke or password capture.',9,MUTED).pack(anchor='w',padx=17,pady=8)
    self.main=tk.Frame(body,bg=BG); self.main.pack(side='left',fill='both',expand=True,padx=22,pady=18); self.show_page('Protection')
 def clear(self):
    for w in self.main.winfo_children(): w.destroy()
 def card(self,parent,title,value,sub,color=TEXT):
    f=tk.Frame(parent,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); f.pack(side='left',fill='both',expand=True,padx=(0,10)); self.label(f,title.upper(),9,MUTED,True).pack(anchor='w',padx=15,pady=(14,5)); val=self.label(f,value,22,color,True); val.pack(anchor='w',padx=15); self.label(f,sub,9,MUTED).pack(anchor='w',padx=15,pady=(3,14)); return val
 def show_page(self,name):
    self.page=name; self.clear()
    for n,b in self.nav.items(): b.configure(bg='#281c4d' if n==name else '#090f1c')
    titles={'Protection':('Your device protection','A clear view of this device’s current security signals.'),'Browser Activity':('Browser activity','Observed page URLs and search terms from the installed extension.'),'Threat Events':('Threat events','Security events raised by local URL analysis and device telemetry.'),'Device Health':('Device health','Live telemetry collected from this computer.'),'Settings':('Protection settings','Manage the browser extension and local monitoring.')}
    title,sub=titles[name]; self.label(self.main,title,22,TEXT,True).pack(anchor='w'); self.label(self.main,sub,10,MUTED).pack(anchor='w',pady=(4,18))
    if name=='Protection':
      hero=tk.Frame(self.main,bg='#11172a',highlightbackground='#4a2c64',highlightthickness=1); hero.pack(fill='x',pady=(0,16)); row=tk.Frame(hero,bg='#11172a'); row.pack(fill='x',padx=20,pady=18)
      self.label(row,'◈',32,RED,True).pack(side='left',padx=(0,14)); left=tk.Frame(row,bg='#11172a'); left.pack(side='left',fill='x',expand=True); self.label(left,'PERSONAL SECURITY STATUS',9,MUTED,True).pack(anchor='w'); self.protect_title=self.label(left,'Checking protection…',18,TEXT,True); self.protect_title.pack(anchor='w',pady=3); self.protect_sub=self.label(left,'Waiting for local monitoring data.',10,MUTED); self.protect_sub.pack(anchor='w')
      tk.Button(row,text='OPEN BROWSER ACTIVITY',command=lambda:self.show_page('Browser Activity'),bg=RED,fg='white',activebackground='#d92e49',relief='flat',font=('Segoe UI',9,'bold'),padx=14,pady=10).pack(side='right')
      stats=tk.Frame(self.main,bg=BG); stats.pack(fill='x',pady=(0,16)); self.stat_labels=[]
      for args in [('Browser events','—','Captured navigation records',PURPLE),('Needs attention','—','Medium and higher risk',RED),('CPU usage','—','Current local reading',GREEN),('Memory usage','—','Current local reading',AMBER)]: self.stat_labels.append(self.card(stats,*args))
      self.label(self.main,'RECENT SECURITY ACTIVITY',10,MUTED,True).pack(anchor='w',pady=(5,8)); self.activity=tk.Text(self.main,bg=PANEL,fg=TEXT,insertbackground=TEXT,relief='flat',height=12,font=('Consolas',10),padx=12,pady=10); self.activity.pack(fill='both',expand=True); self.activity.configure(state='disabled')
    elif name in ('Browser Activity','Threat Events'):
      bar=tk.Frame(self.main,bg=BG); bar.pack(fill='x',pady=(0,10)); self.label(bar,'Updates automatically while DarkPulse is running',9,MUTED).pack(side='left'); tk.Button(bar,text='Refresh now',command=self.refresh,bg=PANEL2,fg=TEXT,relief='flat',padx=12,pady=7).pack(side='right')
      cols=('time','site','search','risk','status') if name=='Browser Activity' else ('time','title','severity','risk','status'); self.table=ttk.Treeview(self.main,columns=cols,show='headings');
      headings={'time':'OBSERVED AT','site':'WEBSITE / URL','search':'SEARCH QUERY IN URL','risk':'RISK','status':'RESULT','title':'EVENT','severity':'SEVERITY'}
      widths={'time':145,'site':350,'search':230,'risk':70,'status':125,'title':300,'severity':100}
      for c in cols: self.table.heading(c,text=headings[c]); self.table.column(c,width=widths[c],anchor='w')
      self.table.pack(fill='both',expand=True)
      self.label(self.main,'Privacy: only URLs visible to the installed extension are recorded. Search terms are extracted from supported search-engine URL parameters; text typed but never submitted is not collected.',9,MUTED).pack(anchor='w',pady=10)
    elif name=='Device Health':
      self.health=tk.Text(self.main,bg=PANEL,fg=TEXT,relief='flat',font=('Consolas',11),padx=18,pady=18); self.health.pack(fill='both',expand=True)
    else:
      box=tk.Frame(self.main,bg=PANEL,highlightbackground=BORDER,highlightthickness=1); box.pack(fill='x',pady=8)
      self.label(box,'BROWSER PROTECTION',12,TEXT,True).pack(anchor='w',padx=18,pady=(18,5)); self.label(box,'The extension observes completed HTTP/HTTPS navigations and sends URLs to the local analyzer at 127.0.0.1. High-risk matches open a warning interstitial.',10,MUTED).pack(anchor='w',padx=18)
      tk.Button(box,text='OPEN EXTENSION FOLDER',command=lambda:subprocess.Popen(['explorer',str(ROOT/'browser-extension')]),bg=PURPLE,fg='white',relief='flat',padx=14,pady=9).pack(anchor='w',padx=18,pady=12)
      tk.Button(box,text='OPEN EXTENSION INSTALL GUIDE',command=lambda:webbrowser.open('https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world#load-unpacked'),bg=PANEL2,fg=TEXT,relief='flat',padx=14,pady=9).pack(anchor='w',padx=18,pady=(0,18))
      self.label(self.main,'IMPORTANT',10,AMBER,True).pack(anchor='w',pady=(18,4)); self.label(self.main,'DarkPulse is a prototype, not a full antivirus. It does not capture keystrokes, passwords, cookies, or private messages. It cannot inspect encrypted page contents or detect every threat.',10,MUTED).pack(anchor='w')
 def refresh(self):
    try:
      summary=api('/api/summary'); tele=api('/api/telemetry'); browsers=api('/api/browser-events').get('events',[]); events=api('/api/events').get('events',[]); self.status.configure(text='● LOCAL SERVICE CONNECTED',fg=GREEN)
      if self.page=='Protection':
       if hasattr(self,'protect_title'): self.protect_title.configure(text='Monitoring active' if len(browsers) else 'Ready — no browser events yet'); self.protect_sub.configure(text='Extension connected through local analysis' if browsers else 'Install/enable the extension and browse normally to begin collecting events.')
       for lab,val in zip(self.stat_labels,[str(summary.get('urls',0)),str(summary.get('alerts',0)),str(tele.get('system',{}).get('cpu_percent','—'))+'%',str(tele.get('system',{}).get('memory_percent','—'))+'%']): lab.configure(text=val)
       if hasattr(self,'activity'):
        self.activity.configure(state='normal'); self.activity.delete('1.0','end')
        rows=[]
        for e in browsers[:12]: rows.append(f"[{e.get('severity','Low'):8}] {str(e.get('host',''))[:34]:34} risk={e.get('risk_score',0):>3}  {e.get('detected_at','')}")
        self.activity.insert('end','\n'.join(rows) if rows else 'No browser events recorded yet.\n\nInstall the DarkPulse extension, enable it in your browser, and navigate normally.\nDarkPulse records URLs seen by the extension; it does not record text typed into forms.'); self.activity.configure(state='disabled')
      elif self.page=='Browser Activity' and hasattr(self,'table'):
       for x in self.table.get_children(): self.table.delete(x)
       for e in browsers[:100]:
        raw=e.get('url',''); q=search_term(raw); stamp=e.get('detected_at',''); self.table.insert('','end',values=(stamp,raw[:100],unquote(q)[:80] if q else '—',f"{e.get('risk_score',0)}/100",e.get('severity','Unknown')))
      elif self.page=='Threat Events' and hasattr(self,'table'):
       for x in self.table.get_children(): self.table.delete(x)
       for e in events[:100]: self.table.insert('','end',values=(e.get('detected_at',''),e.get('title',''),e.get('severity',''),f"{e.get('risk_score',0)}/100",e.get('status','')))
      elif self.page=='Device Health' and hasattr(self,'health'):
       self.health.delete('1.0','end'); self.health.insert('end',json.dumps({'system':tele.get('system',{}),'top_processes':tele.get('processes',[])},indent=2))
    except Exception as ex:
      self.status.configure(text='● LOCAL SERVICE OFFLINE',fg=RED)
      if self.page=='Protection' and hasattr(self,'protect_title'): self.protect_title.configure(text='Security service unavailable'); self.protect_sub.configure(text='Use START_DARKPULSE.bat and check darkpulse_launcher.log if this persists.')
    self.root.after(2500,self.refresh)

if __name__=='__main__':
 root=tk.Tk(); app=DarkPulseApp(root); root.mainloop()
