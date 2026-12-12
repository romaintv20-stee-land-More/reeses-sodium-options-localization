from pathlib import Path
import json,shutil,hashlib,zipfile,collections
P=Path(__file__).resolve().parent
D=P/'publication-1.0.0-beta.1'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
m=load(D/'publication-manifest.json')
rows=m['files']
# Additional public listing evidence for tricky legacy dependencies.
# File-page identification does not prove a byte-for-byte match or every supported tag.
evidence={
 ('1.16.5','fabric'):{'rso':'https://www.curseforge.com/minecraft/mc-mods/reeses-sodium-options/files/4665615','sodium':'https://www.curseforge.com/minecraft/mc-mods/sodium/files/3488820'},
 ('26.1','fabric'):{'rso':'https://www.curseforge.com/minecraft/mc-mods/reeses-sodium-options/files/8321353'},
 ('26.1.1','fabric'):{'rso':'https://www.curseforge.com/minecraft/mc-mods/reeses-sodium-options/files/8321353'},
 ('1.21.2','neoforge'):{'rso':'https://www.curseforge.com/minecraft/mc-mods/reeses-sodium-options/files/5849279','sodium':'https://www.curseforge.com/minecraft/mc-mods/sodium/files/5896143'}
}
for r in rows:
 k=(r['mc'],r['loader'])
 if k in evidence:r['curseforge_matching_named_dependency_pages']=evidence[k]
 assert r['curseforge_status']==r['nexus_status']=='not_uploaded'
 cf=D/r['curseforge_file'];nz=D/r['nexus_archive']
 assert hashlib.sha256(cf.read_bytes()).hexdigest()==r['sha256']
 assert hashlib.sha256(nz.read_bytes()).hexdigest()==r['nexus_sha256']
 with zipfile.ZipFile(nz) as z:
  assert z.testzip() is None and z.namelist()==[r['output']] and hashlib.sha256(z.read(r['output'])).hexdigest()==r['sha256']
assert len(rows)==len(list((D/'curseforge').glob('*.jar')))==len(list((D/'nexus').glob('*.zip')))==len(list((D/'changelogs').glob('*.txt')))==64
dump(D/'publication-manifest.json',m)
summary={'version':m['version'],'status':'local staging verified; no upload or public submission','files':len(rows),'cf_jars':64,'nexus_zips':64,'individual_changelogs':64,'loader_counts':dict(collections.Counter(r['loader'] for r in rows)),'verified_jars_sha256':64,'verified_zip_contents':64,'total_live_comparisons':sum(r['language_values_checked'] for r in rows),'blocked':m['blocked'],'review_excluded':m['review_excluded'],'platform_exact_dependency_availability':'individual verification and platform selector checks remain pending; four combinations have partial matching public listing evidence','logo_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in D.glob('logo-*.png')},'policy_sources':m['policy_sources'],'nexus_ai_tag':'AI-Generated Content','required_relations':m['curseforge']['default_relations'],'fabric_1_16_5_relation':m['curseforge']['file_specific_relation_1_16_5']}
dump(D/'stage-report.json',summary)
# Keep documentation and reproducible scripts in source repository; binaries stay local.
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig')
header='## Current development target'
i=s.index(header)
s=s[:i]+"""## Current status (December 12, 2026)

- 64 tested beta candidates: 34 Fabric, 16 NeoForge and 14 Quilt.
- 138 non-English dictionaries in the 26.4 build; 12,246 missing entries filled. Six experimental dictionaries remain excluded.
- 204,903 live language-value comparisons; all 64 tested clients passed the German GUI render probe. This is not a native-speaker review or gameplay test.
- The two dependency-blocked NeoForge combinations are not staged. Ten additional combinations have no upstream language resources.
- Local publication staging contains 64 exact validated JARs, 64 single-JAR Nexus ZIPs, compatibility metadata and platform copy. No mod upload or public release yet.
- See [publication checklist](publication-1.0.0-beta.1/UPLOAD-CHECKLIST.md), [compatibility table](publication-1.0.0-beta.1/compatibility.md), and [stage report](publication-1.0.0-beta.1/stage-report.json).
- Nexus Mods: AI-Generated Content disclosure required, plus disclosure of AI-authored page and promotional assets. All upstream credits and MIT license retained.

The sections below record historical development milestones and are superseded by the current status.

"""+s[i:]
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'prepare_publication.py',P/'publication-logo.ps1',P/'record_publication_stage.py']+[P/'publication-1.0.0-beta.1'/n for n in ('description-en.md','description-fr.md','summary-en.txt','changelog-en.txt','compatibility.md','compatibility.csv','UPLOAD-CHECKLIST.md','stage-report.json')]\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('STAGE VERIFIED',summary['files'],'FILES PER PLATFORM',summary['loader_counts'],flush=True)
