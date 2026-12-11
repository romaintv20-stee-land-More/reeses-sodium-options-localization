from pathlib import Path
import json,re,collections,shutil
P=Path(__file__).resolve().parent
matrix=json.loads((P/'../new-mod-opportunities-dec11/rso-full-matrix.json').read_text(encoding='utf-8-sig'))
assert len(matrix)==76
report=json.loads((P/'build-preview/build-report.json').read_text())
stable=[];pre=[]
for r in matrix:
 x={**r}
 isstable=bool(re.fullmatch(r'(?:1|26)\.\d+(?:\.\d+)?',r['mc']))
 x['status']='upstream_archive_and_license_audit_pending'
 if r['mc']=='26.4':
  f=next(f for f in report['files'] if f['file'].endswith('-'+r['loader']+'.jar'))
  x.update({'status':'archive_validated_runtime_not_tested','output':f['file'],'sha256':f['sha256']})
 (stable if isstable else pre).append(x)
assert len(stable)==68 and len(pre)==8
assert collections.Counter(r['loader'] for r in stable)=={'fabric':36,'neoforge':18,'quilt':14}
data={'stable_combinations':len(stable),'snapshot_combinations':len(pre),'archive_validated':2,'runtime_validated':0,'pending_stable':66,'stable':stable,'snapshots':pre,'note':'Historical upstream language keys and exact English source strings must be verified before reusing translations. Six complete experimental review dictionaries remain excluded. No mod distribution publication authorized.'}
(P/'build-matrix.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
(P/'build-report-26.4.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig').split('## Build preview 26.4')[0]
s+="""
## Build preview 26.4
All 145 Minecraft 26.4 locale codes have structurally complete candidate sets, including the English baseline. Six experimental review dictionaries remain excluded from packaged assets because linguistic review is pending. The 138 add-on resource dictionaries contain 12,246 missing entries; native review is still pending for them as well. The two local preview JARs for Fabric and NeoForge were created with version 1.0.0-beta.1 (internal test only). Archive integrity, resource key sets, placeholder preservation, and exact upstream JAR hashes were checked. No in-game validation or release upload has taken place. NeoForge was compiled with warnings treated as errors using the exact cached FML 13.0.0 and mergetool API dependency. See build-report-26.4.json and build-matrix.json. The build script expects the verified upstream JARs and game metadata in the local maintenance workspace. Do not treat archive validation as runtime compatibility.
"""
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'build_264_preview.py',P/'prepare_build_matrix.py',P/'build-report-26.4.json',P/'build-matrix.json']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('MATRIX',len(stable),len(pre),'BUILT',2,'PENDING',66)
