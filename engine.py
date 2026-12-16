# FFX International Mod Studio v2.1.0
# Developed by Mohammad Bashirinia
# SPDX-License-Identifier: MIT
"""Scenario and safe ISO generation engine. No third-party dependencies."""
import csv, json, math, random, os, shutil, tempfile, hashlib
from pathlib import Path
import iso_format as fmt
import randomizer as R
FIELDS=list(fmt.FIELDS)
ROOT=Path(__file__).resolve().parent
LIMITS={k: {'I': 0x7fffffff,'H':65535,'B':255}[v[2]] for k,v in fmt.FIELDS.items()}
# Conservative hand-curated classifications; story mechanics and tutorial variants excluded by default.
REGULAR=set(range(1,99))-{41,42,43,44,58,68,69,70,71,72,73,74,75,76,92,93}
REGULAR.update([181,182,184,185,186,187,188,189,190,191,192,193,194,195,196,197,198,199,200,207,208,209,210,214,215,216,217,218,219,220,221,223,224,239,240,241,242,243,244,245,246,247])
BOSSES={99,100,101,102,104,109,110,111,113,114,117,119,120,121,122,124,125,126,128,129,130,131,132,134,135,138,140,142,153,158,159,176,212,229,254,259,265,284,285,286,287,288,289,290,291}
ARENA={105,276,277,279,280,281,282,283,*range(292,319)}
DARK=set(range(334,345))
REGIONS={
 'Besaid (core)':[9,16,28], 'Kilika (core)':[22,29,31,39,153],
 'Miihen / Mushroom Rock (sample)':[1,10,23,32,35,55,59,193,104],
 'Djose / Moonflow (sample)':[11,24,33,36,60,185,87],
 'Thunder Plains (sample)':[7,17,37,77,181,207,209],
 'Macalania (sample)':[12,18,26,34,78,214,215,212],
 'Bikanel (sample)':[13,45,46,79,80,208,218,238],
 'Calm Lands (sample)':[48,57,64,66,88,89,186,229,244],
 'Cavern (sample)':[50,51,82,86,215,223,240,241,242],
 'Gagazet / Zanarkand (sample)':[15,19,21,38,49,85,90,128,129,130],
 'Omega Ruins (sample)':[47,49,65,86,95,99,100,187,188,220,224],
 'Monster Arena':sorted(ARENA),'Dark Aeons / Penance':sorted(DARK)}
def category(i):
 return 'Regular' if i in REGULAR else 'Story boss' if i in BOSSES else 'Arena' if i in ARENA else 'Dark / Penance' if i in DARK else 'Special / unclassified'
def load_csv(path=ROOT/'monsters.csv'):
 with open(path,encoding='utf-8-sig',newline='') as f:
  rows={int(r['monster_id']):{'name':r['name'],**{k:int(r[k]) for k in FIELDS}} for r in csv.DictReader(f)}
 if set(rows)!=set(range(361)): raise ValueError('Expected 361 monster records')
 return rows

def bound(k,v):
 if not math.isfinite(v): raise ValueError('Non-finite value')
 return min(LIMITS[k],max(1 if k=='hp' else 0,round(v)))
def validate(k,v):
 if k not in LIMITS or type(v) is not int or v< (1 if k=='hp' else 0) or v>LIMITS[k]: raise ValueError(f'Invalid {k}: {v}')
 return v
class Project:
 def __init__(self,base=None):
  self.base=base or load_csv();self.edits={};self.extra={};self.undo=[];self.redo=[];self.name='Untitled';self.notes=''
 def values(self,i): return {**self.base[i],**self.edits.get(i,{})}
 def commit(self,changes):
  proposed={i:d.copy() for i,d in self.edits.items()}
  for i,updates in changes.items():
   if i not in self.base: raise ValueError('Unknown ID')
   for k,v in updates.items():
    validate(k,v)
    if v==self.base[i][k]: proposed.get(i,{}).pop(k,None)
    else: proposed.setdefault(i,{})[k]=v
   if not proposed.get(i): proposed.pop(i,None)
  if proposed==self.edits:return 0
  self.undo.append((self.edits,self.extra));self.undo=self.undo[-50:];self.redo.clear();self.edits=proposed;return len(changes)
 def back(self):
  if self.undo:self.redo.append((self.edits,self.extra));self.edits,self.extra=self.undo.pop()
 def forward(self):
  if self.redo:self.undo.append((self.edits,self.extra));self.edits,self.extra=self.redo.pop()
 def set_extra(self,config):
  config=R.validate_config(config)
  config=json.loads(json.dumps(config))
  if config!=self.extra:
   self.undo.append((self.edits,self.extra));self.undo=self.undo[-50:];self.redo.clear();self.extra=config
 def reset(self,ids=None):
  if ids is None:
   if self.edits or self.extra:
    self.undo.append((self.edits,self.extra));self.undo=self.undo[-50:];self.redo.clear();self.edits={};self.extra={}
  else:self.commit({i:{k:self.base[i][k] for k in self.edits[i]} for i in list(self.edits) if i in ids})
 def scope(self,s,selected=()):
  if s=='Selected':return sorted(set(selected))
  if s=='All (including special)':return list(self.base)
  if s=='All classified':return sorted(REGULAR|BOSSES|ARENA|DARK)
  if s in REGIONS:return sorted(REGIONS[s])
  return [i for i in self.base if category(i)==s]
 def rule(self,ids,rules,seed=42,source='current',preview=False):
  rng=random.Random(seed); out={}; clipped=0
  for i in sorted(set(ids)):
   row=self.base[i] if source=='original' else self.values(i);updates={}
   for k,(op,a,b) in rules.items():
    v=row[k]
    if op=='Multiply': n=v*a
    elif op=='Add': n=v+a
    elif op=='Set': n=a
    elif op=='Random multiplier':n=v*rng.uniform(a,b)
    elif op=='Random value':n=rng.uniform(a,b)
    elif op=='Clamp':n=max(a,min(b,v))
    else: raise ValueError('Unknown operation')
    new=bound(k,n);clipped+=new!=round(n);updates[k]=new
   out[i]=updates
  if not preview:self.commit(out)
  return out,clipped
 def serialize(self):
  return {'format':'ffx-international-studio/1','table_sha':fmt.TABLE_SHA,'name':self.name,'notes':self.notes,'extended_randomizer':self.extra,'edits':{str(i):{k:{'old':self.base[i][k],'new':v} for k,v in d.items()} for i,d in self.edits.items()}}
 def restore(self,obj):
  if obj.get('format')!='ffx-international-studio/1' or obj.get('table_sha')!=fmt.TABLE_SHA:raise ValueError('Wrong scenario format or disc profile')
  extra=R.validate_config(obj.get('extended_randomizer',{}));changes={}
  for key,d in obj['edits'].items():
   i=int(key)
   if i not in self.base:raise ValueError('Unknown monster')
   changes[i]={}
   for k,p in d.items():
    if k not in LIMITS or p['old']!=self.base[i][k]:raise ValueError(f'Baseline mismatch: {i}/{k}')
    changes[i][k]=validate(k,p['new'])
  self.commit({i:{**{k:self.base[i][k] for k in self.edits.get(i,{})},**changes.get(i,{})} for i in set(self.edits)|set(changes)})
  self.set_extra(extra);self.name=str(obj.get('name','Untitled'));self.notes=str(obj.get('notes',''))
 def export_csv(self,path):
  with open(path,'w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=['monster_id','battle_id','category','name',*FIELDS]);w.writeheader()
   for i in self.base:w.writerow({'monster_id':i,'battle_id':f'0x{4096+i:04X}','category':category(i),**self.values(i)})

def inspect_iso(path,base):
 with open(path,'rb') as f:
  table=fmt.read_table(f); mismatches=[]
  for i,entry in table.items():
   _,name,stats=fmt.parse(fmt.load(f,entry),i)
   if name!=base[i]['name'] or any(stats[k]!=base[i][k] for k in FIELDS):mismatches.append(i)
  return mismatches

def build_iso(source,dest,project,progress=lambda a,b:None,cancel=lambda:False):
 source=Path(source).resolve();dest=Path(dest).resolve()
 if source==dest or dest.exists():raise ValueError('Choose a new output file, never the source or an existing file')
 if not project.edits and not project.extra:raise ValueError('No changes staged')
 if shutil.disk_usage(dest.parent).free<fmt.DISC_SIZE+1024*1024:raise ValueError('Not enough free space for ISO')
 temp=None
 try:
  with source.open('rb') as f:
   table=fmt.read_table(f); patches={};raws={};extra_patches=[];resource_fat=None
   for i,entry in table.items():
    raw=fmt.load(f,entry);_,name,stats=fmt.parse(raw,i)
    if name!=project.base[i]['name'] or any(stats[k]!=project.base[i][k] for k in FIELDS):raise ValueError(f'Source differs from original at m{i:03}: {name}. Use original ISO.')
    if project.extra:raws[i]=raw
    if i in project.edits:patches[i]=fmt.changed(raw,i,project.edits[i])[0]
   if project.extra:
    fat_off=fmt.TABLE+4*min(R.FILES)
    fat_size=4*(max(R.FILES)-min(R.FILES)+2)
    f.seek(fat_off);resource_fat=f.read(fat_size)
    if len(resource_fat)!=fat_size:raise IOError('Short resource allocation table')
    loot,extra_patches,_=R.prepare(f,raws,project.extra)
    for i,raw in loot.items():patches[i]=fmt.changed(raw,i,project.edits.get(i,{}))[0]
   with tempfile.NamedTemporaryFile(prefix=dest.name+'.',suffix='.partial',dir=dest.parent,delete=False) as g:
    temp=Path(g.name);f.seek(0);count=0
    while True:
     if cancel():raise InterruptedError('Cancelled')
     block=f.read(8*1024*1024)
     if not block:break
     g.write(block);count+=len(block);progress(count,fmt.DISC_SIZE)
    if count!=fmt.DISC_SIZE:raise IOError('Incomplete ISO copy')
    for i,raw in patches.items():
     if cancel():raise InterruptedError('Cancelled')
     g.seek(table[i][0]);g.write(raw)
    for offset,data in extra_patches:
     if cancel():raise InterruptedError("Cancelled")
     g.seek(offset);g.write(data)
    g.flush();os.fsync(g.fileno())
  with temp.open('rb') as g:
   if fmt.read_table(g)!=table:raise IOError('Output table differs')
   if resource_fat is not None:
    g.seek(fat_off)
    if g.read(fat_size)!=resource_fat:raise IOError('Resource allocation table differs; refusing output')
   for i,entry in table.items():
    raw=fmt.load(g,entry);_,name,stats=fmt.parse(raw,i)
    if name!=project.base[i]['name'] or any(stats[k]!=project.values(i)[k] for k in FIELDS):raise IOError(f'Output verification failed: {i}')
    if i in patches and raw!=patches[i]:raise IOError('Patched bytes mismatch')
   for offset,data in extra_patches:
    g.seek(offset)
    if g.read(len(data))!=data:raise IOError('Extended patch verification failed')
  if cancel():raise InterruptedError('Cancelled')
  # Windows rename never overwrites; on POSIX link ensures exclusive destination.
  if os.name=='nt':os.rename(temp,dest)
  else:os.link(temp,dest);temp.unlink()
  temp=None
 finally:
  if temp is not None:temp.unlink(missing_ok=True)
 return len(patches)+len(extra_patches)

def formation_lua(ids,address=0x212323F4,expected=None):
 if not 1<=len(ids)<=4 or any(type(i)!=int or not 0<=i<=360 for i in ids):raise ValueError('Use 1–4 valid monster IDs')
 if not 0<=address<=0xffffffff:raise ValueError('Address out of range')
 vals=[4096+i for i in ids]+[65535]*(8-len(ids))
 if expected is not None and (len(expected)!=8 or any(not 0<=x<=65535 for x in expected)):raise ValueError('Expected 8 words')
 exp='nil' if expected is None else '{'+','.join(f'0x{x:04X}' for x in expected)+'}'
 return f'''-- FFX International / PCSX2 1.6.0. Confirm address and encounter timing.\n-- Save state first. Run before enemy initialization. No automatic writes.\nlocal addr = 0x{address:08X}\nlocal target = {{{','.join(f'0x{x:04X}' for x in vals)}}}\nlocal expected = {exp}\nlocal old = {{}}\nfor i=1,8 do\n  old[i]=readSmallInteger(addr+(i-1)*2)\n  if old[i]==nil then error("Unreadable address") end\n  old[i]=old[i]%65536\n  if old[i]~=0xFFFF and (old[i]<0x1000 or old[i]>0x1168) then error("Unexpected formation word") end\n  if expected and old[i]~=expected[i] then error("Expected formation mismatch") end\nend\nif old[1]==0xFFFF then error("Empty formation") end\nif not expected then\n  local words={{}}; for i=1,8 do words[i]=string.format("%04X",old[i]) end\n  if messageDialog("Replace formation at "..string.format("%08X",addr).."?\\n"..table.concat(words," "),mtConfirmation,mbYes,mbNo)~=mrYes then return end\nend\nfunction ffxRestoreFormation()\n  for i=1,8 do writeSmallInteger(addr+(i-1)*2,old[i]) end\nend\nfor i=1,8 do\n  if not writeSmallInteger(addr+(i-1)*2,target[i]) then ffxRestoreFormation(); error("Write failed") end\nend\nprint("Formation patched. ffxRestoreFormation() restores saved words ONLY at the same encounter/address.")\n'''

EVENTS=[('Normal battle','No extra rules.'),('No items','Win without items.'),('Overdrive festival','Use at least one Overdrive.'),('Aeon trial','Win using an aeon if available.'),('Duel','Only one character deals damage.'),('Treasure hunt','Steal before defeating enemies.'),('Last stand','No healing during the battle.'),('Jackpot','Award 3 manual run tokens on a win.'),('Iron wall','Use defensive actions before attacking.'),('Speed trial','Aim to win within 10 party turns.'),('Magic only','Only spells deal damage.'),('Physical only','Only physical attacks deal damage.')]
def gauntlet(project,ids,seed=42,rounds=20,slots=3,start_hp=500,end_hp=100000,boss_every=5,quality=R.PRESET_MODES[0]):
 """Generate a reproducible manual deck; HP is a target, not a hard limit."""
 if not ids or not 1<=rounds<=200 or not 1<=slots<=4 or not 1<=start_hp<=end_hp<=10**12 or not 0<=boss_every<=200:raise ValueError('Invalid gauntlet settings')
 rng=random.Random(seed);deck=[];boss=sorted(BOSSES|ARENA|DARK)
 for idx in range(rounds):
  target=round(start_hp*((end_hp/start_hp)**(idx/max(1,rounds-1))));is_boss=boss_every>0 and (idx+1)%boss_every==0
  if quality!=R.PRESET_MODES[0]:
   tier=R.rank(quality,R.rng_for(seed,'gauntlet',idx));target=max(1,round(target*R.COMBAT[tier]))
  pool=boss if is_boss else sorted(ids);n=1 if is_boss else slots
  # Pick from the nearest 8 candidates to the per-slot target on log scale.
  near=sorted(pool,key=lambda i:abs(math.log(max(1,project.values(i)['hp'])/(target/n))))[:8]
  chosen=rng.choices(near,k=n);event,rule=rng.choice(EVENTS)
  deck.append({'round':idx+1,'type':'Boss' if is_boss else 'Regular','target_hp':target,'actual_hp':sum(project.values(i)['hp'] for i in chosen),'ids':chosen,'names':[project.base[i]['name'] for i in chosen],'ap':sum(project.values(i)['ap'] for i in chosen),'event':event,'rule':rule})
 return deck

def analytics(project,ids):
 result=[]
 for scope in ['All selected','Regular','Story boss','Arena','Dark / Penance','Special / unclassified']:
  pool=[i for i in ids if scope=='All selected' or category(i)==scope]
  if not pool:continue
  for k in FIELDS:
   old=[project.base[i][k] for i in pool];new=[project.values(i)[k] for i in pool];o=sum(old);n=sum(new)
   result.append((scope,k,len(pool),round(o/len(pool),2),round(n/len(pool),2),round(n/o,3) if o else '—',min(new),max(new),sum(a!=b for a,b in zip(old,new))))
 return result


def preview_extended(path,project,config):
 with open(path,'rb') as f:
  table=fmt.read_table(f);raws={}
  for i,entry in table.items():
   raw=fmt.load(f,entry);_,name,stats=fmt.parse(raw,i)
   if name!=project.base[i]['name'] or any(stats[k]!=project.base[i][k] for k in FIELDS):raise ValueError(f'Source differs from original at m{i:03}')
   raws[i]=raw
  monsters,patches,report=R.prepare(f,raws,config)
 return len(monsters),len(patches),report
