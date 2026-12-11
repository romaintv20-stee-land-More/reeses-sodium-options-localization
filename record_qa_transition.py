from pathlib import Path
import json,hashlib,shutil,re,zipfile,collections
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
summary=[]
for mc,loader in [('26.1','fabric'),('26.1','neoforge'),('26.1.1','fabric'),('26.1.1','neoforge'),('1.21.11','neoforge')]:
 row=next(x for x in matrix['stable'] if x['mc']==mc and x['loader']==loader)
 q=P/'qa-transition'/(mc+'-'+loader)
 r=load(q/'result.json')
 assert r['status']=='translation_and_gui_pass' and not r['markers']['error']
 assert all(r['markers'][k] for k in ('language','translations','screen_open','rendered','sweep'))
 assert row['sha256']==r['addon_sha256']==hashlib.sha256((P/'build-preview'/row['output']).read_bytes()).hexdigest()
 assert r['upstream_sha512']==hashlib.sha512((P/'upstream/backports'/f"{row['id']}.jar").read_bytes()).hexdigest()
 source=load(P/'upstream/backports'/f"{row['id']}.json")
 keys=len(source['languages']['en_us']);locales=row['language_files']
 n=keys*locales
 assert n==r['expected_comparisons'] and locales==r['expected_locales']
 assert f'RSOQA_TRANSLATIONS {keys} mismatches=0' in r['evidence']
 assert f'RSOQA_SWEEP locales={locales} keys={n} mismatches=0' in r['evidence']
 assert any(l.startswith('RSOQA_SCREEN_RENDERED frames=60') for l in r['evidence'])
 r['language_values_checked']=n;r['locale_dictionaries_checked']=locales
 r['upstream_mod_version']=row['upstream_mod_version']
 if loader=='fabric':
  r.pop('qa_configuration_note',None)
  r['rebuild_note']=row['previous_upstream']
 row['runtime_qa']={'status':'translation_and_gui_pass','report':'qa-report-transition.json','language_values_checked':n,'locale_dictionaries_checked':locales,'gui_locale':'de_de','addon_sha256':r['addon_sha256']}
 summary.append(r)
# Recheck every archive after the two replacement builds, including all SHA256 hashes.
total_entries=0
files=set()
excluded=set(load(P/'translation-progress.json')['remaining'])
for row in matrix['stable']+matrix['snapshots']:
 if row['status']!='archive_validated_runtime_not_tested':continue
 f=P/'build-preview'/row['output']
 assert f.name not in files;files.add(f.name)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
 a=load(P/'upstream/backports'/f"{row['id']}.json")
 assert hashlib.sha512((P/'upstream/backports'/f"{row['id']}.jar").read_bytes()).hexdigest()==a['sha512']
 en=a['languages']['en_us']
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None
  entries=0
  for n in z.namelist():
   if not re.fullmatch(r'assets/reeses-sodium-options/lang/[^/]+\.json',n):continue
   loc=Path(n).stem;assert loc not in excluded
   d=json.loads(z.read(n))
   assert set(d)<=set(en) and not set(d)&set(a['languages'].get(loc,{})),(f.name,loc)
   assert all(v.strip() and sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',v))==sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',en[k])) for k,v in d.items())
   entries+=len(d)
 assert entries==row.get('entries',12246)
 assert not row.get('unfilled_entries_excluding_six_review_codes',0)
 total_entries+=entries
assert len(files)==66
valid=[r for r in matrix['stable']+matrix['snapshots'] if r.get('runtime_qa',{}).get('status')=='translation_and_gui_pass']
assert len(valid)==13
comparisons=sum(r['runtime_qa']['language_values_checked'] for r in valid)
new=sum(r['language_values_checked'] for r in summary)
matrix.update(runtime_validated=len(valid),total_entries_across_jars=total_entries)
matrix['note']='66 applicable preview JARs archive-validated; ten inventoried combinations have no upstream language resources. 13 archives passed live language-loader sweep and GUI rendering; 53 await runtime validation. Fabric 26.1 and 26.1.1 rebuilt against RSO 2.2.0 because the previously selected release requires unavailable Sodium >=0.9.1. Six experimental dictionaries excluded; no public distribution.'
dump(P/'build-matrix.json',matrix)
dump(P/'qa-report-transition.json',{'results':summary,'new_runtime_validated_combinations':len(summary),'new_language_value_comparisons':new,'total_runtime_validated_combinations':len(valid),'total_language_value_comparisons':comparisons,'archive_recheck':{'jars':len(files),'entries':total_entries},'scope':'Live language-loader checks and GUI rendering in German; not native linguistic review or world gameplay. NeoForge development clients; Fabric production clients. Warning UI suppressed only in isolated NeoForge test profiles; logs retained. Initial 1.21.11 probe compilation failed due to source-inclusive merged JAR; using compiled named NeoForge artifact corrected the test harness.'})
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig').split('## Runtime QA transition batch')[0]
s+=f"""
## Runtime QA transition batch
Five additional runtime tests passed: 26.1 and 26.1.1 on Fabric and NeoForge, and 1.21.11 on NeoForge. The original chosen Fabric RSO 2.2.3 archive for 26.1/26.1.1 declares Sodium >=0.9.1, while the verified upstream version query offers Sodium 0.8.9 for these games. Both preview JARs were rebuilt against RSO 2.2.0+mc26.1.2 with Sodium 0.8.9+mc26.1.1; the superseded archives are retained locally and excluded from the current matrix. The 1.21.11 NeoForge probe uses the compiled named artifact and Java 21. All five tests opened and rendered the RSO GUI for 60 frames. {new:,} new merged language values checked, {comparisons:,} cumulative comparisons, {len(valid)}/66 runtime checks passed. All 66 current archives rechecked ({total_entries:,} add-on entries across JARs). The earlier archived reports describe the earlier build state; the current matrix and qa-report-transition.json supersede those counts. The six experimental review dictionaries remain excluded. No public release.
"""
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'qa_transition_batch.py',P/'repair_261_fabric.py',P/'record_qa_transition.py',P/'qa-report-transition.json']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('RUNTIME',len(valid),'NEW',len(summary),'NEW COMPARISONS',new,'CUMULATIVE',comparisons,'ARCHIVES',len(files),'ENTRIES',total_entries,flush=True)
