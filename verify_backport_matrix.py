from pathlib import Path
import json,zipfile,hashlib,collections,shutil,re
P=Path(__file__).resolve().parent
f=P/'build-matrix.json'
matrix=json.loads(f.read_text(encoding='utf-8'))
audit={x['id']:x for x in json.loads((P/'backport-audit.json').read_text(encoding='utf-8'))}
excluded=set(json.loads((P/'translation-progress.json').read_text())['remaining'])
counts=collections.Counter();files=set()
for r in matrix['stable']:
 if r['status']!='archive_validated_runtime_not_tested':
  assert r['mc'] in ('1.17','1.18','1.18.1'),r
  with zipfile.ZipFile(P/'upstream/backports'/f"{r['id']}.jar") as z:
   assert not any('/lang/' in n for n in z.namelist())
   assert 'Permission is hereby granted' in z.read('LICENSE.txt').decode('utf-8-sig')
  r.update(status='no_language_resources_in_audited_upstream',reason='Selected original archive has no language resource files; no empty add-on generated.')
  counts['no_lang']+=1
  continue
 fjar=P/'build-preview'/r['output']
 assert fjar.name not in files
 files.add(fjar.name)
 assert hashlib.sha256(fjar.read_bytes()).hexdigest()==r['sha256']
 a=json.loads((P/'upstream/backports'/f"{r['id']}.json").read_text(encoding='utf-8'))
 assert hashlib.sha512((P/'upstream/backports'/f"{r['id']}.jar").read_bytes()).hexdigest()==a['sha512']
 en=a['languages']['en_us'];entries=0
 with zipfile.ZipFile(fjar) as z:
  assert z.testzip() is None
  assert 'LICENSE' in z.namelist() and 'pack.mcmeta' in z.namelist()
  for n in z.namelist():
   if n.startswith('assets/reeses-sodium-options/lang/') and n.endswith('.json'):
    loc=Path(n).stem;assert loc not in excluded
    data=json.loads(z.read(n))
    assert set(data)<=set(en)
    assert not set(data)&set(a['languages'].get(loc,{})),(r['mc'],r['loader'],loc)
    for k,v in data.items():assert v.strip() and sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',v))==sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',en[k]))
    entries+=len(data)
  if r['loader']=='neoforge':assert 'META-INF/neoforge.mods.toml' in z.namelist() and 'rtv20/rsolocalization/Localization.class' in z.namelist()
  else:assert 'fabric.mod.json' in z.namelist()
 assert entries==r.get('entries',12246)
 counts[r['loader']]+=1
 counts['missing']+=r.get('unfilled_entries_excluding_six_review_codes',0)
 counts['partial']+=bool(r.get('unfilled_entries_excluding_six_review_codes'))
assert len(files)==65 and counts['no_lang']==3 and counts['partial']==7
matrix.update(archive_validated=65,runtime_validated=0,pending_stable=3,without_language_resources=3,archive_complete_except_review_codes=58,archive_partial_historical_keys=7,missing_historical_entries_across_combinations=counts['missing'])
f.write_text(json.dumps(matrix,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
r=P/'README.md'
s=r.read_text(encoding='utf-8-sig').split('## Historical build pass')[0]
s+="""
## Historical build pass
65 separate preview JARs have been generated and archive-validated for the 68 inventoried stable combinations: Fabric 33, NeoForge 18, Quilt 14 (Fabric-compatible metadata on Quilt). 58 are complete for the selected language resources, excluding the six pending linguistic-review dictionaries. Seven have untranslated historical strings: the older controller-guide footer tooltip, and two Sodium reset-overlay strings; they intentionally fall back to upstream English. Three selected original archives for Minecraft 1.17, 1.18 and 1.18.1 contain no language resources, so no empty add-on was generated. This finding applies to the audited original archives, not every possible historical release. The 1.16.5 preview adds three legacy locale translations (mi_nz, swg, gv_im) based on verified vanilla terminology. Official client SHA-1 and asset-index hashes were verified for the game metadata used in this build pass; exact upstream archive SHA-512 hashes and MIT notices are preserved. The JARs are local internal test builds; there are no runtime tests or public mod releases yet. See build-matrix.json and backport-audit.json.
"""
r.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'audit_backports.py',P/'backport-audit.json',P/'build_backports.py',P/'historical-translations.json',P/'verify_backport_matrix.py']+sorted((P/'upstream/game-metadata').glob('*.json'))\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('VERIFIED',len(files),'JARS',dict(counts),flush=True)
