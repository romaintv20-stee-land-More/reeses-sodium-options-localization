from pathlib import Path
import json,hashlib,shutil,re
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
summary=[]
for q in sorted((P/'qa-121').glob('*/result.json')):
 r=load(q)
 if r['mc'] not in ('1.21.7','1.21.6','1.21.5','1.21.4'):continue
 row=next(x for x in matrix['stable'] if x['mc']==r['mc'] and x['loader']==r['loader'])
 assert row['sha256']==r['addon_sha256']==hashlib.sha256((P/'build-preview'/row['output']).read_bytes()).hexdigest()
 assert r['upstream_sha512']==hashlib.sha512((P/'upstream/backports'/f"{row['id']}.jar").read_bytes()).hexdigest()
 if r['status']=='translation_and_gui_pass':
  assert not r['markers']['error'] and all(r['markers'][k] for k in ('language','translations','screen_open','rendered','sweep'))
  keys=len(load(P/'upstream/backports'/f"{row['id']}.json")['languages']['en_us'])
  locales=row['language_files'];n=keys*locales
  assert n==r['expected_comparisons'] and locales==r['expected_locales']
  # Fabric/Quilt logging prefixes differ. Match evidence markers without changing their meaning.
  assert any(f'RSOQA_TRANSLATIONS {keys} mismatches=0' in l for l in r['evidence'])
  assert any(f'RSOQA_SWEEP locales={locales} keys={n} mismatches=0' in l for l in r['evidence'])
  assert any('RSOQA_SCREEN_RENDERED frames=60' in l for l in r['evidence'])
  r['language_values_checked']=n;r['locale_dictionaries_checked']=locales
  row['runtime_qa']={'status':'translation_and_gui_pass','report':'qa-report-121-wave2.json','language_values_checked':n,'locale_dictionaries_checked':locales,'gui_locale':'de_de','addon_sha256':r['addon_sha256']}
 else:r['language_values_checked']=0
 if r['mc']=='1.21.4' and r['loader']=='neoforge':
  r['graphics_note']='OpenGL debug GL_INVALID_OPERATION messages present in the client log; all localization comparisons and 60-frame GUI probe passed. Visual correctness not independently inspected.'
 summary.append(r)
valid=[r for r in matrix['stable']+matrix['snapshots'] if r.get('runtime_qa',{}).get('status')=='translation_and_gui_pass']
new=sum(r['status']=='translation_and_gui_pass' for r in summary)
comparisons=sum(r['runtime_qa']['language_values_checked'] for r in valid)
new_count=sum(r['language_values_checked'] for r in summary)
matrix['runtime_validated']=len(valid)
matrix['note']=f'66 applicable preview JARs archive-validated; ten combinations without upstream language resources. {len(valid)} live language-loader and GUI tests passed; {66-len(valid)} pending. Six experimental dictionaries excluded; no public distribution.'
dump(P/'build-matrix.json',matrix)
dump(P/'qa-report-121-wave2.json',{'results':summary,'new_runtime_validated_combinations':new,'new_language_value_comparisons':new_count,'total_runtime_validated_combinations':len(valid),'total_language_value_comparisons':comparisons,'pending_notes':[{'mc':'1.21.9','loader':'neoforge','reason':'No Sodium NeoForge artifact returned by game-version-filtered upstream API. Compatibility not yet established.'},{'mc':'1.21.11','loader':'quilt','reason':'No existing exact stable Quilt QA launch profile; needs separate setup.'}],'scope':'Actual client language loading and GUI rendering in German; not native linguistic review or gameplay. Fabric/Quilt probe uses official-to-intermediary mapping. Older RSO screens constructed with four actual Sodium option pages. Initial harness mapping and old constructor errors corrected; no distributable add-on files changed. NeoForge development clients; warning dialog suppressed only in isolated profiles. Test processes closed intentionally.'})
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig').split('## Runtime QA 1.21 wave 2')[0]
s+=f"""
## Runtime QA 1.21 wave 2
{new} additional successful runtime tests; {new_count:,} newly compared merged language values and {comparisons:,} cumulative comparisons. {len(valid)}/66 previews have passed live translation loading and the RSO GUI rendering test in German. The 1.21 Fabric/Quilt probe maps the required symbols from verified official and intermediary mappings. Older RSO screens need the actual Sodium option pages and the older setScreen method. Quilt launch profiles for 1.21.4 through 1.21.6 were assembled using cached exact-version mappings and Quilt Loader 0.30.2. Exact archive hashes are recorded in qa-report-121-wave2.json. 1.21.9 NeoForge dependency availability and 1.21.11 Quilt profile setup remain unresolved. No native linguistic validation, world gameplay test, or public release.
"""
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'extend_quilt_profiles.py',P/'record_qa_121_wave2.py',P/'qa-report-121-wave2.json']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('RUNTIME',len(valid),'NEW',new,'NEW COMPARISONS',new_count,'CUMULATIVE',comparisons,flush=True)
