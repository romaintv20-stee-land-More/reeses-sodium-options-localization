from pathlib import Path
import json,hashlib,shutil,re
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
summary=[]
for q in sorted((P/'qa-121').glob('1.20*/result.json')):
 r=load(q)
 row=next(x for x in matrix['stable'] if x['mc']==r['mc'] and x['loader']==r['loader'])
 assert row['sha256']==r['addon_sha256']==hashlib.sha256((P/'build-preview'/row['output']).read_bytes()).hexdigest()
 assert r['upstream_sha512']==hashlib.sha512((P/'upstream/backports'/f"{row['id']}.jar").read_bytes()).hexdigest()
 if r['status']=='translation_and_gui_pass':
  assert not r['markers']['error'] and all(r['markers'][k] for k in ('language','translations','screen_open','rendered','sweep'))
  keys=len(load(P/'upstream/backports'/f"{row['id']}.json")['languages']['en_us'])
  locales=row['language_files'];n=keys*locales
  assert n==r['expected_comparisons'] and locales==r['expected_locales']
  assert any(f'RSOQA_TRANSLATIONS {keys} mismatches=0' in l for l in r['evidence'])
  assert any(f'RSOQA_SWEEP locales={locales} keys={n} mismatches=0' in l for l in r['evidence'])
  assert any('RSOQA_SCREEN_RENDERED frames=60' in l for l in r['evidence'])
  r['language_values_checked']=n;r['locale_dictionaries_checked']=locales
  row['runtime_qa']={'status':'translation_and_gui_pass','report':'qa-report-120.json','language_values_checked':n,'locale_dictionaries_checked':locales,'gui_locale':'de_de','addon_sha256':r['addon_sha256']}
 else:r['language_values_checked']=0
 if r['mc'] in ('1.20','1.20.1'):r['initial_attempt']='Early TitleScreen tick occurred before resource loading completed; retry delays probe to 180 ticks. No add-on change.'
 summary.append(r)
valid=[r for r in matrix['stable']+matrix['snapshots'] if r.get('runtime_qa',{}).get('status')=='translation_and_gui_pass']
new=sum(r['status']=='translation_and_gui_pass' for r in summary)
comparisons=sum(r['runtime_qa']['language_values_checked'] for r in valid)
new_count=sum(r['language_values_checked'] for r in summary)
matrix['runtime_validated']=len(valid)
matrix['note']=f'66 applicable preview JARs archive-validated; ten combinations without upstream language resources. {len(valid)} live language-loader and GUI tests passed; {66-len(valid)} not yet validated. Six experimental dictionaries excluded; no public distribution.'
dump(P/'build-matrix.json',matrix)
dump(P/'qa-report-120.json',{'results':summary,'new_runtime_validated_combinations':new,'new_language_value_comparisons':new_count,'total_runtime_validated_combinations':len(valid),'total_language_value_comparisons':comparisons,'scope':'Live language loader and German GUI rendered for 60 frames. Verified Mojang client mappings downloaded locally for older versions and not redistributed. Legacy Sodium option-page classes used. No native linguistic validation or gameplay test.'})
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig').split('## Runtime QA 1.20')[0]
s+=f"""
## Runtime QA 1.20
{new} successful runtime tests; {new_count:,} newly compared merged language values and {comparisons:,} cumulative comparisons. {len(valid)}/66 previews have passed live translation loading and the RSO GUI rendering test in German. Legacy official client mappings verified by SHA-1 against Mojang metadata, used locally, not redistributed. Legacy Sodium option-page class names and Java target adapted in the QA probe. See qa-report-120.json for exact per-version outcomes. No native linguistic validation, world gameplay test, or public release.
"""
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'prepare_120_qa.py',P/'qa_120_batch.py',P/'record_qa_120.py',P/'qa-report-120.json']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('RUNTIME',len(valid),'NEW',new,'NEW COMPARISONS',new_count,'CUMULATIVE',comparisons,flush=True)
