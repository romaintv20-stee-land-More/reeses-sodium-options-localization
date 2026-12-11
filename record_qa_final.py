from pathlib import Path
import json,hashlib,shutil,re,zipfile,collections
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
summary=[]
qs=[P/'qa-121'/(mc+'-fabric') for mc in ('1.19.4','1.19.3','1.19.2','1.19.1','1.19','1.18.2','1.17.1','1.16.5')]+[P/'qa-26.4-rc-2/fabric']
for q in qs:
 r=load(q/'result.json')
 row=next(x for x in matrix['stable']+matrix['snapshots'] if x['mc']==r['mc'] and x['loader']==r['loader'])
 assert row['sha256']==r['addon_sha256']==hashlib.sha256((P/'build-preview'/row['output']).read_bytes()).hexdigest()
 assert r['upstream_sha512']==hashlib.sha512((P/'upstream/backports'/f"{row['id']}.jar").read_bytes()).hexdigest()
 if r['status']=='translation_and_gui_pass':
  assert not r['markers']['error'] and all(r['markers'][k] for k in ('language','translations','screen_open','rendered','sweep'))
  keys=len(load(P/'upstream/backports'/f"{row['id']}.json")['languages']['en_us'])
  locales=row['language_files'];n=keys*locales
  evidence=[l[l.index('RSOQA_'):] for l in (q/'console.log').read_text(encoding='utf-8',errors='replace').splitlines() if 'RSOQA_' in l]
  assert any(f'RSOQA_TRANSLATIONS {keys} mismatches=0' in l for l in evidence)
  assert any(f'RSOQA_SWEEP locales={locales} keys={n} mismatches=0' in l for l in evidence)
  assert any('RSOQA_SCREEN_RENDERED frames=60' in l for l in evidence)
  r['evidence']=evidence;r['language_values_checked']=n;r['locale_dictionaries_checked']=locales
  r['java_runtime']='25 (QA harness; no assertion of runtime testing on the original minimum Java version)'
  row['runtime_qa']={'status':'translation_and_gui_pass','report':'qa-report-final.json','language_values_checked':n,'locale_dictionaries_checked':locales,'gui_locale':'de_de','addon_sha256':r['addon_sha256']}
 else:r['language_values_checked']=0
 if r['mc']=='1.16.5':
  r['resource_dependency']=load(q/'resource-dependency.json')
  r['rebuild_note']=row['previous_build']
  r['qa_note']='Sodium 0.2.0 has three option pages. Probe uses its actual three pages; Fabric API added as required dependency.'
 elif r['mc'] in ('1.18.2','1.17.1'):r['qa_note']='Initial launch lacked native LWJGL DLLs; copied exact-profile native files into isolated test directory.'
 summary.append(r)
valid=[r for r in matrix['stable']+matrix['snapshots'] if r.get('runtime_qa',{}).get('status')=='translation_and_gui_pass']
new=sum(r['status']=='translation_and_gui_pass' for r in summary)
comparisons=sum(r['runtime_qa']['language_values_checked'] for r in valid)
new_count=sum(r['language_values_checked'] for r in summary)
entries=0;files=set();excluded=set(load(P/'translation-progress.json')['remaining'])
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
   assert all(v.strip() and sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',v))==sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',en[k])) for k,v in d.items())
   n+=len(d)
 assert n==row.get('entries',12246) and not row.get('unfilled_entries_excluding_six_review_codes',0)
 entries+=n
assert len(files)==66
blocked=[{'mc':r['mc'],'loader':r['loader'],'reason':r['runtime_blocker']} for r in matrix['stable'] if r.get('runtime_blocker')]
pending=[{'mc':r['mc'],'loader':r['loader']} for r in matrix['stable']+matrix['snapshots'] if r['status']=='archive_validated_runtime_not_tested' and not r.get('runtime_qa') and not r.get('runtime_blocker')]
import tomllib
for r in valid:
 if not r.get('upstream_mod_version'):
  a=load(P/'upstream/backports'/f"{r['id']}.json")
  r['upstream_mod_version']=json.loads(a['metadata']['fabric.mod.json'])['version'] if r['loader']!='neoforge' else tomllib.loads(a['metadata']['META-INF/neoforge.mods.toml'])['mods'][0]['version']
matrix.update(runtime_validated=len(valid),total_entries_across_jars=entries,publication_candidates=[{'mc':r['mc'],'loader':r['loader'],'output':r['output'],'sha256':r['sha256'],'upstream_mod_version':r['upstream_mod_version']} for r in valid],runtime_blocked=len(blocked),runtime_pending=len(pending))
matrix['note']=f'66 preview archives checked. {len(valid)} live language-loader and GUI tests passed, {len(blocked)} dependency-blocked, {len(pending)} pending. Ten inventoried combinations have no upstream language resources. Six experimental dictionaries excluded; no public distribution.'
dump(P/'build-matrix.json',matrix)
dump(P/'qa-report-final.json',{'results':summary,'new_runtime_validated_combinations':new,'new_language_value_comparisons':new_count,'total_runtime_validated_combinations':len(valid),'total_language_value_comparisons':comparisons,'archive_recheck':{'jars':len(files),'entries':entries},'blocked':blocked,'pending':pending,'scope':'Live language loader, exact dictionary values and German GUI rendered for 60 frames. Official mappings downloaded and hash-verified locally, not redistributed. Older Fabric tests executed using Java 25 with Java 17 test probe; original minimum Java runtimes not individually validated. NeoForge development clients. Not native linguistic review or gameplay. 1.21.4 NeoForge had OpenGL diagnostics; prior report retains qualification. The six experimental dictionaries remain excluded.'})
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig').split('## Final legacy and snapshot QA')[0]
s+=f"""
## Final legacy and snapshot QA
{new} additional successful runtime tests; {new_count:,} newly compared merged language values and {comparisons:,} cumulative comparisons. {len(valid)}/66 previews passed live language loading and GUI rendering. {len(blocked)} dependency-blocked combinations are excluded from publication candidates; {len(pending)} other runtime checks remain pending. Ten additional inventoried combinations have no upstream language resources. Minecraft 1.16.5 requires Fabric API >=0.42.0 for resource loading; its metadata was corrected and the translations are unchanged. The final RC test uses the SHA-1 verified 26.4-rc-2 client and exact Sodium 0.9.4-beta.2. Older Fabric profiles used Java 25 and a Java 17 test probe, not the original minimum Java runtimes. Native linguistic review, independent visual review of all languages, and gameplay are not claimed. The 1.21.4 NeoForge graphical diagnostics remain documented. The six experimental review dictionaries remain excluded. All 66 archives rechecked ({entries:,} entries). No public mod release.
"""
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'prepare_legacy_qa.py',P/'qa_legacy_batch.py',P/'qa_rc2.py',P/'repair_1165_resources.py',P/'record_qa_final.py',P/'qa-report-final.json']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('RUNTIME',len(valid),'NEW',new,'NEW COMPARISONS',new_count,'CUMULATIVE',comparisons,'ARCHIVES',len(files),'ENTRIES',entries,'BLOCKED',len(blocked),'PENDING',len(pending),flush=True)
