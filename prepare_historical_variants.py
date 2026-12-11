from pathlib import Path
import json,re,unicodedata
P=Path(__file__).resolve().parent
keys=['rso.options.controller_guides.tooltip','rso.options.reset_button_overlay.name','rso.options.reset_button_overlay.tooltip']
sources=['Shows controller button hints in the footer when using a controller.','Sodium Reset Button Overlay',"Shows Sodium's Shift-hover reset-to-default button on changed options."]
progress=json.loads((P/'translation-progress.json').read_text(encoding='utf-8'))
locales=set(json.loads((P/'minecraft-locales-26.4.json').read_text(encoding='utf-8')))-{'en_us'}-set(progress['remaining'])
assert len(locales)==138
rows={};provenance={}
for f in sorted(P.glob('historical-variants-*.tsv')):
 for line in f.read_text(encoding='utf-8-sig').splitlines():
  if not line.strip():continue
  loc,*vals=line.split('|')
  if loc not in locales:continue
  assert loc not in rows and len(vals)==3 and all(v.strip() for v in vals),(f,loc)
  rows[loc]=vals;provenance[loc]='ChatGPT-authored historical variant; linguistic review pending'
if 'en_pt' in rows:rows['en_pt'][1]='Sodium Reset Button Overlay'
# Closely related regional variants with shared UI wording; not new independent translations.
regions={'fr_ca':'fr_fr','fr_ch':'fr_fr','de_at':'de_de','de_ch':'de_de','nl_be':'nl_nl','es_ar':'es_es','es_cl':'es_es','es_ec':'es_es','es_mx':'es_es','es_uy':'es_es','es_ve':'es_es','val_es':'ca_es','tl_ph':'fil_ph','zh_hk':'zh_tw'}
for loc,base in regions.items():
 if loc not in locales or loc in rows:continue
 vals=list(rows[base])
 if loc=='de_ch':vals=[v.replace('ß','ss') for v in vals]
 if loc in ('es_ar','es_cl','es_ec','es_mx','es_uy','es_ve'):vals=[v.replace('mando','control').replace('Mayús','Shift') for v in vals]
 if loc=='fr_ca':vals=[v.replace('Maj','Majuscule') for v in vals]
 rows[loc]=vals;provenance[loc]='Regional adaptation of '+base+'; linguistic review pending'
# Reuse the previously authored deterministic orthographic/style conversions.
regional_env={'translations':{'id_id':dict(zip(keys,rows['id_id']))},'en':dict(zip(keys,sources)),'provenance':{}}
exec((P/'regional_batch_31.py').read_text(encoding='utf-8-sig'),regional_env)
for loc in ('qid','en_ud'):
 rows[loc]=[regional_env['translations'][loc][k] for k in keys]
 provenance[loc]='Deterministic adaptation using regional_batch_31.py; review pending'
assert set(rows)==locales,(locales-set(rows))
# Preserve exact older source translations from verified MIT releases whenever available.
result={}
for i,(k,source) in enumerate(zip(keys,sources)):
 vals={loc:v[i] for loc,v in rows.items()}
 origins={loc:provenance[loc] for loc in vals}
 for vid in ('plO4qIIS','pUozf1GB','LY0HYKHO','j25gmOs5','laVM31w1','6uDeIhtx'):
  d=json.loads((P/'upstream/backports'/f'{vid}.json').read_text(encoding='utf-8'))
  if d['languages']['en_us'].get(k)!=source:continue
  for loc,lang in d['languages'].items():
   if loc in locales and k in lang and lang[k].strip():
    vals[loc]=lang[k];origins[loc]='Exact source official MIT translation from '+vid
 assert all(isinstance(v,str) and v.strip() and '\ufffd' not in v and '\n' not in v for v in vals.values())
 result[k]={'english':source,'translations':vals,'provenance':origins,'missing_locales':sorted(locales-set(vals))}
(P/'historical-variants.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for k,d in result.items():print(k,len(d['translations']),'remaining',d['missing_locales'])
