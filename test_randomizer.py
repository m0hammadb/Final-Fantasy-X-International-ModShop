# FFX International Mod Studio v2.1.0
# Developed by Mohammad Bashirinia
# SPDX-License-Identifier: MIT
"""Tests for quality tiers, precise resource patching, and seeded loot randomization."""
import unittest, tempfile, pathlib, os, struct, zipfile, json
from unittest.mock import patch
import engine as E, iso_format as F, randomizer as R, scenarios as S

class RandomizerTests(unittest.TestCase):
 def setUp(self):self.q=E.Project()
 def test_all_presets_all_tiers(self):
  self.assertEqual(len(S.P),60)
  for p in S.P:
   out={}
   for scope,rules in p['rules']:
    ids=scope if isinstance(scope,list) else self.q.scope(scope)
    d,_=self.q.rule(ids,rules,preview=True)
    for i,updates in d.items():out.setdefault(i,{}).update(updates)
   for mode in R.PRESET_MODES:
    a=R.apply_quality(out,mode,42,E.bound)
    self.assertEqual(a,R.apply_quality(out,mode,42,E.bound))
    for d in a.values():
     for k,v in d.items():E.validate(k,v)
 def test_tier_direction(self):
  baseline={22:{'hp':1000,'ap':100,'gil':100,'overkill':100}}
  tiers=[R.apply_quality(baseline,m,42,E.bound)[22] for m in R.QUALITIES]
  self.assertEqual([x['hp'] for x in tiers],sorted((x['hp'] for x in tiers),reverse=True))
  self.assertEqual([x['ap'] for x in tiers],sorted(x['ap'] for x in tiers))
  self.assertEqual(R.apply_quality(baseline,R.PRESET_MODES[0],42,E.bound),baseline)
  a=E.gauntlet(self.q,self.q.scope('Regular'),quality='Very Poor')
  b=E.gauntlet(self.q,self.q.scope('Regular'),quality='Very Excellent')
  self.assertGreater(a[0]['target_hp'],b[0]['target_hp'])
 def test_config_persistence(self):
  c=R.config(42,[22,23],{'gear':'Very Excellent','shops':'Mixed • all tiers'},True)
  self.q.set_extra(c);self.q.commit({22:{'hp':1400}})
  saved=json.loads(json.dumps(self.q.serialize()));q=E.Project();q.restore(saved)
  self.assertEqual(q.extra,c);self.assertEqual(q.edits,self.q.edits)
  self.q.reset();self.assertFalse(self.q.edits);self.assertFalse(self.q.extra)
  self.q.back();self.assertEqual(self.q.extra,c);self.assertEqual(self.q.values(22)['hp'],1400)
  self.q.forward();self.assertFalse(self.q.extra);self.q.back()
  self.q.back();self.assertEqual(self.q.extra,c);self.assertFalse(self.q.edits)
  with self.assertRaises(ValueError):R.config(1,[],{'gear':'Very Poor'})
  with self.assertRaises(ValueError):R.config(1,[22],{'shops':'Impossible'})
 def test_compression(self):
  for data in (b'a',bytes(range(256))*10,b'\0'*3000):
   self.assertEqual(R.decode(R.encode_literal(data)),data)
  with self.assertRaises(ValueError):R.decode(b'\x01\x05\0\0\0')
 def test_actual_resources_and_copy(self):
  archive=pathlib.Path(os.environ.get('FFX_TEST_ARCHIVE','../ffx_candidate_data.zip'))
  if not archive.exists():self.skipTest('Original candidate archive unavailable')
  with tempfile.TemporaryDirectory() as d,zipfile.ZipFile(archive) as z:
   src=pathlib.Path(d)/'source.iso';out=pathlib.Path(d)/'out.iso';raws={i:z.read(f'files/FILE{F.FIRST+i:05}.bin') for i in range(271)}
   resources={};locations={};data=bytearray(65536)
   for i in R.FILES:
    blob=z.read(f'files/FILE{i:05}.bin');raw=R.verify_resource(i,blob);resources[i]=raw
    pos=len(data);cap=(len(blob)+2047)//2048*2048;locations[i]=(pos,cap)
    word=(pos//2048)|(4<<20)|((cap-len(blob))//8<<24)
    struct.pack_into('<I',data,i*4,word);data.extend(blob);data.extend(b'\0'*(cap-len(blob)))
   struct.pack_into('<I',data,(max(R.FILES)+1)*4,len(data)//2048)
   table={}
   for i,raw in raws.items():table[i]=(len(data),len(raw));data.extend(raw)
   src.write_bytes(data);base={i:self.q.base[i] for i in raws};q=E.Project(base)
   c=R.config(48,range(1,99),{k:R.MODES[0] for k in R.MODULES},True);q.set_extra(c);q.commit({22:{'hp':1400}})
   with patch.object(F,'TABLE',0),patch.object(F,'DISC_SIZE',len(data)),patch.object(F,'read_table',return_value=table):
    with src.open('rb') as f:
     loot,patches,report=R.prepare(f,raws,c);self.assertEqual((loot,patches,report),R.prepare(f,raws,c))
    self.assertGreater(len(loot),80);self.assertEqual(len(patches),4)
    for i,new in loot.items():
     h,_,stats=F.parse(new,i);self.assertEqual(stats,F.parse(raws[i],i)[2]);self.assertEqual(new[:h[5]],raws[i][:h[5]]);self.assertEqual(new[h[6]:],raws[i][h[6]:])
    n,m,_=E.preview_extended(src,q,c);self.assertEqual((n,m),(len(loot),4))
    self.assertEqual(E.build_iso(src,out,q),len(set(loot)|{22})+4)
    self.assertEqual(src.read_bytes(),data)
    result=out.read_bytes()
    # Do not change any FAT entry or sector padding, even when the file is compressed.
    self.assertEqual(result[:65536],data[:65536])
    for idx in (7936,7937,7938,7940):
     pos,cap=locations[idx];old_blob=z.read(f'files/FILE{idx:05}.bin')
     new_blob=result[pos:pos+len(old_blob)]
     self.assertEqual(R.trace_origins(new_blob),R.trace_origins(old_blob))
     self.assertEqual(result[pos+len(old_blob):pos+cap],data[pos+len(old_blob):pos+cap])
    with out.open('rb') as f:
     self.assertEqual(F.parse(F.load(f,table[22]),22)[2]['hp'],1400)
     for idx in (7936,7937,7938,7940):
      pos,cap=locations[idx];f.seek(idx*4);word=struct.unpack('<I',f.read(4))[0];f.seek(pos);decoded=R.decode(f.read(cap-(word>>24)*8))
      self.assertEqual(len(decoded),len(resources[idx]));self.assertNotEqual(decoded,resources[idx])
      if idx in (7937,7938):
       for row in range(47):
        original=struct.unpack_from('<16H',resources[idx],22+34*row);new=struct.unpack_from('<16H',decoded,22+34*row)
        self.assertEqual([bool(x) for x in new],[bool(x) for x in original])
    with self.assertRaises(ValueError):E.build_iso(out,pathlib.Path(d)/'again.iso',q)
    # Only the shop modules, no stat edits or monster reward changes.
    q=E.Project(base);q.set_extra(R.config(7,[],{'shops':'Very Excellent'}))
    self.assertEqual(E.build_iso(src,pathlib.Path(d)/'only_shops.iso',q),1)

 def test_shop_fixed_stream_every_quality(self):
  archive=pathlib.Path(os.environ.get('FFX_TEST_ARCHIVE','../ffx_candidate_data.zip'))
  if not archive.exists():self.skipTest('Original candidate archive unavailable')
  with zipfile.ZipFile(archive) as z:
   blobs={i:z.read(f'files/FILE{i:05}.bin') for i in R.FILES}
   resources={i:R.verify_resource(i,b) for i,b in blobs.items()}
   locations={i:(0,b) for i,b in blobs.items()}
   item_catalog,_=R.loot_catalog({i:z.read(f'files/FILE{F.FIRST+i:05}.bin') for i in range(271)})
   for mode in R.MODES:
    c=R.config(42,[],{'shops':mode,'gearshops':mode},True)
    result,log=R.randomize_tables(resources,locations,c,item_catalog)
    self.assertEqual(set(result),{7937,7938})
    for i,encoded in result.items():
     old=resources[i];new=R.decode(encoded);origins=R.trace_origins(blobs[i])
     self.assertEqual(len(encoded),len(blobs[i]))
     self.assertEqual(R.trace_origins(encoded),origins)
     self.assertEqual(old[:20],new[:20]);self.assertNotEqual(old,new)
     for j,(a,b) in enumerate(zip(blobs[i],encoded)):
      if a!=b:self.assertIn(j,origins)
     for r in range(47):
      at=20+r*34
      self.assertEqual(old[at:at+2],new[at:at+2])
      before=struct.unpack_from('<16H',old,at+2);after=struct.unpack_from('<16H',new,at+2)
      self.assertEqual([bool(v) for v in before],[bool(v) for v in after])
      self.assertEqual(len([v for v in after if v]),len(set(v for v in after if v)))
      for j,(a,b) in enumerate(zip(before,after)):
       if not a:continue
       if i==7938:
        if j<2 or a in (0x2000,0x2006):self.assertEqual(a,b)
        self.assertTrue(0x2000<=b<=0x20fc)
       else:
        cat=resources[7939];self.assertTrue(1<=b<=427)
        self.assertEqual(cat[20+22*a+4:20+22*a+6],cat[20+22*b+4:20+22*b+6])
    print(mode, [line for line in log if 'stock slots changed' in line])
if __name__=='__main__':unittest.main(verbosity=2)
