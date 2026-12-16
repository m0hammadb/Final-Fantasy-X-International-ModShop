# FFX International Mod Studio v2.1.0
# Developed by Mohammad Bashirinia
# SPDX-License-Identifier: MIT
"""Read-only inventory and copy-based monster editor for the supplied FFX International ISO."""
import argparse, csv, hashlib, shutil, struct, os
from pathlib import Path
DEFAULT = ''  # Select your own ISO using Browse or --iso
FIRST,LAST,TABLE,SECTOR=8760,9120,0x8c000,2048
DISC_SIZE=4527521792
TABLE_SHA='96e1e4aa504583a4bd9596a199c1f476f5e7b036cf17e3a608d61156557d31a1'
DINONIX_SHA='e680e675c76c23b099711974ca1e82ed556d41ffdc37e19dd52518a0d780cbc5'
# Offsets relative to both localized stat sections, or the shared reward section.
FIELDS={'hp':('stats',0x14,'I'),'mp':('stats',0x18,'I'),'overkill':('stats',0x1c,'I'),
        'strength':('stats',0x20,'B'),'defense':('stats',0x21,'B'),'magic':('stats',0x22,'B'),
        'magic_defense':('stats',0x23,'B'),'agility':('stats',0x24,'B'),'luck':('stats',0x25,'B'),
        'gil':('reward',0,'H'),'ap':('reward',2,'H'),'overkill_ap':('reward',4,'H')}
def decode_name(raw):
    return ''.join(chr(x-15) if 0x50<=x<=0x89 else chr(x) if 0x30<=x<=0x39 else {0x3a:' ',0x41:"'",0x47:'-',0x4f:'?'}.get(x,f'[{x:02X}]') for x in raw)
def read_table(f):
    if os.fstat(f.fileno()).st_size!=DISC_SIZE: raise ValueError('Unexpected ISO size')
    f.seek(TABLE+FIRST*4); raw=f.read((LAST-FIRST+2)*4)
    if hashlib.sha256(raw).hexdigest()!=TABLE_SHA: raise ValueError('Allocation table differs from the original supplied ISO.')
    words=struct.unpack(f'<{LAST-FIRST+2}I',raw)
    out={}
    for i,(a,n) in enumerate(zip(words,words[1:]),FIRST):
        start=(a&0xfffff)*SECTOR; size=((n&0xfffff)-(a&0xfffff))*SECTOR-(a>>24)*8
        if (a>>20)&15 or size<36 or start+size>DISC_SIZE: raise ValueError(f'Unexpected allocation {i}')
        out[i-FIRST]=(start,size)
    return out

def parse(data,mid):
    if len(data)<36: raise ValueError('Short record')
    h=struct.unpack_from('<9I',data)
    if h[0]!=8 or h[1]!=48 or h[8]>len(data) or not (48<h[2]<h[3]<h[5]<h[6]<h[7]<h[8]) or h[3]+128>h[5] or h[5]+6>h[6] or h[7]+128>=h[8]: raise ValueError(f'Unexpected monster layout m{mid:03}')
    end=data.find(b'\0',h[7]+128,h[8]);
    if end<0: raise ValueError('Missing English name terminator')
    name=decode_name(data[h[7]+128:end]); vals={}
    for field,(section,offset,fmt) in FIELDS.items():
        pos=h[3] if section=='stats' else h[5]
        v=struct.unpack_from('<'+fmt,data,pos+offset)[0]
        if section=='stats' and struct.unpack_from('<'+fmt,data,h[7]+offset)[0]!=v: raise ValueError(f'Localized {field} mismatch m{mid:03}')
        vals[field]=v
    return h,name,vals

def load(f,entry):
    f.seek(entry[0]); b=f.read(entry[1]);
    if len(b)!=entry[1]: raise IOError('Short read')
    return b

def changed(data,mid,updates):
    h,name,old=parse(data,mid); result=bytearray(data)
    for field,v in updates.items():
        section,offset,fmt=FIELDS[field]; maximum={'I':0x7fffffff,'H':65535,'B':255}[fmt]
        if not (0<=v<=maximum) or (field=='hp' and v==0): raise ValueError(f'{field} outside supported numeric range')
        for base in ([h[3],h[7]] if section=='stats' else [h[5]]): struct.pack_into('<'+fmt,result,base+offset,v)
    _,_,new=parse(result,mid)
    if any(new[k]!=v for k,v in updates.items()): raise ValueError('Verification failed')
    return bytes(result),name,old,new

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--iso',type=Path,required=True,help='Original SLPS-25088 ISO'); sub=p.add_subparsers(dest='mode',required=True)
    l=sub.add_parser('list'); l.add_argument('--csv',type=Path,default=Path('ffx_monsters.csv'))
    e=sub.add_parser('edit'); e.add_argument('--id',type=lambda x:int(x,0),required=True,help='Decimal monster ID or 0x hex index (e.g. 22 or 0x16)'); e.add_argument('--out',type=Path,help='New ISO path. If omitted, preview only.')
    for field in FIELDS: e.add_argument('--'+field.replace('_','-'),type=int)
    args=p.parse_args()
    with args.iso.open('rb') as f:
        table=read_table(f)
        if args.mode=='list':
            good=[]; skipped=[]
            for mid,entry in table.items():
                try:
                    _,name,vals=parse(load(f,entry),mid);good.append({'monster_id':mid,'battle_id':f'0x{0x1000+mid:04X}','file_index':FIRST+mid,'name':name,**vals})
                except ValueError as ex: skipped.append((mid,str(ex)))
            with args.csv.open('x',encoding='utf-8-sig',newline='') as csvf:
                w=csv.DictWriter(csvf,fieldnames=['monster_id','battle_id','file_index','name',*FIELDS]);w.writeheader();w.writerows(good)
            print(f'{len(good)} validated records; {len(skipped)} skipped. CSV: {args.csv}')
            for mid,err in skipped: print(f'Skipped {mid}: {err}')
            return
        mid=args.id
        if mid not in table: raise ValueError('Monster ID out of range; use index without 0x1000 battle prefix')
        entry=table[mid]; orig=load(f,entry)
        if mid==22 and hashlib.sha256(orig).hexdigest()!=DINONIX_SHA: raise ValueError('Dinonix record does not match the supplied original.')
        updates={k:getattr(args,k) for k in FIELDS if getattr(args,k) is not None}
        if not updates: raise ValueError('Provide at least one field to edit')
        new_data,name,old,new=changed(orig,mid,updates)
        print(f'{name} (m{mid:03}, FILE{FIRST+mid:05}, disc offset 0x{entry[0]:X})')
        for k in updates: print(f'  {k}: {old[k]} -> {new[k]}')
        if args.out is None: print('Preview only: nothing written. Add --out to create a new ISO.');return
        if args.out.resolve()==args.iso.resolve(): raise ValueError('Output must differ from source')
        if args.out.exists(): raise FileExistsError(args.out)
        if shutil.disk_usage(args.out.resolve().parent).free<DISC_SIZE: raise ValueError('Not enough disk space for the ISO copy')
        tmp=args.out.with_name(args.out.name+'.partial')
        # Exclusive creation; only our new output is ever opened writable.
        with tmp.open('xb') as dest:
            try:
                f.seek(0);shutil.copyfileobj(f,dest,8*1024*1024)
                dest.seek(entry[0]);dest.write(new_data)
                dest.flush();os.fsync(dest.fileno())
            except BaseException:
                dest.close();tmp.unlink(missing_ok=True);raise
        try:
            with tmp.open('rb') as verify:
                if read_table(verify)!=table or load(verify,entry)!=new_data: raise IOError('Output verification failed')
            if args.out.exists(): raise FileExistsError(args.out)
            tmp.rename(args.out)
        except BaseException:
            tmp.unlink(missing_ok=True);raise
        print(f'Created and verified {args.out}; original ISO unchanged.')
if __name__=='__main__': main()
