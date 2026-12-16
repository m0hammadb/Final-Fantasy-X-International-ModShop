# FFX International Mod Studio v2.1.0
# Developed by Mohammad Bashirinia
# SPDX-License-Identifier: MIT
"""Headless scenario generation, validation, and ISO building."""
import argparse,json,sys
from pathlib import Path
import engine as E, scenarios as S, iso_format as F, randomizer as R

def main():
 p=argparse.ArgumentParser(description='FFX International Mod Studio v2.1.0 | Developed by Mohammad Bashirinia');p.add_argument('--version',action='version',version='FFX International Mod Studio 2.1.0 — Developed by Mohammad Bashirinia');sub=p.add_subparsers(dest='command')
 sub.add_parser('presets')
 a=sub.add_parser('make');a.add_argument('preset');a.add_argument('output',type=Path);a.add_argument('--seed',type=int,default=42);a.add_argument('--quality',choices=R.PRESET_MODES,default=R.PRESET_MODES[0])
 a=sub.add_parser('randomize');a.add_argument('output',type=Path);a.add_argument('--seed',type=int,default=42);a.add_argument('--quality',choices=R.MODES,default=R.MODES[0]);a.add_argument('--scope',default='Regular');a.add_argument('--modules',nargs='+',choices=R.MODULES,default=list(R.MODULES));a.add_argument('--expanded',action='store_true')
 a=sub.add_parser('preview');a.add_argument('scenario',type=Path);a.add_argument('--iso',required=True,help='Path to your original SLPS-25088 ISO')
 a=sub.add_parser('validate');a.add_argument('--iso',required=True,help='Path to your original SLPS-25088 ISO')
 a=sub.add_parser('build');a.add_argument('scenario',type=Path);a.add_argument('output',type=Path);a.add_argument('--iso',required=True,help='Path to your original SLPS-25088 ISO')
 a=sub.add_parser('export');a.add_argument('scenario',type=Path);a.add_argument('output',type=Path)
 args=p.parse_args();
 if not args.command:p.error('a command is required');
 q=E.Project()
 if args.command=='presets':
  for x in S.P:print(f"{x['name']} [{x['group']}] — {x['description']}")
 elif args.command=='make':
  x=next((x for x in S.P if x['name'].casefold()==args.preset.casefold()),None)
  if not x:raise ValueError('Unknown preset; use presets command')
  d={}
  for j,(scope,rules) in enumerate(x['rules']):
   ids=scope if isinstance(scope,list) else q.scope(scope);changes,_=q.rule(ids,rules,args.seed+j,'original',True)
   for i,updates in changes.items():d.setdefault(i,{}).update(updates)
  q.commit(R.apply_quality(d,args.quality,args.seed,E.bound));q.name=x['name'];q.notes=x['description']
  with args.output.open('x',encoding='utf-8') as f:json.dump(q.serialize(),f,indent=2)
  print(f'Saved {len(q.edits)} modified records to {args.output}')
 elif args.command=='randomize':
  ids=q.scope(args.scope);q.set_extra(R.config(args.seed,ids,{k:args.quality for k in args.modules},args.expanded));q.name='Randomizer'
  with args.output.open('x',encoding='utf-8') as f:json.dump(q.serialize(),f,indent=2)
  print(f'Saved randomizer configuration to {args.output}')
 elif args.command=='preview':
  q.restore(json.loads(args.scenario.read_text(encoding='utf-8-sig')))
  n,m,report=E.preview_extended(args.iso,q,q.extra);print(f'{n} monster reward records / {m} resources changed');print('\n'.join(report))
 elif args.command=='validate':
  d=E.inspect_iso(args.iso,q.base)
  if d:raise ValueError(f'Original database mismatch: {d}')
  print('All 361 monster records match.')
 else:
  q.restore(json.loads(args.scenario.read_text(encoding='utf-8-sig')))
  if args.command=='export':q.export_csv(args.output)
  else:
   last=[-10]
   def progress(a,b):
    n=int(a/b*100)
    if n>=last[0]+5 or n==100:print(f'Copy {n}%',flush=True);last[0]=n
   print(f'Created {args.output}, verified {E.build_iso(args.iso,args.output,q,progress)} modified records')
if __name__=='__main__':
 try:main()
 except Exception as e:print(f'ERROR: {e}',file=sys.stderr);sys.exit(1)
