# FFX International Mod Studio v2.1.0
# Developed by Mohammad Bashirinia
# SPDX-License-Identifier: MIT
"""FFX International Mod Studio — launch with Python 3.10+ on Windows."""
import tkinter as tk
from tkinter import ttk, filedialog as fd, messagebox as mb
from pathlib import Path
import json, random, threading, queue, csv, time, sys
import engine as E
import scenarios as S
import iso_format as F
import randomizer as R

APPDIR=Path.home()/'.ffx_mod_studio'; APPDIR.mkdir(exist_ok=True)
SCOPES=['Selected','Regular','Story boss','Arena','Dark / Penance','All classified','Special / unclassified','All (including special)',*E.REGIONS]
class App(tk.Tk):
 def __init__(self):
  super().__init__();self.title('FFX International Mod Studio v2.1.0 | Developed by Mohammad Bashirinia');self.geometry('1320x850');self.minsize(1000,690)
  self.configure(bg='#111827'); self.p=E.Project();self.path=None;self.busy=False;self.cancel=threading.Event();self.q=queue.Queue();self.selected=[];self.preset_index=[];self.current_id=None
  self.iso=tk.StringVar(value=F.DEFAULT);self.status=tk.StringVar(value='Offline database loaded • 361 records');self.summary=tk.StringVar();self.search=tk.StringVar();self.filter=tk.StringVar(value='All');self.only=tk.BooleanVar();self.sort_key='monster_id';self.sort_reverse=False
  self.style=ttk.Style(self);self.style.theme_use('clam');self.style.configure('.',font=('Segoe UI',10),background='#192334',foreground='#e5edf7',fieldbackground='#253449');self.style.configure('TFrame',background='#192334');self.style.configure('TLabel',background='#192334');self.style.configure('TButton',background='#314763',padding=6);self.style.map('TButton',background=[('active','#416488'),('disabled','#273143')]);self.style.configure('TEntry',insertcolor='white');self.style.configure('TCombobox',fieldbackground='#253449',selectbackground='#253449',selectforeground='#fff');self.style.map('TCombobox',fieldbackground=[('readonly','#253449')],foreground=[('readonly','#e5edf7')]);self.style.configure('Treeview',background='#142032',fieldbackground='#142032',foreground='#e5edf7',rowheight=25);self.style.configure('Treeview.Heading',background='#2a3e57',foreground='#f2f6ff');self.style.map('Treeview',background=[('selected','#285e83')]);self.style.configure('TNotebook',background='#111827');self.style.configure('TNotebook.Tab',padding=(13,9),background='#24364b');self.style.map('TNotebook.Tab',background=[('selected','#356181')]);self.style.configure('TLabelframe',background='#192334',foreground='#c8e5fb');self.style.configure('TLabelframe.Label',background='#192334',foreground='#c8e5fb');self.style.configure('Title.TLabel',font=('Segoe UI',20,'bold'),foreground='#9bd8ff');self.style.configure('Sub.TLabel',foreground='#a8bfd5');self.style.configure('TCheckbutton',background='#192334');self.style.configure('TProgressbar',background='#50b5db')
  top=ttk.Frame(self,padding=12);top.pack(fill='x');ttk.Label(top,text='FFX  /  INTERNATIONAL MOD STUDIO',style='Title.TLabel').pack(anchor='w');ttk.Label(top,text='Version 2.1.0  •  Developed by Mohammad Bashirinia',style='Sub.TLabel').pack(anchor='w');ttk.Label(top,textvariable=self.summary,style='Sub.TLabel').pack(anchor='w',pady=(2,6));r=ttk.Frame(top);r.pack(fill='x');ttk.Label(r,text='Original ISO').pack(side='left');ttk.Entry(r,textvariable=self.iso).pack(side='left',fill='x',expand=True,padx=6);self.btn(r,'Browse',self.browse);self.btn(r,'Validate',self.check_iso)
  r=ttk.Frame(top);r.pack(fill='x',pady=(8,0));
  for n,fn in [('New',self.new),('Open scenario',self.open_project),('Save',self.save),('Save as',lambda:self.save(True)),('Undo',lambda:self.act(self.p.back)),('Redo',lambda:self.act(self.p.forward)),('Export CSV',self.export_csv),('Build ISO',self.start_build)]:self.btn(r,n,fn)
  self.nb=ttk.Notebook(self);self.nb.pack(fill='both',expand=True,padx=12,pady=(0,8));self.tabs={}
  for name in ['Monster editor','Scenario library','Bulk lab','Loot & Shops','Change review','Encounter forge','Gauntlet','Run & perks','Analytics','ISO workshop','Help']:
   t=ttk.Frame(self.nb,padding=10);self.nb.add(t,text=name);self.tabs[name]=t
  self.monsters();self.presets();self.bulk();self.loot_tab();self.review();self.encounters();self.gauntlet_tab();self.runs();self.analytics_tab();self.workshop();self.help_tab()
  foot=ttk.Frame(self,padding=(12,5));foot.pack(fill='x',side='bottom');ttk.Label(foot,textvariable=self.status).pack(side='left',fill='x',expand=True);self.progress=ttk.Progressbar(foot,length=180);self.progress.pack(side='right');self.cancel_btn=ttk.Button(foot,text='Cancel job',command=self.cancel.set,state='disabled');self.cancel_btn.pack(side='right',padx=6)
  self.refresh();self.after(100,self.poll);self.protocol('WM_DELETE_WINDOW',self.close);self.bind('<Control-s>',lambda e:self.save());self.bind('<Control-o>',lambda e:self.open_project())
 def btn(self,parent,text,fn,side='left',**kw):
  b=ttk.Button(parent,text=text,command=fn,**kw);b.pack(side=side,padx=(0,5),pady=2);return b
 def act(self,fn):
  try:
   if self.busy:raise ValueError('Wait for the current ISO job or cancel it')
   fn();self.refresh()
  except Exception as e:mb.showerror('FFX Studio',str(e),parent=self)
 def browse(self):
  p=fd.askopenfilename(filetypes=[('PS2 ISO','*.iso'),('All files','*')]);
  if p:self.iso.set(p)
 def text(self,parent,height=10):
  return tk.Text(parent,height=height,bg='#101b2c',fg='#d8eaff',insertbackground='white',font=('Consolas',10),wrap='word',relief='flat',padx=9,pady=8)
 def put(self,w,s):w.configure(state='normal');w.delete('1.0','end');w.insert('1.0',s);w.configure(state='disabled')
 def tree(self,parent,cols,widths,select='extended'):
  f=ttk.Frame(parent);f.pack(fill='both',expand=True);t=ttk.Treeview(f,columns=cols,show='headings',selectmode=select);sy=ttk.Scrollbar(f,orient='vertical',command=t.yview);sx=ttk.Scrollbar(f,orient='horizontal',command=t.xview);t.configure(yscrollcommand=sy.set,xscrollcommand=sx.set);t.grid(row=0,column=0,sticky='nsew');sy.grid(row=0,column=1,sticky='ns');sx.grid(row=1,column=0,sticky='ew');f.rowconfigure(0,weight=1);f.columnconfigure(0,weight=1)
  for c,w in zip(cols,widths):t.heading(c,text=c.replace('_',' ').title());t.column(c,width=w,minwidth=48,stretch=False)
  return t
 def monsters(self):
  t=self.tabs['Monster editor'];r=ttk.Frame(t);r.pack(fill='x');ttk.Label(r,text='Search name / ID').pack(side='left');ttk.Entry(r,textvariable=self.search,width=26).pack(side='left',padx=5);ttk.Combobox(r,textvariable=self.filter,values=['All',*SCOPES[1:]],state='readonly',width=27).pack(side='left',padx=5);ttk.Checkbutton(r,text='Modified only',variable=self.only,command=self.refresh).pack(side='left');self.btn(r,'Select visible',self.select_all);self.btn(r,'Reset selected',lambda:self.act(lambda:self.p.reset(self.selected)));self.search.trace_add('write',lambda *a:self.refresh());self.filter.trace_add('write',lambda *a:self.refresh())
  pane=ttk.Panedwindow(t,orient='horizontal');pane.pack(fill='both',expand=True,pady=8);left=ttk.Frame(pane);right=ttk.Frame(pane,padding=8);pane.add(left,weight=4);pane.add(right,weight=2)
  cols=['monster_id','battle_id','name','category','hp','mp','strength','defense','magic','magic_defense','agility','luck','ap','overkill_ap','gil','overkill','edited'];self.mt=self.tree(left,cols,[65,82,185,145,95,85,75,75,75,105,70,65,75,95,85,95,58]);self.mt.tag_configure('edited',foreground='#8fe2a6');self.mt.bind('<<TreeviewSelect>>',self.on_select)
  for k in cols:self.mt.heading(k,command=lambda k=k:self.sort(k))
  self.detail=ttk.Label(right,text='Select a monster',font=('Segoe UI',14,'bold'));self.detail.pack(anchor='w');grid=ttk.Frame(right);grid.pack(fill='x',pady=8);self.values={};self.orig={}
  for col,text in enumerate(['Attribute','Original','Staged']):ttk.Label(grid,text=text,style='Sub.TLabel').grid(row=0,column=col,sticky='w',padx=3)
  for j,k in enumerate(E.FIELDS,1):
   ttk.Label(grid,text=k.replace('_',' ').title()).grid(row=j,column=0,sticky='w',pady=3);self.orig[k]=ttk.Label(grid,text='—');self.orig[k].grid(row=j,column=1,sticky='w',padx=5);v=tk.StringVar();self.values[k]=v;ttk.Entry(grid,textvariable=v,width=13).grid(row=j,column=2,sticky='ew',pady=3)
  grid.columnconfigure(2,weight=1);r=ttk.Frame(right);r.pack(fill='x');self.btn(r,'Stage values',self.stage);self.btn(r,'Revert monster',lambda:self.act(lambda:self.p.reset([self.current_id])));self.btn(right,'Send to encounter forge',self.send_to_encounter);ttk.Label(right,text='Only the HP field has been confirmed in actual gameplay. Other fields follow the parsed binary layout. Special records may be scripted.',wraplength=310,style='Sub.TLabel').pack(anchor='w',pady=8)
 def sort(self,k):self.sort_reverse=not self.sort_reverse if self.sort_key==k else False;self.sort_key=k;self.refresh()
 def select_all(self):self.mt.selection_set(self.mt.get_children())
 def on_select(self,event=None):
  self.selected=[int(i) for i in self.mt.selection()];self.current_id=self.selected[0] if self.selected else None
  if self.current_id is None:return
  i=self.current_id;r=self.p.values(i);self.detail.configure(text=f"{r['name']}  •  m{i:03} / 0x{4096+i:04X}")
  for k in E.FIELDS:self.orig[k].configure(text=str(self.p.base[i][k]));self.values[k].set(str(r[k]))
 def stage(self):
  def fn():
   if self.current_id is None:raise ValueError('Select a monster')
   self.p.commit({self.current_id:{k:int(v.get()) for k,v in self.values.items()}})
  self.act(fn)
 def refresh(self):
  self.summary.set(f"{self.p.name}  •  361 monsters  /  {len(self.p.edits)} stat edits  /  {sum(map(len,self.p.edits.values()))} field changes  /  {len(self.p.extra.get('modules',{}))} randomized modules"); 
  if hasattr(self,'loot_status'):
   c=self.p.extra;self.loot_status.set('STAGED: '+', '.join(k+' = '+v for k,v in c['modules'].items())+f" | Seed {c['seed']} | {len(c['ids'])} targets" if c else 'No loot/shop configuration staged.')
  if not hasattr(self,'mt'):return
  sel=self.mt.selection();y=self.mt.yview();self.mt.delete(*self.mt.get_children());q=self.search.get().strip().lower();ids=list(self.p.base) if self.filter.get()=='All' else self.p.scope(self.filter.get());
  def vals(i):
   r=self.p.values(i);return {'monster_id':i,'battle_id':f'0x{4096+i:04X}','category':E.category(i),'edited':'*' if i in self.p.edits else '',**r}
  ids=sorted(ids,key=lambda i:vals(i)[self.sort_key],reverse=self.sort_reverse)
  for i in ids:
   r=vals(i)
   if self.only.get() and i not in self.p.edits:continue
   if q and q not in f"{r['name']} {i} m{i:03} {r['battle_id']} {r['category']}".lower():continue
   self.mt.insert('','end',iid=str(i),values=[r[k] for k in self.mt['columns']],tags=('edited',) if i in self.p.edits else ())
  self.mt.selection_set([i for i in sel if self.mt.exists(i)]);self.mt.yview_moveto(y[0]);self.on_select();
  if hasattr(self,'diff'):
   self.diff.delete(*self.diff.get_children())
   for i,updates in sorted(self.p.edits.items()):
    for k,v in updates.items():
     old=self.p.base[i][k];self.diff.insert('','end',values=(i,self.p.base[i]['name'],k,old,v,v-old,f'{v/old:.2f}x' if old else '—'))
  if hasattr(self,'at'):self.analysis_refresh()
 def presets(self):
  t=self.tabs['Scenario library'];r=ttk.Frame(t);r.pack(fill='x');self.pgroup=tk.StringVar(value='All');ttk.Combobox(r,textvariable=self.pgroup,values=['All',*sorted(set(p['group'] for p in S.P))],state='readonly').pack(side='left');self.pgroup.trace_add('write',lambda *a:self.populate_presets());ttk.Label(r,text='Seed').pack(side='left',padx=7);self.pseed=tk.StringVar(value='42');ttk.Entry(r,textvariable=self.pseed,width=10).pack(side='left');self.pmode=tk.StringVar(value='Original');ttk.Combobox(r,textvariable=self.pmode,values=['Original','Current'],state='readonly',width=12).pack(side='left',padx=6);self.btn(r,'Preview',lambda:self.preview_preset(False));self.btn(r,'Stage preset',lambda:self.preview_preset(True));
  r=ttk.Frame(t);r.pack(fill='x',pady=4);ttk.Label(r,text='Player fortune').pack(side='left');self.pquality=tk.StringVar(value=R.PRESET_MODES[0]);ttk.Combobox(r,textvariable=self.pquality,values=R.PRESET_MODES,state='readonly',width=22).pack(side='left',padx=5);ttk.Label(r,text='Target override').pack(side='left');self.pscope=tk.StringVar(value='Preset default');ttk.Combobox(r,textvariable=self.pscope,values=['Preset default',*SCOPES],state='readonly',width=29).pack(side='left',padx=5);ttk.Label(r,text='Very Poor = harder / less reward; Very Excellent = easier / more reward').pack(side='left',padx=4)
  pan=ttk.Panedwindow(t,orient='horizontal');pan.pack(fill='both',expand=True,pady=8);a=ttk.Frame(pan);b=ttk.Frame(pan);pan.add(a,weight=2);pan.add(b,weight=3);self.pt=self.tree(a,['scenario','group'],[245,125],select='browse');self.pt.bind('<<TreeviewSelect>>',lambda e:self.preview_preset(False,quiet=True));self.ptext=self.text(b,20);self.ptext.pack(fill='both',expand=True);self.populate_presets()
 def populate_presets(self):
  self.pt.delete(*self.pt.get_children());
  for i,p in enumerate(S.P):
   if self.pgroup.get() in ('All',p['group']):self.pt.insert('','end',iid=str(i),values=(p['name'],p['group']))
 def preview_preset(self,apply,quiet=False):
  try:
   if not self.pt.selection():return
   if apply and self.busy:raise ValueError('ISO job running')
   p=S.P[int(self.pt.selection()[0])];seed=int(self.pseed.get());out={};clipped=0;lines=[p['name'].upper(),p['description'],'','RULES (static ISO edits)'];source=self.pmode.get().lower()
   # Compose rules per field; overlapping rules use the original/current starting value.
   for j,(scope,rules) in enumerate(p['rules']):
    ids=(scope if isinstance(scope,list) else self.p.scope(scope)) if self.pscope.get()=='Preset default' else self.p.scope(self.pscope.get(),self.selected);d,c=self.p.rule(ids,rules,seed+j,source,True);clipped+=c
    for i,vals in d.items():out.setdefault(i,{}).update(vals)
    lines.append(f'{scope}: {len(ids)} records');lines.extend(f'  {k}: {op} {a:g}'+(f' – {b:g}' if a!=b else '') for k,(op,a,b) in rules.items())
   if not out:raise ValueError('No targets in selected scope')
   quality=self.pquality.get();out=R.apply_quality(out,quality,seed,E.bound)
   lines.extend(['',f'Fortune: {quality} | Scope: {self.pscope.get()}',f'{len(out)} targets • {clipped} recipe values clipped before fortune adjustment','Preview (first 25 records):'])
   for i,d in list(sorted(out.items()))[:25]:lines.append(f"{self.p.base[i]['name']} [{i}]  "+', '.join(f'{k} {self.p.values(i)[k]}→{v}' for k,v in d.items()))
   self.put(self.ptext,'\n'.join(lines))
   if apply:
    self.p.commit(out);self.p.name=p['name'];self.refresh();self.status.set(f"Staged {p['name']} • {len(out)} targets")
  except Exception as ex:
   if not quiet:mb.showerror('Preset',str(ex))
 def bulk(self):
  t=self.tabs['Bulk lab'];r=ttk.Frame(t);r.pack(fill='x');self.bscope=tk.StringVar(value='Regular');ttk.Label(r,text='Target').pack(side='left');ttk.Combobox(r,textvariable=self.bscope,values=SCOPES,state='readonly',width=34).pack(side='left',padx=5);self.bseed=tk.StringVar(value='42');ttk.Label(r,text='Seed').pack(side='left');ttk.Entry(r,textvariable=self.bseed,width=9).pack(side='left',padx=5);self.bsource=tk.StringVar(value='Current');ttk.Combobox(r,textvariable=self.bsource,values=['Original','Current'],state='readonly',width=12).pack(side='left');self.bmin=tk.StringVar(value='0');self.bmax=tk.StringVar(value='2147483647');ttk.Label(r,text='Original HP range').pack(side='left',padx=7);ttk.Entry(r,textvariable=self.bmin,width=9).pack(side='left');ttk.Entry(r,textvariable=self.bmax,width=12).pack(side='left',padx=4)
  r=ttk.Frame(t);r.pack(fill='x',pady=4);self.bquality=tk.StringVar(value=R.PRESET_MODES[0]);ttk.Label(r,text='Player fortune').pack(side='left');ttk.Combobox(r,textvariable=self.bquality,values=R.PRESET_MODES,state='readonly',width=23).pack(side='left',padx=5)
  pan=ttk.Panedwindow(t,orient='horizontal');pan.pack(fill='both',expand=True,pady=8);a=ttk.Frame(pan);b=ttk.Frame(pan);pan.add(a,weight=2);pan.add(b,weight=3);self.rules={};
  for j,header in enumerate(['Field','Operation','A / minimum','B / maximum']):ttk.Label(a,text=header).grid(row=0,column=j,padx=4,pady=5,sticky='w')
  for i,k in enumerate(E.FIELDS,1):
   o=tk.StringVar(value='Keep');v=tk.StringVar(value='1');w=tk.StringVar(value='2');self.rules[k]=(o,v,w);ttk.Label(a,text=k.replace('_',' ').title()).grid(row=i,column=0,sticky='w',pady=4);ttk.Combobox(a,textvariable=o,values=['Keep','Multiply','Add','Set','Random multiplier','Random value','Clamp'],state='readonly',width=17).grid(row=i,column=1,padx=3);ttk.Entry(a,textvariable=v,width=10).grid(row=i,column=2,padx=3);ttk.Entry(a,textvariable=w,width=10).grid(row=i,column=3,padx=3)
  r=ttk.Frame(a);r.grid(row=14,column=0,columnspan=4,sticky='w',pady=8);self.btn(r,'Preview',lambda:self.bulk_action(False));self.btn(r,'Stage',lambda:self.bulk_action(True));self.btn(r,'Clear rules',lambda:[x[0].set('Keep') for x in self.rules.values()]);self.btext=self.text(b);self.btext.pack(fill='both',expand=True);ttk.Label(t,text='Selected refers to the current Monster editor selection. Region lists are curated samples, not verified encounter tables. Randomization is deterministic per seed.',style='Sub.TLabel').pack(anchor='w')
 def bulk_action(self,apply):
  try:
   if apply and self.busy:raise ValueError('ISO job running')
   ids=self.p.scope(self.bscope.get(),self.selected);lo=int(self.bmin.get());hi=int(self.bmax.get());ids=[i for i in ids if lo<=self.p.base[i]['hp']<=hi];rules={}
   for k,(o,a,b) in self.rules.items():
    if o.get()=='Keep':continue
    x=float(a.get());y=float(b.get()) if o.get() in ('Random multiplier','Random value','Clamp') else x
    if x>y:raise ValueError(f'{k}: minimum exceeds maximum')
    rules[k]=(o.get(),x,y)
   if not ids or not rules:raise ValueError('Choose targets and at least one operation')
   d,c=self.p.rule(ids,rules,int(self.bseed.get()),self.bsource.get().lower(),True);d=R.apply_quality(d,self.bquality.get(),int(self.bseed.get()),E.bound);lines=[f'{len(ids)} targets, {c} recipe values clipped before fortune adjustment',f'Fortune: {self.bquality.get()}','']
   for i,v in list(d.items())[:100]:lines.append(f"{self.p.base[i]['name']} [{i}]  "+', '.join(f'{k}: {self.p.values(i)[k]} → {n}' for k,n in v.items()))
   self.put(self.btext,'\n'.join(lines));
   if apply:self.p.commit(d);self.refresh();self.status.set(f'Staged bulk rule for {len(ids)} records')
  except Exception as ex:mb.showerror('Bulk lab',str(ex))
 def loot_tab(self):
  t=self.tabs['Loot & Shops'];ttk.Label(t,text='Seeded loot, equipment and merchant randomizer',font=('Segoe UI',15,'bold')).pack(anchor='w');r=ttk.Frame(t);r.pack(fill='x',pady=7)
  self.lseed=tk.StringVar(value='42');self.lscope=tk.StringVar(value='Regular');self.lexpand=tk.BooleanVar(value=False);self.lquality=tk.StringVar(value=R.MODES[0]);self.lrecipe=tk.StringVar(value='Shops only')
  ttk.Label(r,text='Seed').pack(side='left');ttk.Entry(r,textvariable=self.lseed,width=12).pack(side='left',padx=5);self.btn(r,'New seed',lambda:self.lseed.set(str(random.SystemRandom().randrange(2**63))));ttk.Label(r,text='Monster targets').pack(side='left');ttk.Combobox(r,textvariable=self.lscope,values=SCOPES,state='readonly',width=30).pack(side='left',padx=5);ttk.Checkbutton(r,text='Expanded item shop pool (enemy loot)',variable=self.lexpand).pack(side='left',padx=5)
  r=ttk.Frame(t);r.pack(fill='x',pady=4);ttk.Label(r,text='Recipe').pack(side='left');self.lrecipes={'Shops only':['shops','gearshops'],'Item shop test':['shops'],'Equipment shop test':['gearshops'],'Total chaos':list(R.MODULES),'Treasure hunters':['items','gear','steal','bribe'],'Merchant roulette':['shops','gearshops','prices'],'Gear lottery':['gear','gearshops'],'Thief economy':['steal','bribe','prices'],'Crafting paradise':['customize','shops','prices'],'Loot scarcity':['gear','items','steal','bribe','prices'],'All off':[]};ttk.Combobox(r,textvariable=self.lrecipe,values=list(self.lrecipes),state='readonly',width=21).pack(side='left',padx=5);ttk.Label(r,text='Fortune').pack(side='left');ttk.Combobox(r,textvariable=self.lquality,values=R.MODES,state='readonly',width=23).pack(side='left',padx=5);self.btn(r,'Load recipe',self.loot_recipe)
  grid=ttk.Frame(t);grid.pack(fill='x',pady=4);self.lmods={}
  for n,(k,desc) in enumerate(R.MODULES.items()):
   v=tk.StringVar(value='Off');self.lmods[k]=v;ttk.Label(grid,text=desc).grid(row=n,column=0,sticky='w',pady=3,padx=3);ttk.Combobox(grid,textvariable=v,values=['Off',*R.MODES],state='readonly',width=23).grid(row=n,column=1,sticky='w',padx=8)
  ttk.Label(t,text='Very Poor = scarce/weak loot and high prices. Very Excellent = generous/strong loot and discounts. Mixed selects a tier per monster or linked stock group. Shop compression, sizes and allocation entries stay unchanged. Monster scope applies only to rewards.',wraplength=1050,style='Sub.TLabel').pack(anchor='w',pady=4)
  r=ttk.Frame(t);r.pack(fill='x');self.btn(r,'Preview from original ISO',self.loot_preview);self.btn(r,'Stage configuration',self.loot_stage);self.btn(r,'Load staged settings',self.loot_load);self.btn(r,'Clear staged',lambda:self.act(lambda:self.p.set_extra({})));self.loot_status=tk.StringVar();ttk.Label(t,textvariable=self.loot_status,wraplength=1100,style='Sub.TLabel').pack(anchor='w',pady=5);self.ltext=self.text(t,8);self.ltext.pack(fill='both',expand=True);self.loot_recipe()
 def loot_recipe(self):
  for k,v in self.lmods.items():v.set(self.lquality.get() if k in self.lrecipes[self.lrecipe.get()] else 'Off')
 def loot_config(self):
  return R.config(int(self.lseed.get()),self.p.scope(self.lscope.get(),self.selected),{k:v.get() for k,v in self.lmods.items() if v.get()!='Off'},self.lexpand.get())
 def loot_stage(self):
  def fn():
   c=self.loot_config();self.p.set_extra(c);self.put(self.ltext,'Configuration staged. Build ISO generates the exact deterministic edits from the original disc. Preview checks binary layouts and lists changes without writing.');self.status.set('Extended randomizer staged')
  self.act(fn)
 def loot_load(self):
  c=self.p.extra
  if not c:
   for v in self.lmods.values():v.set('Off')
   return
  self.lseed.set(str(c['seed']));self.lexpand.set(c['expanded'])
  for k,v in self.lmods.items():v.set(c['modules'].get(k,'Off'))
  matches=[s for s in SCOPES[1:] if self.p.scope(s)==c['ids']]
  if matches:self.lscope.set(matches[0])
  else:
   self.lscope.set('Selected');self.filter.set('All');self.search.set('');self.only.set(False);self.refresh();self.mt.selection_set([str(i) for i in c['ids']]);self.on_select()
 def loot_preview(self):
  try:
   if self.busy:raise ValueError('ISO job running')
   c=self.loot_config()
   if not c['modules']:raise ValueError('Enable at least one randomizer module')
   self.status.set('Reading original ISO and validating randomizer resources…');self.update_idletasks()
   n,m,report=E.preview_extended(self.iso.get(),self.p,c)
   self.put(self.ltext,f'PREVIEW — {n} monster reward records / {m} global compressed resources changed\nSeed {c["seed"]} | {len(c["ids"])} monster targets\n\n'+'\n'.join(report));self.status.set('Randomizer preview complete. Nothing written.')
  except Exception as e:self.status.set('Randomizer preview failed');mb.showerror('Loot & Shops',str(e))
 def review(self):
  t=self.tabs['Change review'];r=ttk.Frame(t);r.pack(fill='x');self.btn(r,'Undo',lambda:self.act(self.p.back));self.btn(r,'Redo',lambda:self.act(self.p.forward));self.btn(r,'Reset all',lambda:self.act(lambda:self.p.reset()) if mb.askyesno('Reset','Remove all staged changes?') else None);self.btn(r,'Export patch JSON',lambda:self.save(True));self.btn(r,'Revert selected fields',self.revert_fields);self.diff=self.tree(t,['id','name','field','original','new','delta','ratio'],[65,230,150,110,110,110,90]);
 def revert_fields(self):
  def fn():
   d={}
   for key in self.diff.selection():
    i,_,k,*_=self.diff.item(key,'values');i=int(i);d.setdefault(i,{})[k]=self.p.base[i][k]
   self.p.commit(d)
  self.act(fn)
 def encounters(self):
  t=self.tabs['Encounter forge'];r=ttk.Frame(t);r.pack(fill='x');ttk.Label(r,text='Build experimental formations (1–4 enemies)').pack(side='left');self.escope=tk.StringVar(value='Regular');ttk.Combobox(r,textvariable=self.escope,values=SCOPES[1:],state='readonly',width=29).pack(side='left',padx=7);self.ecount=tk.StringVar(value='3');ttk.Spinbox(r,textvariable=self.ecount,from_=1,to=4,width=4).pack(side='left');self.eseed=tk.StringVar(value='42');ttk.Entry(r,textvariable=self.eseed,width=9).pack(side='left',padx=6);self.btn(r,'Randomize',self.random_enc);self.btn(r,'Next seed',lambda:(self.eseed.set(str(int(self.eseed.get())+1)),self.random_enc()));
  r=ttk.Frame(t);r.pack(fill='x',pady=3);ttk.Label(r,text='Random formation fortune (HP / AP ranking)').pack(side='left');self.equality=tk.StringVar(value=R.PRESET_MODES[0]);ttk.Combobox(r,textvariable=self.equality,values=R.PRESET_MODES,state='readonly',width=23).pack(side='left',padx=5)
  self.options=[f"{i:03} | {r['name']} | 0x{4096+i:04X}" for i,r in self.p.base.items()];self.slots=[];r=ttk.Frame(t);r.pack(fill='x',pady=8)
  for i in range(4):
   v=tk.StringVar(value=self.options[22] if i<3 else '(empty)');self.slots.append(v);ttk.Combobox(r,textvariable=v,values=['(empty)',*self.options],width=27).pack(side='left',fill='x',expand=True,padx=3)
  r=ttk.Frame(t);r.pack(fill='x');self.template=tk.StringVar(value='Four Dinonix');templates={'Four Dinonix':[22]*4,'Wolf pack':[9,10,11,12],'Elemental council':[77,78,79,80],'Bomb squad':[193,194,313],'Tonberry family':[223,224,317],'Omega guardians':[49,86,95],'Malboro nightmare':[64,65,304],'Cactuar jackpot':[207,208,314],'Iron legion':[181,182,184,310],'Dark trial':[334],'Penance trial':[344],'Arena champions':[276,279,280]};self.templates=templates;ttk.Combobox(r,textvariable=self.template,values=list(templates),state='readonly',width=26).pack(side='left');self.btn(r,'Load formation',lambda:self.set_slots(templates[self.template.get()]));ttk.Label(r,text='CE address').pack(side='left');self.address=tk.StringVar(value='0x212323F4');ttk.Entry(r,textvariable=self.address,width=14).pack(side='left',padx=5);self.btn(r,'Generate Lua',self.gen_lua);self.btn(r,'Save Lua',self.save_lua);self.btn(r,'Copy Lua',self.copy_lua)
  r=ttk.Frame(t);r.pack(fill='x',pady=4);ttk.Label(r,text='Optional expected 8 original hex words:').pack(side='left');self.expected=tk.StringVar();ttk.Entry(r,textvariable=self.expected).pack(side='left',fill='x',expand=True,padx=5)
  self.etext=self.text(t);self.etext.pack(fill='both',expand=True,pady=6);ttk.Label(t,text='Only four Dinonix was previously verified. This is manual CE Lua, not an ISO encounter editor. Mixed bosses, models and scripted enemies can crash or softlock; use a backup save and verify address each encounter.',wraplength=1100,style='Sub.TLabel').pack(anchor='w');self.gen_lua()
 def set_slots(self,ids):
  for i,v in enumerate(self.slots):v.set(self.options[ids[i]] if i<len(ids) else '(empty)')
 def random_enc(self):
  try:
   pool=self.p.scope(self.escope.get());n=int(self.ecount.get());
   if not 1<=n<=4 or not pool:raise ValueError('Choose 1–4 enemies and a nonempty scope')
   rng=random.Random(int(self.eseed.get()));quality=self.equality.get()
   if quality!=R.PRESET_MODES[0]:
    def score(i):
     v=self.p.values(i);return (v['ap']+v['gil']*.1+1)/(v['hp']+1)**.7
    self.set_slots([R.pick(pool,R.rank(quality,rng),rng,score) for _ in range(n)])
   else:self.set_slots(rng.choices(pool,k=n))
   self.gen_lua()
  except Exception as e:mb.showerror('Encounter',str(e))
 def send_to_encounter(self):
  if self.selected:self.set_slots(self.selected[:4]);self.nb.select(self.tabs['Encounter forge']);self.gen_lua()
 def gen_lua(self):
  try:
   ids=[int(v.get().split('|')[0].strip()) for v in self.slots if v.get()!='(empty)'];exp=[int(x,16) for x in self.expected.get().replace(',',' ').split()] or None;self.lua=E.formation_lua(ids,int(self.address.get(),0),exp);total=sum(self.p.values(i)['hp'] for i in ids);ap=sum(self.p.values(i)['ap'] for i in ids);self.put(self.etext,f'-- Staged data: total HP {total:,}; nominal AP {ap:,}\n'+self.lua)
  except Exception as e:mb.showerror('Lua generation',str(e))
 def save_lua(self):
  p=fd.asksaveasfilename(defaultextension='.lua',filetypes=[('Lua','*.lua')]);
  if p:Path(p).write_text(self.lua,encoding='utf-8')
 def copy_lua(self):self.clipboard_clear();self.clipboard_append(self.lua);self.status.set('Lua copied')
 def gauntlet_tab(self):
  t=self.tabs['Gauntlet'];ttk.Label(t,text='Seeded boss ladder & battle event deck',font=('Segoe UI',15,'bold')).pack(anchor='w');r=ttk.Frame(t);r.pack(fill='x',pady=8);self.gscope=tk.StringVar(value='Regular');ttk.Combobox(r,textvariable=self.gscope,values=SCOPES[1:],state='readonly',width=27).pack(side='left',padx=3);self.gvars={}
  for name,val in [('Seed','42'),('Rounds','20'),('Slots','3'),('Start HP','500'),('End HP','100000'),('Boss every','5')]:
   ttk.Label(r,text=name).pack(side='left',padx=(5,2));v=tk.StringVar(value=val);self.gvars[name]=v;ttk.Entry(r,textvariable=v,width=8).pack(side='left')
  r=ttk.Frame(t);r.pack(fill='x');self.gquality=tk.StringVar(value=R.PRESET_MODES[0]);ttk.Label(r,text='Fortune (scales round HP target)').pack(side='left');ttk.Combobox(r,textvariable=self.gquality,values=R.PRESET_MODES,state='readonly',width=22).pack(side='left',padx=4);self.btn(r,'Generate deck',self.gen_deck);self.btn(r,'Send selected round to forge',self.deck_to_forge);self.btn(r,'Export deck JSON',self.export_deck);self.btn(r,'Export all Lua scripts',self.export_deck_lua);self.deck=[];self.gt=self.tree(t,['round','type','target hp','actual hp','enemies','ap','event','rule'],[60,70,95,95,295,75,145,320],select='browse');ttk.Label(t,text='Uses staged stats when choosing enemies. Boss rounds use separate boss pool; HP targets are approximate. Events are manual rules, not game hooks. Mixed formations are experimental.',wraplength=1080,style='Sub.TLabel').pack(anchor='w',pady=5)
 def gen_deck(self):
  try:
   v=[int(x.get()) for x in self.gvars.values()];self.deck=E.gauntlet(self.p,self.p.scope(self.gscope.get()),*v,quality=self.gquality.get());self.gt.delete(*self.gt.get_children())
   for j,d in enumerate(self.deck):self.gt.insert('','end',iid=str(j),values=(d['round'],d['type'],d['target_hp'],d['actual_hp'],', '.join(d['names']),d['ap'],d['event'],d['rule']))
   self.status.set(f'Generated {len(self.deck)} rounds')
  except Exception as e:mb.showerror('Gauntlet',str(e))
 def deck_to_forge(self):
  if not self.gt.selection():return
  self.set_slots(self.deck[int(self.gt.selection()[0])]['ids']);self.nb.select(self.tabs['Encounter forge']);self.gen_lua()
 def export_deck(self):
  if not self.deck:return
  p=fd.asksaveasfilename(defaultextension='.json',initialfile='gauntlet.json');
  if p:Path(p).write_text(json.dumps(self.deck,indent=2),encoding='utf-8')
 def export_deck_lua(self):
  if not self.deck:return
  import zipfile
  p=fd.asksaveasfilename(defaultextension='.zip',initialfile='gauntlet_lua.zip');
  if not p:return
  try:
   addr=int(self.address.get(),0)
   with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
    for d in self.deck:z.writestr(f"round_{d['round']:03}.lua",'-- '+d['event']+': '+d['rule']+'\n'+E.formation_lua(d['ids'],addr))
    z.writestr('deck.json',json.dumps(self.deck,indent=2))
  except Exception as e:mb.showerror('Export',str(e))
 def analytics_tab(self):
  t=self.tabs['Analytics'];r=ttk.Frame(t);r.pack(fill='x');self.ascope=tk.StringVar(value='All classified');ttk.Combobox(r,textvariable=self.ascope,values=SCOPES,state='readonly',width=30).pack(side='left');self.btn(r,'Refresh analysis',self.analysis_refresh);self.btn(r,'Export analysis CSV',self.analysis_export);self.at=self.tree(t,['group','field','count','original avg','staged avg','ratio','minimum','maximum','changed'],[175,150,70,125,125,85,110,110,80]);ttk.Label(t,text='Stat averages are descriptive, not predicted battle difficulty. Ratios compare sums; zeros show a dash.',style='Sub.TLabel').pack(anchor='w',pady=5);self.analysis_refresh()
 def analysis_refresh(self):
  self.analysis_rows=E.analytics(self.p,self.p.scope(self.ascope.get(),self.selected));self.at.delete(*self.at.get_children())
  for d in self.analysis_rows:self.at.insert('','end',values=d)
 def analysis_export(self):
  self.analysis_refresh();p=fd.asksaveasfilename(defaultextension='.csv',initialfile='balance_analysis.csv');
  if p:
   with open(p,'w',newline='',encoding='utf-8-sig') as f:w=csv.writer(f);w.writerow(self.at['columns']);w.writerows(self.analysis_rows)
 def runs(self):
  t=self.tabs['Run & perks'];self.runfile=APPDIR/'run.json';self.run={'mode':S.CHALLENGES[0][0],'wins':0,'losses':0,'tokens':0,'perks':[],'history':[],'offers':[],'rewarded':0,'seed':42,'ended':False,'quality':R.PRESET_MODES[0]};
  try:
   if self.runfile.exists():self.run.update(json.loads(self.runfile.read_text(encoding='utf-8')))
  except Exception:pass
  r=ttk.Frame(t);r.pack(fill='x');self.runmode=tk.StringVar(value=self.run['mode']);ttk.Combobox(r,textvariable=self.runmode,values=[c[0] for c in S.CHALLENGES],state='readonly',width=25).pack(side='left');self.runseed=tk.StringVar(value=str(self.run['seed']));ttk.Label(r,text='Seed').pack(side='left',padx=5);ttk.Entry(r,textvariable=self.runseed,width=8).pack(side='left');self.btn(r,'New run',self.new_run);self.btn(r,'Log victory',lambda:self.log_run(True));self.btn(r,'Log defeat',lambda:self.log_run(False));self.btn(r,'Export journal',self.export_run);self.btn(r,'Spend token',lambda:self.token(-1));self.btn(r,'Bonus token',lambda:self.token(1));r=ttk.Frame(t);r.pack(fill='x',pady=4);self.runquality=tk.StringVar(value=self.run.get('quality',R.PRESET_MODES[0]));ttk.Label(r,text='Run fortune (new run; manual tokens per victory)').pack(side='left');ttk.Combobox(r,textvariable=self.runquality,values=R.PRESET_MODES,state='readonly',width=23).pack(side='left',padx=5);self.runstats=ttk.Label(t,font=('Segoe UI',15,'bold'));self.runstats.pack(anchor='w',pady=8)
  pan=ttk.Panedwindow(t,orient='horizontal');pan.pack(fill='both',expand=True);a=ttk.Frame(pan);b=ttk.Frame(pan);pan.add(a,weight=1);pan.add(b,weight=1);ttk.Label(a,text='Choose a perk (every 5 wins)').pack(anchor='w');self.offers=ttk.Frame(a);self.offers.pack(fill='x');ttk.Label(a,text='Run journal & acquired perks').pack(anchor='w',pady=5);self.rtext=self.text(a);self.rtext.pack(fill='both',expand=True);ttk.Label(b,text='Challenge rules & manual perk catalogue').pack(anchor='w');w=self.text(b);w.pack(fill='both',expand=True);self.put(w,'MANUAL TRACKER — not automatic game modifications.\n\n'+'\n\n'.join(n+'\n'+d for n,d in S.CHALLENGES)+'\n\nPERKS\n'+'\n\n'.join(f'{n} [{c}]\n{d}' for n,c,d in S.PERKS));self.run_refresh()
 def run_refresh(self):
  r=self.run;self.runstats.configure(text=f"{r['mode']}  •  {r.get('quality',R.PRESET_MODES[0])}  •  {r['wins']} wins  /  {r['losses']} defeats  /  {r['tokens']} tokens"+('  •  ENDED' if r['ended'] else ''))
  for w in self.offers.winfo_children():w.destroy()
  for i in r['offers']:
   n,c,d=S.PERKS[i];w=ttk.Frame(self.offers);w.pack(fill='x',pady=2);self.btn(w,n,lambda i=i:self.claim(i));ttk.Label(w,text=d,wraplength=310).pack(side='left',fill='x',expand=True)
  self.put(self.rtext,'ACTIVE PERKS\n'+'\n'.join(S.PERKS[i][0]+': '+S.PERKS[i][2] for i in r['perks'])+'\n\nHISTORY\n'+'\n'.join(reversed(r['history'][-150:])))
  try:self.runfile.write_text(json.dumps(r,indent=2),encoding='utf-8')
  except OSError as ex:self.status.set(str(ex))
 def new_run(self):
  if not mb.askyesno('New run','Replace current run journal? Export it first if needed.'):return
  try:seed=int(self.runseed.get())
  except ValueError:mb.showerror('Run','Seed must be an integer');return
  self.run={'mode':self.runmode.get(),'wins':0,'losses':0,'tokens':0,'perks':[],'history':[],'offers':[],'rewarded':0,'seed':seed,'ended':False,'quality':self.runquality.get()};self.run_refresh()
 def offer(self):
  r=self.run;pool=[i for i in range(len(S.PERKS)) if i not in r['perks']]
  if not r['offers'] and r['wins']//5>r['rewarded'] and pool:r['offers']=random.Random(r['seed']+r['rewarded']).sample(pool,min(3,len(pool)))
 def log_run(self,win):
  r=self.run
  if r['ended']:mb.showinfo('Run','Start a new run first.');return
  if win:
   r['wins']+=1;mode=r.get('quality',R.PRESET_MODES[0]);rng=R.rng_for(r['seed'],'run',r['wins']);tokens=1 if mode==R.PRESET_MODES[0] else (0,1,1,2,3,5)[R.rank(mode,rng)];r['tokens']+=tokens;self.offer()
  else:
   r['losses']+=1
   if r['mode'] in ('Roguelike pilgrimage','Ironman') and mb.askyesno('Run defeat','End run? Choose No only if your rules allow continuation.'):r['ended']=True
  r['history'].append(time.strftime('%Y-%m-%d %H:%M')+(f' Victory +{tokens} tokens' if win else ' Defeat'));self.run_refresh()
 def claim(self,i):
  if i not in self.run['offers'] or self.run['ended']:return
  r=self.run;r['perks'].append(i);r['offers']=[];r['rewarded']+=1;r['history'].append('Acquired '+S.PERKS[i][0]);self.offer();self.run_refresh()
 def token(self,n):
  if self.run['ended'] or self.run['tokens']+n<0:return
  self.run['tokens']+=n;self.run['history'].append(f'Manual token adjustment {n:+}');self.run_refresh()
 def export_run(self):
  p=fd.asksaveasfilename(defaultextension='.json');
  if p:Path(p).write_text(json.dumps(self.run,indent=2),encoding='utf-8')
 def workshop(self):
  t=self.tabs['ISO workshop'];ttk.Label(t,text='Read-only source • Verified output copy',font=('Segoe UI',16,'bold')).pack(anchor='w');ttk.Label(t,text='Select the original SLPS-25088 ISO above. Validation compares every monster record against your uploaded original database. Build creates a NEW 4.53 GB ISO, then verifies every staged record and the allocation table. No original file is modified.',wraplength=1050).pack(anchor='w',pady=8);r=ttk.Frame(t);r.pack(fill='x');self.btn(r,'Validate original',self.check_iso);self.btn(r,'Build modified ISO',self.start_build);self.btn(r,'Open project folder',self.open_folder);self.btn(r,'Clear log',lambda:self.put(self.log,''));ttk.Label(t,text='Scenario notes (included in patch JSON)').pack(anchor='w',pady=(10,3));self.notes=self.text(t,5);self.notes.pack(fill='x');ttk.Label(t,text='Job log').pack(anchor='w',pady=5);self.log=self.text(t);self.log.pack(fill='both',expand=True)
 def open_folder(self):
  import os
  if os.name=='nt':os.startfile(str(self.path.parent if self.path else E.ROOT))
  else:mb.showinfo('Folder',str(self.path.parent if self.path else E.ROOT))
 def logline(self,msg):
  self.log.configure(state='normal');self.log.insert('end',str(msg)+'\n');self.log.see('end');self.log.configure(state='disabled')
 def sync_notes(self):self.p.notes=self.notes.get('1.0','end-1c')
 def new(self):
  if self.busy:return
  if (self.p.edits or self.p.extra) and not mb.askyesno('New','Discard staged edits?'):return
  self.p=E.Project();self.path=None;self.notes.delete('1.0','end');self.loot_load();self.refresh()
 def open_project(self):
  if self.busy:return
  path=fd.askopenfilename(filetypes=[('FFX scenario / patch','*.json'),('All files','*')]);
  if not path:return
  def fn():
   if (self.p.edits or self.p.extra) and not mb.askyesno('Open','Replace current staged edits?'):return
   p=E.Project();p.restore(json.loads(Path(path).read_text(encoding='utf-8-sig')));self.p=p;self.path=Path(path);self.notes.delete('1.0','end');self.notes.insert('1.0',p.notes);self.loot_load();self.status.set('Scenario loaded')
  self.act(fn)
 def save(self,as_new=False):
  try:
   self.sync_notes();p=fd.asksaveasfilename(defaultextension='.json',initialfile=self.p.name+'.json',filetypes=[('FFX scenario / patch','*.json')]) if as_new or self.path is None else str(self.path)
   if not p:return
   Path(p).write_text(json.dumps(self.p.serialize(),indent=2,ensure_ascii=False),encoding='utf-8');self.path=Path(p);self.status.set('Saved '+str(p))
  except Exception as e:mb.showerror('Save',str(e))
 def export_csv(self):
  try:
   p=fd.asksaveasfilename(defaultextension='.csv',initialfile='monsters_modified.csv');
   if p:self.p.export_csv(p);self.status.set('CSV exported')
  except Exception as e:mb.showerror('Export',str(e))
 def check_iso(self):
  path=self.iso.get();base=self.p.base
  def job():
   dif=E.inspect_iso(path,base)
   if dif:raise ValueError(f'{len(dif)} records differ from original. Examples: {dif[:12]}. Use original ISO.')
   return 'Validated all 361 records against original database.'
  self.worker(job,'Validating source…')
 def start_build(self):
  if self.busy:return
  if not self.p.edits and not self.p.extra:mb.showinfo('Build','Stage some edits first.');return
  source=self.iso.get();out=fd.asksaveasfilename(defaultextension='.iso',initialfile='FFX-'+''.join(c if c.isalnum() or c in '-_' else '-' for c in self.p.name)+'.iso',filetypes=[('ISO','*.iso')]);
  if not out:return
  if not mb.askyesno('Build new ISO',f"Create a new 4.53 GB ISO with {len(self.p.edits)} stat records and {len(self.p.extra.get('modules',{}))} loot/shop modules?\n\n{out}"):return
  snapshot=E.Project(self.p.base);snapshot.restore(self.p.serialize());self.nb.select(self.tabs['ISO workshop'])
  def job():
   n=E.build_iso(source,out,snapshot,lambda a,b:self.q.put(('progress',a/b*100)),self.cancel.is_set);return f'Created and verified {n} modified monster records + shop/economy resources: {out}'
  self.worker(job,'Building ISO copy…')
 def worker(self,fn,msg):
  if self.busy:mb.showinfo('Job','Another job is running');return
  self.busy=True;self.cancel.clear();self.cancel_btn.configure(state='normal');self.progress['value']=0;self.status.set(msg);self.logline(msg)
  def task():
   try:self.q.put(('done',fn()))
   except Exception as e:self.q.put(('error',str(e)))
  threading.Thread(target=task,daemon=True).start()
 def poll(self):
  try:
   while True:
    kind,v=self.q.get_nowait()
    if kind=='progress':self.progress['value']=v;self.status.set(f'Copying ISO • {v:.1f}%')
    else:
     self.busy=False;self.cancel_btn.configure(state='disabled');self.status.set(v);self.logline(v);self.progress['value']=100 if kind=='done' else 0
     if kind=='error':mb.showerror('ISO job',v)
     else:mb.showinfo('ISO job',v)
  except queue.Empty:pass
  self.after(100,self.poll)
 def close(self):
  if self.busy:mb.showinfo('Job running','Cancel the job and wait for cleanup before closing.');return
  if (self.p.edits or self.p.extra) and not mb.askyesno('Close','Close studio? Save your scenario JSON first if you need to preserve changes.'):return
  self.destroy()
 def help_tab(self):
  t=self.tabs['Help'];w=self.text(t);w.pack(fill='both',expand=True);self.put(w,'''FFX INTERNATIONAL MOD STUDIO v2.1.0\nDeveloped by Mohammad Bashirinia\nCompatible: Final Fantasy X International (Japan), SLPS-25088, validated original ISO only.\n\nQUICK START\n1. Browse to your own original Japanese International ISO (SLPS-25088).\n2. Validate it or use the offline database immediately.\n3. Choose a preset, preview the rules, and stage it. Or edit monsters directly.\n4. Review the changes, save the scenario JSON, then Build ISO.\n5. Load the new ISO in PCSX2. Use a fresh game boot or memory-card save, not a save state with cached enemy data.\n\nRANDOMIZER\nUse Loot & Shops to configure independently ranked modules (Off, six fortune tiers, or Mixed). Preview against the original ISO, then stage and build. Randomizer staging replaces the previous loot configuration but coexists with stat edits. Same seed/settings in v2.1 yield same results. Use the original unmodified ISO, not a v2-built image. Global shop/economy patches preserve existing compression commands and FAT bytes. Linked stock may change together; some price/quantity edits are skipped. Expanded stock is experimental.\n\nSCENARIO COMPOSITION\nOriginal uses the original field as the base; Current stacks against staged values. Presets touch only specified fields. Use New or Reset all for a clean scenario. A field that overflows its supported binary range is clipped in bulk operations; single edits reject invalid values. HP has a minimum of 1. Numeric limits are format limits, not guaranteed game-safe limits.\n\nENCOUNTER FORGE\nGenerate a manual Cheat Engine Lua script, attach CE to PCSX2, and run it only at a known valid formation before battle initialization. Use a backup save. Address 0x212323F4 worked previously but may change; verify independently. Mixed enemy models and boss AI may not work. The restore routine is only for the same address/encounter.\n\nWHAT IS REAL VS EXPERIMENTAL\nThe ISO layout and monster HP modification were previously verified in-game (Dinonix 140 → 1400). Other parsed fields are supported but need gameplay verification. Preset balance and regional classifications are estimates. Loot & Shops patches equipment ability pools, item and steal rewards, bribes, shop inventories, item prices and customization quantities. These binary formats were checked against extracted files, not gameplay. No encounter tables, player stats, AI, CTB hooks or dynamic per-battle perks are patched. The Run & perks tab is a persistent manual tracker.\n\nSAFETY\nThe original ISO is read-only. A new copy is created and all monster records checked before publication. Use your own legally obtained ISO. The program does not include game binaries or require internet access.\n\nKEYBOARD\nCtrl+S save scenario, Ctrl+O open scenario. Multi-select with Ctrl/Shift. Click column headings to sort.\n''')
if __name__=='__main__':
 app=App()
 if '--smoke-test' in sys.argv:
  app.update();app.mt.selection_set('22');app.on_select();app.values['hp'].set('1400');app.stage();assert app.p.values(22)['hp']==1400;app.pt.selection_set('0');app.preview_preset(True);assert app.p.values(22)['hp']==420;app.bscope.set('Selected');app.rules['hp'][0].set('Multiply');app.rules['hp'][1].set('2');app.bulk_action(True);assert app.p.values(22)['hp']==840;app.set_slots([22]*4);app.gen_lua();assert '0x1016,0x1016,0x1016,0x1016' in app.lua;app.gen_deck();assert len(app.deck)==20;app.analysis_refresh();assert app.analysis_rows;app.update();app.destroy();print('UI smoke test passed')
 else:app.mainloop()
