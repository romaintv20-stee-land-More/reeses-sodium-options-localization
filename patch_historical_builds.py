from pathlib import Path
import json,re
P=Path(__file__).resolve().parent
f=P/'prepare_historical_variants.py';s=f.read_text(encoding='utf-8-sig')
mark='# Preserve exact older source translations'
if 'regional_env=' not in s:
 insert="""# Reuse the previously authored deterministic orthographic/style conversions.
regional_env={'translations':{'id_id':dict(zip(keys,rows['id_id']))},'en':dict(zip(keys,sources)),'provenance':{}}
exec((P/'regional_batch_31.py').read_text(encoding='utf-8-sig'),regional_env)
for loc in ('qid','en_ud'):
 rows[loc]=[regional_env['translations'][loc][k] for k in keys]
 provenance[loc]='Deterministic adaptation using regional_batch_31.py; review pending'
assert set(rows)==locales,(locales-set(rows))
"""
 assert mark in s;s=s.replace(mark,insert+mark)
 f.write_text(s,encoding='utf-8')
f=P/'build_backports.py';s=f.read_text(encoding='utf-8-sig')
if "variants=json.loads" not in s:
 old="def fmt(s):"
 s=s.replace(old,"variants=json.loads((P/'historical-variants.json').read_text(encoding='utf-8'))\n"+old)
 old="  valid={k:full.get(loc,{}).get(k) for k in sorted(match-set(base))}"
 new=old+"\n  for k,v in src.items():\n   if k not in base and k in variants and variants[k]['english']==v:\n    candidate=variants[k]['translations'].get(loc)\n    if candidate is not None:valid[k]=candidate"
 assert old in s;s=s.replace(old,new)
 s=s.replace("'minecraft':'='+mc,'java'","'minecraft':upstream['depends']['minecraft'] if mc=='26.4-rc-2' else '='+mc,'java'")
 s=s.replace("for r in matrix['stable']:\n if r['mc'] not in games:continue","for r in matrix['stable']+matrix['snapshots']:\n if r['mc'] not in games:continue")
 f.write_text(s,encoding='utf-8')
