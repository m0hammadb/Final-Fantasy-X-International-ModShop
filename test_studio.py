# FFX International Mod Studio v2.1.0
# Developed by Mohammad Bashirinia
# SPDX-License-Identifier: MIT
import unittest, tempfile, json, struct, zipfile, os, sys
from pathlib import Path
import engine as E, iso_format as F, scenarios as S
class TestEngine(unittest.TestCase):
 def setUp(self):self.p=E.Project()
 def test_baseline(self):self.assertEqual(len(self.p.base),361);self.assertEqual(self.p.base[22]['hp'],140)
 def test_edit_undo(self):
  self.p.commit({22:{'hp':1400,'ap':90}});self.assertEqual(self.p.values(22)['hp'],1400);self.p.back();self.assertEqual(self.p.values(22)['hp'],140);self.p.forward();self.assertEqual(self.p.values(22)['ap'],90);self.p.reset([22]);self.assertFalse(self.p.edits)
 def test_atomic_validation(self):
  with self.assertRaises(ValueError):self.p.commit({22:{'hp':1000},23:{'strength':256}})
  self.assertFalse(self.p.edits)
 def test_roundtrip(self):
  self.p.commit({22:{'hp':1400},344:{'hp':24000000}});s=json.loads(json.dumps(self.p.serialize()));q=E.Project();q.restore(s);self.assertEqual(self.p.edits,q.edits);s['edits']['22']['hp']['old']=123
  with self.assertRaises(ValueError):q.restore(s)
 def test_random(self):
  rule={'hp':('Random multiplier',.1,10),'strength':('Set',999,999)};a,c=self.p.rule([22,23],rule,88,preview=True);b,d=self.p.rule([23,22],rule,88,preview=True);self.assertEqual(a,b);self.assertEqual(c,2);self.assertFalse(self.p.edits)
 def test_presets(self):
  for p in S.P:
   for scope,rules in p['rules']:
    ids=scope if isinstance(scope,list) else self.p.scope(scope);self.assertTrue(ids);self.p.rule(ids,rules,preview=True)
 def test_lua(self):
  lua=E.formation_lua([22]*4);self.assertIn('0x1016,0x1016,0x1016,0x1016,0xFFFF',lua);self.assertIn('ffxRestoreFormation',lua)
  with self.assertRaises(ValueError):E.formation_lua([22]*5)
 def test_actual_records(self):
  path=Path(os.environ.get('FFX_TEST_ARCHIVE','../ffx_candidate_data.zip'))
  if not path.exists():self.skipTest('Original candidate archive unavailable')
  with zipfile.ZipFile(path) as z:
   for i in range(271):
    b=z.read(f'files/FILE{F.FIRST+i:05}.bin');_,name,old=F.parse(b,i);self.assertEqual({'name':name,**old},self.p.base[i]);edits={k:E.bound(k,v*2+1) for k,v in old.items()};patched,_,_,new=F.changed(b,i,edits);self.assertEqual(new,edits);self.assertEqual(len(patched),len(b))
 def test_copy_pipeline(self):
  # Compact synthetic disc with two real extracted records, original format functions retained except allocation table and disc length.
  from unittest.mock import patch
  path=Path(os.environ.get('FFX_TEST_ARCHIVE','../ffx_candidate_data.zip'))
  if not path.exists():self.skipTest('Original candidate archive unavailable')
  with tempfile.TemporaryDirectory() as d,zipfile.ZipFile(path) as z:
   src=Path(d)/'source.iso';out=Path(d)/'out.iso';base={i:self.p.base[i] for i in (22,23)};q=E.Project(base);q.commit({22:{'hp':1400,'ap':90}});a=z.read('files/FILE08782.bin');b=z.read('files/FILE08783.bin');data=b'PREAMBLE'+a+b+b'TRAILER';src.write_bytes(data);table={22:(8,len(a)),23:(8+len(a),len(b))}
   with patch.object(F,'read_table',return_value=table),patch.object(F,'DISC_SIZE',len(data)):
    self.assertEqual(E.inspect_iso(src,base),[]);self.assertEqual(E.build_iso(src,out,q),1);self.assertEqual(src.read_bytes(),data);self.assertEqual(out.read_bytes()[8+len(a):],b+b'TRAILER');self.assertEqual(F.parse(out.read_bytes()[8:8+len(a)],22)[2]['hp'],1400)
    with self.assertRaises(ValueError):E.build_iso(src,src,q)
    with self.assertRaises(ValueError):E.build_iso(src,out,q)
    with self.assertRaises(InterruptedError):E.build_iso(src,Path(d)/'cancel.iso',q,cancel=lambda:True)
    self.assertFalse((Path(d)/'cancel.iso').exists());self.assertFalse(list(Path(d).glob('*.partial')))
    with self.assertRaises(ValueError):E.build_iso(out,Path(d)/'bad.iso',q)
if __name__=='__main__':unittest.main(verbosity=2)
