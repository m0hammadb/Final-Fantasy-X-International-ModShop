# FFX International Mod Studio v2.1.0
# Developed by Mohammad Bashirinia
# SPDX-License-Identifier: MIT
"""FFX International quality randomization and validated extended resource edits.

Original disc resources are read locally. Global resource edits change only
existing compressed payload bytes; command stream, size and FAT are untouched. No original game binaries are bundled.
"""
import random, struct, hashlib, collections, itertools
import iso_format as F
QUALITIES=('Very Poor','Poor','Average','Good','Excellent','Very Excellent')
MODES=('Mixed • all tiers',*QUALITIES)
PRESET_MODES=('Recipe (unchanged)',*MODES)
# Player-facing fortune: combat multiplier, payout multiplier, item amount multiplier.
COMBAT=(1.65,1.3,1,.85,.65,.45)
PAYOUT=(.15,.45,1,2.5,5,12)
AMOUNT=(.25,.5,1,2,4,8)
CHANCE=(.15,.4,1,2,4,10)
MODULES={
 'gear':'Equipment drops — ability pools, drop rate, slot-roll parameter',
 'items':'Battle item drops — common, rare, overkill, quantities and chance',
 'steal':'Steal — common / rare items, quantities and success chance',
 'bribe':'Bribe — item and amount',
 'shops':'Item shops — stock (protect first existing basic stock entries)',
 'gearshops':'Equipment shops — stock, same owner and type',
 'prices':'Item prices — expensive to bargain',
 'customize':'Customization — item requirements / quantities (cost only)',
}
# Actual SHA256 of compressed files from the user's extracted Japanese International ISO.
FILES={
7935:('Ability values',133,4,'861b3718d0ecda2674bb6bc4b73507d6a216f95c3ba0851d67f44199a1095dc5'),
7936:('Item prices',252,4,'15611bfb07c16e004a92f72f0c2340dad484c3048b8766bcb7612093efa7f271'),
7937:('Equipment shop lists',46,34,'908dacba3e01942dc98cf1dbde24840d44d1423f229501fa971cc638c1026f09'),
7938:('Item shop lists',46,34,'35bc9d7f5e0a9e5344ef2faf6d983773650b0e549116639923562121e10e174b'),
7939:('Shop equipment catalog',427,22,'13dbdbd695adf992ede882a1afaf3c3861bf5db6cf3843baf8c7b2539ed91331'),
7940:('Customization costs',124,8,'f442a48194137a5f921d3bedecad6a18b90574e85213f1bd03243bf220f26068'),
}
def rng_for(seed,*parts):
 return random.Random(int.from_bytes(hashlib.sha256(('|'.join(map(str,(seed,*parts)))).encode()).digest()[:8],'little'))
def rank(mode,rng):
 return rng.randrange(6) if mode==MODES[0] else QUALITIES.index(mode)
def quality_adjust(field,value,tier):
 if tier is None:return value
 return value*(PAYOUT[tier] if field in ('gil','ap','overkill_ap') else COMBAT[tier])
def apply_quality(changes,mode,seed,limit):
 if mode==PRESET_MODES[0]:return changes
 return {i:{k:limit(k,quality_adjust(k,v,rank(mode,rng_for(seed,'preset',i)))) for k,v in d.items()} for i,d in changes.items()}

def config(seed,ids,modules,expanded=False):
 result={'version':1,'seed':int(seed),'ids':sorted(set(ids)),'modules':dict(modules),'expanded':bool(expanded)}
 validate_config(result);return result
def validate_config(c):
 if not c:return {}
 if not isinstance(c,dict) or set(c)!={'version','seed','ids','modules','expanded'} or c['version']!=1 or type(c['seed']) is not int or type(c['expanded']) is not bool:raise ValueError('Invalid extended randomizer configuration')
 if not isinstance(c['ids'],list) or any(type(i) is not int or not 0<=i<=360 for i in c['ids']) or len(set(c['ids']))!=len(c['ids']):raise ValueError('Invalid monster scope')
 if not isinstance(c['modules'],dict) or any(k not in MODULES or v not in MODES for k,v in c['modules'].items()):raise ValueError('Invalid randomizer module or quality mode')
 if not c['modules']:return {}
 if set(c['modules']) & {'gear','items','steal','bribe'} and not c['ids']:raise ValueError('Select monsters for loot changes')
 return c

def decode(blob):
 if len(blob)<5 or blob[0]!=1:raise ValueError('Unexpected compressed resource header')
 size=int.from_bytes(blob[1:5],'little')
 if not 0<size<=2_000_000:raise ValueError('Unsupported unpacked length')
 out=bytearray(2048);p=5
 while len(out)<size+2048:
  if p>=len(blob):raise ValueError('Truncated compressed block')
  t=blob[p];p+=1
  if 0<t<126:
   if p+t>len(blob):raise ValueError('Truncated literal')
   out.extend(blob[p:p+t]);p+=t
  elif t in (126,127):
   n=1+(t&1)
   if p+n>=len(blob):raise ValueError('Truncated RLE')
   length=int.from_bytes(blob[p:p+n],'little')+4;p+=n;out.extend(bytes([blob[p]])*length);p+=1
  elif t>=128:
   if p>=len(blob):raise ValueError('Truncated reference')
   n=((t>>3)&15)+3;d=((t&7)<<8)+blob[p]+1;p+=1
   for _ in range(n):out.append(out[-d])
  else:raise ValueError('Unexpected end token')
 return bytes(out[2048:2048+size])
def encode_literal(data):
 # 1..125 are literal run lengths. Sector allocation is verified before writes.
 out=bytearray(b'\x01'+struct.pack('<I',len(data)))
 for p in range(0,len(data),125):
  chunk=data[p:p+125];out.append(len(chunk));out.extend(chunk)
 out.extend(b'\x00'*(-len(out)%8))
 if decode(out)!=data:raise ValueError('Compression roundtrip failed')
 return bytes(out)

def u16(b,p):return struct.unpack_from('<H',b,p)[0]
def w16(b,p,v):struct.pack_into('<H',b,p,v)
def u32(b,p):return struct.unpack_from('<I',b,p)[0]
def w32(b,p,v):struct.pack_into('<I',b,p,v)
def verify_resource(index,blob):
 name,count,stride,digest=FILES[index]
 if hashlib.sha256(blob).hexdigest()!=digest:raise ValueError(f'{name} does not match your original extracted ISO')
 raw=decode(blob)
 if raw[:10]!=b'\x01'+b'\x00'*9 or struct.unpack_from('<HHHI',raw,10)!=(count,stride,(count+1)*stride,20) or len(raw)<20+(count+1)*stride:raise ValueError(f'Unexpected resource header: {name}')
 return raw
def load_resources(f):
 out={};locations={}
 for idx in FILES:
  f.seek(F.TABLE+idx*4);a,n=struct.unpack('<II',f.read(8))
  off=(a&0xfffff)*2048;cap=((n&0xfffff)-(a&0xfffff))*2048;size=cap-(a>>24)*8
  if (a>>20)&15!=4 or not 0<size<=cap or off+cap>F.DISC_SIZE:raise ValueError(f'Invalid resource allocation {idx}')
  f.seek(off);blob=f.read(size);out[idx]=verify_resource(idx,blob);locations[idx]=(off,blob)
 return out,locations
def loot_offset(raw,mid):
 h,_,_=F.parse(raw,mid);p=h[5]
 if h[6]-p<276:raise ValueError(f'Short reward block {mid}')
 return p
DROP_GROUPS=((0x0c,0x14,0x18,0x20,0x08),(0x10,0x16,0x1c,0x22,0x09))
def loot_catalog(raws):
 items=set();pools=[set(),set()]
 for mid,b in raws.items():
  p=loot_offset(b,mid)
  for off in (0x0c,0x0e,0x10,0x12,0x18,0x1a,0x1c,0x1e,0x24,0x26,0x2a):
   v=u16(b,p+off)
   if 0x2000<=v<=0x20ff:items.add(v)
  if b[p+0x0b]:
   for group in range(14):
    for j in range(7):
     v=u16(b,p+52+16*group+2*j)
     if 0x8000<=v<=0x8084:pools[group%2].add(v)
 return items,pools
def pick(pool,tier,rng,score):
 # Choose within a quality band of the valid IDs; tie-break by numeric ID.
 ordered=sorted(set(pool),key=lambda v:(score(v),v))
 if not ordered:raise ValueError('Empty item pool')
 n=len(ordered);lo=min(n-1,tier*n//6);hi=max(lo+1,(tier+1)*n//6)
 return rng.choice(ordered[lo:hi])
def scale(v,f,limit=255):
 return max(1,min(limit,round(v*f))) if v else 0
def randomize_monsters(raws,resources,c):
 c=validate_config(c)
 if not c:return {},[]
 items,pools=loot_catalog(raws);pr=resources[7936];ar=resources[7935]
 # Only observed item IDs with a corresponding price record, no key-item IDs.
 items={v for v in items if 0<=v-0x2000<=252}
 def ip(v):return u32(pr,20+(v-0x2000)*4)
 def ap(v):return u32(ar,20+(v-0x8000)*4)
 # Preserve empty entries, event flags, guaranteed character abilities and special encodings.
 results={};report=[]
 for mid in c['ids']:
  if mid not in raws:continue
  old=raws[mid];p=loot_offset(old,mid);b=bytearray(old);notes=[]
  for key,mode in c['modules'].items():
   if key not in ('gear','items','steal','bribe'):continue
   rng=rng_for(c['seed'],key,mid);t=rank(mode,rng);notes.append(key+': '+QUALITIES[t])
   if key=='gear' and old[p+11]:
    b[p+11]=scale(old[p+11],CHANCE[t])
    # Original observed slot-roll parameter range 3..18. Keep the ability-roll parameters untouched.
    if 3<=old[p+45]<=18:b[p+45]=rng.randint(*[(3,6),(5,8),(8,11),(10,13),(13,15),(15,18)][t])
    for g in range(14):
     for j in range(7):
      loc=p+52+16*g+2*j;v=u16(old,loc)
      if v in pools[g%2]:w16(b,loc,pick(pools[g%2],t,rng,ap))
   if key=='items':
    for normal,qty,over,oq,chance in DROP_GROUPS:
     if not old[p+chance]:continue
     for j in range(2):
      a=p+normal+j*2;o=p+over+j*2;v=u16(old,a);ov=u16(old,o)
      if v not in items:continue
      new=pick(items,t,rng,ip);w16(b,a,new)
      # Only update the matching overkill item; preserve distinct scripted rewards.
      if ov==v:w16(b,o,new)
      b[p+qty+j]=scale(old[p+qty+j],AMOUNT[t],99)
      if ov==v:b[p+oq+j]=scale(old[p+oq+j],AMOUNT[t],99)
     b[p+chance]=scale(old[p+chance],CHANCE[t])
   if key=='steal' and old[p+10]:
    for j in range(2):
     x=p+36+j*2;v=u16(old,x)
     if v in items:w16(b,x,pick(items,t,rng,ip));b[p+40+j]=scale(old[p+40+j],AMOUNT[t],99)
    b[p+10]=scale(old[p+10],CHANCE[t])
   if key=='bribe':
    v=u16(old,p+42)
    if v in items and old[p+44]:w16(b,p+42,pick(items,t,rng,ip));b[p+44]=scale(old[p+44],AMOUNT[t],99)
  if b!=old:
   F.parse(b,mid);results[mid]=bytes(b)
   name=F.parse(old,mid)[1];details=[]
   for label,offset,qty in [('Drop A common',12,20),('Drop A rare',14,21),('Drop B common',16,22),('Drop B rare',18,23),('Overkill A common',24,32),('Overkill A rare',26,33),('Overkill B common',28,34),('Overkill B rare',30,35),('Steal common',36,40),('Steal rare',38,41),('Bribe',42,44)]:
    a,v=u16(old,p+offset),u16(b,p+offset);x,y=old[p+qty],b[p+qty]
    if (a,x)!=(v,y):details.append(f'{label} {a:04X} x{x}→{v:04X} x{y}')
   for label,offset in [('Drop A chance',8),('Drop B chance',9),('Steal chance',10),('Gear chance',11),('Gear slot-roll',45)]:
    if old[p+offset]!=b[p+offset]:details.append(f'{label} {old[p+offset]}→{b[p+offset]}')
   changed_abilities=[(u16(old,p+52+16*g+2*j),u16(b,p+52+16*g+2*j)) for g in range(14) for j in range(7) if u16(old,p+52+16*g+2*j)!=u16(b,p+52+16*g+2*j)]
   if changed_abilities:details.append(f'{len(changed_abilities)} gear ability rolls changed (examples: '+', '.join(f'{a:04X}→{v:04X}' for a,v in changed_abilities[:5])+')')
   report.append(f'{name} [m{mid:03}] | {", ".join(notes)} | {sum(a!=v for a,v in zip(old,b))} reward bytes changed\n  ' + '; '.join(details))
 return results,report

def trace_origins(blob):
 """Trace every decompressed byte to its original literal/RLE value byte.

 LZ copies are resolved transitively. Initial dictionary zeroes are immutable.
 The original stream, including its terminator and padding, must be valid.
 """
 raw=decode(blob);p=5;origins=[-1]*2048;end=len(raw)+2048
 while len(origins)<end:
  t=blob[p];p+=1
  if 0<t<126:
   origins.extend(range(p,p+t));p+=t
  elif t in (126,127):
   n=1+(t&1);length=int.from_bytes(blob[p:p+n],'little')+4;p+=n
   origins.extend([p]*length);p+=1
  elif t>=128:
   length=((t>>3)&15)+3;dist=((t&7)<<8)+blob[p]+1;p+=1
   for _ in range(length):origins.append(origins[-dist])
  else:raise ValueError('Early compressed end marker')
 if len(origins)!=end or not blob[p:] or any(blob[p:]):raise ValueError('Unexpected compressed stream ending')
 origins=tuple(origins[2048:])
 if bytes(blob[i] if i>=0 else 0 for i in origins)!=raw:raise ValueError('Compressed payload trace mismatch')
 return origins

class FixedStream:
 """Safe edits restricted to existing literal/RLE payload bytes only."""
 def __init__(self,blob):
  self.original=blob;self.encoded=bytearray(blob);self.original_raw=decode(blob);self.raw=bytearray(self.original_raw)
  self.origins=trace_origins(blob);self.groups=collections.defaultdict(list)
  for pos,source in enumerate(self.origins):self.groups[source].append(pos)
 def change(self,source,value):
  if source<0 or source not in self.groups or not 0<=value<=255:raise ValueError('Invalid compressed data byte')
  self.encoded[source]=value
  for pos in self.groups[source]:self.raw[pos]=value
 def finish(self):
  encoded=bytes(self.encoded)
  if len(encoded)!=len(self.original) or trace_origins(encoded)!=self.origins or decode(encoded)!=self.raw:
   raise ValueError('Fixed-stream verification failed')
  if any(a!=b and (i not in self.groups or i<0) for i,(a,b) in enumerate(zip(self.original,encoded))):
   raise ValueError('Compression command modified')
  return encoded

def stock_cells(raw):
 return [(r,j,22+34*r+2*j,u16(raw,22+34*r+2*j)) for r in range(47) for j in range(16)]

def randomize_stock(stream,c,module,pool,score,compatible):
 """Change low bytes of valid stock IDs without altering the source token stream.

 An LZ-linked group can contain stock from multiple shops. All cells in the
 group must accept the same new low byte, or the group remains unchanged.
 """
 seed=c['seed'];mode=c['modules'][module];raw=stream.original_raw
 eligible={};rows={r:[u16(raw,22+r*34+2*j) for j in range(16)] for r in range(47)}
 for r,j,p,v in stock_cells(raw):
  if not v:continue
  if module=='shops':
   first_two={a for a,x in enumerate(rows[r]) if x}
   first_two=set(sorted(first_two)[:2])
   if j in first_two or v in (0x2000,0x2006):continue
  eligible[p]=(r,j,v)
 sources=[src for src,ps in stream.groups.items() if src>=0 and all(p in eligible for p in ps)]
 rng_for(seed,module,'order').shuffle(sources)
 changed_groups=0
 for src in sources:
  ps=stream.groups[src];entries=[eligible[p] for p in ps];rng=rng_for(seed,module,src);tier=rank(mode,rng)
  available=set(range(256))
  for r,j,v in entries:
   available&={x&255 for x in pool if x>>8==v>>8 and compatible(v,x)}
  options=[]
  for low in available:
   if low==stream.encoded[src]:continue
   proposed={}
   for r,j,v in entries:
    proposed.setdefault(r,rows[r].copy())[j]=(v&0xff00)|low
   if any(len([v for v in values if v])!=len(set(v for v in values if v)) for values in proposed.values()):continue
   options.append(low)
  if not options:continue
  def quality(low):
   return sum(score((v&0xff00)|low) for _,_,v in entries)/len(entries)
  # Rank against valid compatible alternatives; keep the most appropriate tier.
  low=pick(options,tier,rng,quality);stream.change(src,low);changed_groups+=1
  for r,j,v in entries:rows[r][j]=(v&0xff00)|low
 new=stream.raw;log=[];changed=0
 for r in range(47):
  before=list(struct.unpack_from('<16H',raw,22+34*r));after=list(struct.unpack_from('<16H',new,22+34*r))
  if before!=after:
   changed+=sum(a!=b for a,b in zip(before,after))
   log.append(f'{module} #{r:02}: '+', '.join(f'{a:04X}→{b:04X}' for a,b in zip(before,after) if a!=b))
 # Independently validate the edited table and all protected locations.
 changed_pos={i for i,(a,b) in enumerate(zip(raw,new)) if a!=b}
 if not changed_pos<=set(eligible):raise ValueError('A protected shop byte changed')
 for r,j,p,old in stock_cells(raw):
  val=u16(new,p)
  if bool(old)!=bool(val) or (val and (val not in pool or not compatible(old,val))):raise ValueError('Invalid randomized stock entry')
 log.insert(0,f'{module}: {changed} stock slots changed ({changed_groups}/{len(sources)} modifiable compressed groups). Linked stock may change together.')
 return log

def constrained_number(stream,pos,width,target,minimum,maximum):
 """Approximate a requested numeric edit using ONLY origins local to the field."""
 positions=set(range(pos,pos+width));old=int.from_bytes(stream.raw[pos:pos+width],'little')
 if target==old:return False
 groups={source for source in stream.origins[pos:pos+width] if source>=0 and set(stream.groups[source])<=positions}
 if not groups:return False
 # Keep immutable bytes unchanged. Find a close valid number in the requested direction.
 target_bytes=target.to_bytes(width,'little');group_list=sorted(groups);choices=[]
 for source in group_list:
  offsets=[p-pos for p in stream.groups[source]];want=target_bytes[max(offsets)];orig=stream.encoded[source]
  choices.append(sorted({0,1,255,orig,want,max(0,want-1),min(255,want+1)}))
 best=old;best_delta=abs(target-old);best_assign=None
 for combo in itertools.product(*choices):
  b=bytearray(stream.raw[pos:pos+width]);assignment=dict(zip(group_list,combo))
  for j,source in enumerate(stream.origins[pos:pos+width]):
   if source in assignment:b[j]=assignment[source]
  val=int.from_bytes(b,'little')
  if not minimum<=val<=maximum or (target>old and val<=old) or (target<old and val>=old):continue
  if abs(target-val)<best_delta:best=val;best_delta=abs(target-val);best_assign=assignment
 if best_assign is None:return False
 for source,value in best_assign.items():stream.change(source,value)
 if int.from_bytes(stream.raw[pos:pos+width],'little')!=best:raise ValueError('Numeric patch verification failed')
 return True

def randomize_tables(resources,locations,c,observed_items):
 mods=c.get('modules',{});seed=c['seed'];out={};log=[]
 price=resources[7936];av=resources[7935];catalog=resources[7939];item_shop=resources[7938];gear_shop=resources[7937]
 def itemval(v):return u32(price,20+(v-0x2000)*4)
 def item_ok(v):return 0x2000<=v<=0x2000+252
 def stock(raw):return {v for _,_,_,v in stock_cells(raw) if v}
 def edit_table(index):return FixedStream(locations[index][1])
 def record(index,b):
  encoded=b.finish()
  if encoded!=b.original:out[index]=encoded
 if 'shops' in mods:
  b=edit_table(7938);pool=stock(item_shop)
  if not all(item_ok(x) for x in pool):raise ValueError('Unexpected shop item ID')
  if c['expanded']:pool|={v for v in observed_items if item_ok(v) and itemval(v)>0}
  log.extend(randomize_stock(b,c,'shops',pool,itemval,lambda a,v:item_ok(v)));record(7938,b)
 if 'gearshops' in mods:
  b=edit_table(7937);pool=stock(gear_shop)
  def gear_info(v):
   o=20+22*v
   if not 1<=v<=427 or o+22>len(catalog):raise ValueError('Unknown gear catalog index')
   return catalog[o+4],catalog[o+5],catalog[o+11],struct.unpack_from('<4H',catalog,o+14)
  def gearval(v):
   _,_,slots,abilities=gear_info(v)
   return slots*1000+sum(u32(av,20+4*(a-0x8000)) for a in abilities if 0x8000<=a<0x8000+133)
  log.extend(randomize_stock(b,c,'gearshops',pool,gearval,lambda a,v:gear_info(a)[:2]==gear_info(v)[:2]));record(7937,b)
 if 'prices' in mods:
  b=edit_table(7936);mode=mods['prices'];pool=stock(item_shop)|{v for v in observed_items if item_ok(v)};count=0;requested=0
  for v in sorted(pool):
   off=20+4*(v-0x2000);old=u32(b.raw,off)
   if not old:continue
   rng=rng_for(seed,'prices',v);t=rank(mode,rng);mult=(6,3,1.2,.75,.4,.15)[t];new=scale(old,mult*rng.uniform(.8,1.2),9999999)
   if new!=old:requested+=1;count+=constrained_number(b,off,4,new,1,9999999)
  record(7936,b);log.append(f'{count}/{requested} requested item prices changed; linked/protected bytes retained')
 if 'customize' in mods:
  b=edit_table(7940);mode=mods['customize'];count=0;requested=0
  for r in range(125):
   pos=20+8*r;typ,abi,it,qty=struct.unpack_from('<4H',b.raw,pos)
   if typ not in (1,2,3) or not item_ok(it) or not 1<=qty<=99:continue
   rng=rng_for(seed,'customize',r);t=rank(mode,rng);new=scale(qty,(5,2.5,1,.65,.35,.1)[t]*rng.uniform(.8,1.2),99)
   if new!=qty:requested+=1;count+=constrained_number(b,pos+6,2,new,1,99)
  record(7940,b);log.append(f'{count}/{requested} requested customization quantities changed; protected bytes retained')
 return out,log

def prepare(f,raws,c):
 c=validate_config(c)
 if not c:return {},[],[]
 resources,locations=load_resources(f);mon,log=randomize_monsters(raws,resources,c);items,_=loot_catalog(raws);tables,more=randomize_tables(resources,locations,c,items);patches=[]
 for i,encoded in tables.items():
  off,original=locations[i]
  if len(encoded)!=len(original):raise ValueError(f'Resource {i} length changed')
  patches.append((off,encoded))
 return mon,patches,log+more
