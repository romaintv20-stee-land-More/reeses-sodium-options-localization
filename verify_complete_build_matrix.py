from pathlib import Path
import json,zipfile,hashlib,collections,re,shutil,tomllib
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
excluded=set(load(P/'translation-progress.json')['remaining'])
audit={r['id']:r for r in load(P/'backport-audit.json')}
legacy=load(P/'legacy-alternatives-audit.json')
assert len(legacy)==12 and all('error' not in r and not r['language_resources'] for r in legacy)
variants=load(P/'historical-variants.json')
assert all(len(v['translations'])==138 and not v['missing_locales'] for v in variants.values())
modern=load(P/'source-en_us.json')
full=load(P/'upstream/fabric-languages.json')
for f in (P/'assets/reeses-sodium-options/lang').glob('*.json'):full.setdefault(f.stem,{}).update(load(f))
for k,v in load(P/'historical-translations.json').items():
 assert modern[k]==v['english']
 for loc,s in v['translations'].items():full.setdefault(loc,{})[k]=s
fmt=lambda s:sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
counts=collections.Counter();files=set();total=0
for group in ('stable','snapshots'):
 for r in matrix[group]:
  vid=r['id'];mc=r['mc'];l=r['loader']
  if r['status']!='archive_validated_runtime_not_tested':
   a=next(x for x in legacy if x['id']==vid and mc in x['games'])
   assert not a['language_resources'] and not a['class_string_indicators']
   assert hashlib.sha512((P/'upstream/backports'/f'{vid}.jar').read_bytes()).hexdigest()==a['sha512']
   r.update(status='no_language_resources_in_audited_upstream',reason='All 12 listed alternative releases were checked; no language resources or matching RSO search-key/literal indicators found. No empty add-on generated.')
   counts[(group,'no_lang')]+=1
   continue
  a=load(P/'upstream/backports'/f'{vid}.json')
  assert mc in a['game_versions'] and l in a['loaders']
  assert hashlib.sha512((P/'upstream/backports'/f'{vid}.jar').read_bytes()).hexdigest()==a['sha512']
  assert 'Permission is hereby granted' in a['license']
  src=a['languages']['en_us'];old=a['languages']
  g=load(P/'upstream/game-metadata'/f'{mc}.json') if mc!='26.4' else {'locales':load(P/'minecraft-locales-26.4.json')}
  expected={}
  for loc in sorted(set(g['locales'])-{'en_us'}-excluded):
   missing=set(src)-set(old.get(loc,{}))
   for k in missing:
    if src[k]==modern.get(k):v=full.get(loc,{}).get(k)
    elif k in variants and src[k]==variants[k]['english']:v=variants[k]['translations'].get(loc)
    else:v=None
    assert isinstance(v,str) and v.strip() and fmt(v)==fmt(src[k]),(mc,l,loc,k)
    expected.setdefault(loc,{})[k]=v
  f=P/'build-preview'/r['output']
  assert f.name not in files;files.add(f.name)
  assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
  with zipfile.ZipFile(f) as z:
   assert z.testzip() is None
   actual={Path(n).stem:json.loads(z.read(n)) for n in z.namelist() if re.fullmatch(r'assets/reeses-sodium-options/lang/[^/]+\.json',n)}
   assert actual==expected,(mc,l,'dictionary mismatch')
   assert 'LICENSE' in z.namelist() and 'pack.mcmeta' in z.namelist()
   if l=='neoforge':
    m=tomllib.loads(z.read('META-INF/neoforge.mods.toml').decode())
    assert m['mods'][0]['modId']=='reeses_sodium_options_localization'
    assert 'rtv20/rsolocalization/Localization.class' in z.namelist()
   else:
    m=json.loads(z.read('fabric.mod.json'))
    assert m['id']=='reeses-sodium-options-localization' and m['depends']['minecraft']==('=26.4-rc.2' if mc=='26.4-rc-2' else '='+mc)
   n=sum(map(len,actual.values()));assert n==r.get('entries',12246)
  r['unfilled_entries_excluding_six_review_codes']=0
  r['missing_by_key']={}
  counts[(group,l)]+=1;total+=n
assert len(files)==66 and counts[('stable','no_lang')]==3 and counts[('snapshots','no_lang')]==7
assert sum(counts[('stable',l)] for l in ('fabric','neoforge','quilt'))==65
assert counts[('snapshots','fabric')]==1
matrix.update(archive_validated=65,runtime_validated=0,pending_stable=0,without_language_resources=3,archive_complete_except_review_codes=65,archive_partial_historical_keys=0,missing_historical_entries_across_combinations=0,snapshot_archive_validated=1,snapshot_without_language_resources=7,pending_snapshots=0,total_preview_jars=66,total_entries_across_jars=total)
matrix['note']='All 76 inventoried combinations assessed. 66 local preview JARs archive-validated; ten combinations have no upstream language resources in audited releases, no empty JAR. Six linguistic review dictionaries excluded; no runtime validation or public distribution.'
dump(P/'build-matrix.json',matrix)
r=P/'README.md';s=r.read_text(encoding='utf-8-sig').split('## Completed historical variants and snapshot audit')[0]
s+="""
## Completed historical variants and snapshot audit
All 76 inventoried combinations have been assessed. 65 stable JARs and one Fabric 26.4-rc-2 JAR are generated and archive-validated. The three historical English strings now have 138 locale variants each (including exact older upstream translations where present); the seven partial stable archives have been rebuilt without gaps in the selected languages. All 12 published alternatives matching the ten remaining stable/snapshot combinations were inspected, with no language files or matching RSO search-key/literal indicators; no empty JARs were generated. This does not exclude other possible hardcoded UI strings or future changes. The six separate experimental review dictionaries are still excluded, all AI-authored translations remain subject to linguistic review, and all JARs await in-game testing. No public release upload has been made. The snapshot uses the exact upstream Minecraft dependency predicate =26.4-rc.2. Build sources, variant provenance and SHA-256 values are included in this repository.
"""
r.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += sorted(P.glob('historical-variants-*.tsv'))+[P/'historical-variants.json',P/'prepare_historical_variants.py',P/'patch_historical_builds.py',P/'audit_legacy_alternatives.py',P/'legacy-alternatives-audit.json',P/'verify_complete_build_matrix.py']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('VERIFIED',len(files),'JARS',dict(counts),'TOTAL ENTRIES',total,flush=True)
