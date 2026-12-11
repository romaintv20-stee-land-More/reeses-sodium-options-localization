from pathlib import Path
import json,hashlib,shutil,re,zipfile,collections
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
summary=[]
for q in sorted((P/'qa-121').glob('*/result.json')):
 r=load(q)
 if not (r['mc'] in ('1.21.3','1.21.2','1.21.1','1.21') or (r['mc']=='1.21.11' and r['loader']=='quilt')):continue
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
  row['runtime_qa']={'status':'translation_and_gui_pass','report':'qa-report-121-wave3.json','language_values_checked':n,'locale_dictionaries_checked':locales,'gui_locale':'de_de','addon_sha256':r['addon_sha256']}
 else:r['language_values_checked']=0
 if r['mc']=='1.21.2' and r['loader']=='neoforge':r['rebuild_note']=row['previous_upstream']
 if r['mc']=='1.21.1' and r['loader']=='neoforge':r['qa_neoforge_version']='21.1.262';r['initial_attempt']='21.1.248 did not meet Sodium 0.8.15 dependency minimum; rerun with 21.1.262.'
 summary.append(r)
blocked=[]
for mc in ('1.21','1.21.9'):
 row=next(x for x in matrix['stable'] if x['mc']==mc and x['loader']=='neoforge')
 note={'mc':mc,'loader':'neoforge','reason':'Game-version and loader filtered upstream Sodium API returned no published NeoForge files for this Minecraft version. No dependency override attempted.'}
 row['runtime_blocker']=note['reason'];blocked.append(note)
valid=[r for r in matrix['stable']+matrix['snapshots'] if r.get('runtime_qa',{}).get('status')=='translation_and_gui_pass']
new=sum(r['status']=='translation_and_gui_pass' for r in summary)
comparisons=sum(r['runtime_qa']['language_values_checked'] for r in valid)
new_count=sum(r['language_values_checked'] for r in summary)
entries=0;files=set()
excluded=set(load(P/'translation-progress.json')['remaining'])
for row in matrix['stable']+matrix['snapshots']:
 if row['status']!='archive_validated_runtime_not_tested':continue
 f=P/'build-preview'/row['output'];assert f.name not in files;files.add(f.name)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
 a=load(P/'upstream/backports'/f"{row['id']}.json")
 assert hashlib.sha512((P/'upstream/backports'/f"{row['id']}.jar").read_bytes()).hexdigest()==a['sha512']
 en=a['languages']['en_us'];n=0
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None
  for path in z.namelist():
   if not re.fullmatch(r'assets/reeses-sodium-options/lang/[^/]+\.json',path):continue
   loc=Path(path).stem;assert loc not in excluded
   d=json.loads(z.read(path))
   assert set(d)<=set(en) and not set(d)&set(a['languages'].get(loc,{}))
   n+=len(d)
 assert n==row.get('entries',12246) and not row.get('unfilled_entries_excluding_six_review_codes',0)
 entries+=n
assert len(files)==66
matrix.update(runtime_validated=len(valid),total_entries_across_jars=entries)
matrix['note']=f'66 applicable preview JARs archive-validated; ten combinations without upstream language resources. {len(valid)} live language-loader and GUI tests passed; {66-len(valid)} not yet validated. Two NeoForge versions have no listed Sodium dependencies. Six experimental dictionaries excluded; no public distribution.'
dump(P/'build-matrix.json',matrix)
dump(P/'qa-report-121-wave3.json',{'results':summary,'new_runtime_validated_combinations':new,'new_language_value_comparisons':new_count,'total_runtime_validated_combinations':len(valid),'total_language_value_comparisons':comparisons,'archive_recheck':{'jars':len(files),'entries':entries},'pending_notes':blocked,'scope':'Live client language loading and GUI rendering in German; not native linguistic review or gameplay. 1.21.2 NeoForge rebuilt against RSO 1.8.0-beta.5 and tested with Sodium 0.6.0-beta.5. 1.21.11 Quilt probe constructor corrected without modifying distributable JAR. NeoForge development clients; warning dialog suppressed only in isolated profiles. Test processes closed intentionally.'})
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig').split('## Runtime QA 1.21 wave 3')[0]
s+=f"""
## Runtime QA 1.21 wave 3
{new} additional successful runtime tests; {new_count:,} newly compared merged language values and {comparisons:,} cumulative comparisons. {len(valid)}/66 previews have passed live translation loading and the RSO GUI rendering test in German. NeoForge 1.21.2 rebuilt against RSO 1.8.0-beta.5 with Sodium 0.6.0-beta.5, because the stable Sodium dependency required by the previously selected release is unavailable for that game/loader. The 1.21.11 Quilt profile was assembled using exact cached mappings and Quilt Loader 0.30.2 and passed the corrected single-argument GUI constructor test. The 1.21.1 NeoForge retry uses 21.1.262 (required by Sodium 0.8.15); see exact outcome in qa-report-121-wave3.json. NeoForge 1.21 and 1.21.9 have no Sodium artifacts in the official version query and remain unvalidated. All 66 current archives rechecked ({entries:,} entries). No native linguistic validation, world gameplay test, or public release.
"""
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'repair_1212_neoforge.py',P/'record_qa_121_wave3.py',P/'qa-report-121-wave3.json']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('RUNTIME',len(valid),'NEW',new,'NEW COMPARISONS',new_count,'CUMULATIVE',comparisons,'ARCHIVES',len(files),'ENTRIES',entries,flush=True)
