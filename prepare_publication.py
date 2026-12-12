from pathlib import Path
import json,hashlib,zipfile,shutil,csv,collections,struct,tomllib
P=Path(__file__).resolve().parent
D=P/'publication-1.0.0-beta.1'
D.mkdir(exist_ok=True)
for sub in ('curseforge','nexus','changelogs'):(D/sub).mkdir(exist_ok=True)
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def write(name,s):(D/name).write_text(s.strip()+'\n',encoding='utf-8')
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
M=load(P/'build-matrix.json')
assert len(M['publication_candidates'])==64 and M['runtime_validated']==64 and M['runtime_blocked']==2 and M['runtime_pending']==0
qa={}
for f in P.glob('qa-report-*.json'):
 for r in load(f)['results']:
  if r['status']=='translation_and_gui_pass':
   k=(r['mc'],r['loader']);assert k not in qa,k
   qa[k]=r
assert len(qa)==64
repo='https://github.com/romaintv20-stee-land-More/reeses-sodium-options-localization'
original='https://github.com/FlashyReese/reeses-sodium-options'
cf='https://www.curseforge.com/minecraft/mc-mods/'
base_rel=[{'name':"Reese's Sodium Options",'slug':'reeses-sodium-options','project_id':511319,'type':'requiredDependency','url':cf+'reeses-sodium-options'},{'name':'Sodium','slug':'sodium','project_id':394468,'type':'requiredDependency','url':cf+'sodium'}]
api_rel={'name':'Fabric API','slug':'fabric-api','project_id':306612,'type':'requiredDependency','url':cf+'fabric-api'}
rows=[]
for c in M['publication_candidates']:
 k=(c['mc'],c['loader']);r=qa[k]
 row=next(x for x in M['stable']+M['snapshots'] if (x['mc'],x['loader'])==k)
 src=P/'build-preview'/c['output']
 assert hashfile(src)==c['sha256']==r['addon_sha256']==row['runtime_qa']['addon_sha256']
 assert all(r['markers'][x] for x in ('language','translations','screen_open','rendered','sweep')) and not r['markers']['error']
 upstream=load(P/'upstream/backports'/f"{row['id']}.json")
 deps=list(base_rel)
 with zipfile.ZipFile(src) as z:
  assert z.testzip() is None and 'LICENSE' in z.namelist()
  if c['loader']=='neoforge':
   m=tomllib.loads(z.read('META-INF/neoforge.mods.toml').decode())
   v=m['mods'][0]['version']
   jar_meta=m['dependencies']['reeses_sodium_options_localization']
  else:
   m=json.loads(z.read('fabric.mod.json'));v=m['version'];jar_meta=m['depends']
  assert v=='1.0.0-beta.1',v
  if c['mc']=='1.16.5':
   assert jar_meta['fabric']=='>=0.42.0';deps.append(api_rel)
  assert all(not name.endswith('.jar') for name in z.namelist())
  assert not any(name.startswith('rtv20/rsoqa') for name in z.namelist())
  assert sum(1 for name in z.namelist() if name.startswith('assets/reeses-sodium-options/lang/') and name.endswith('.json'))==row.get('language_files',138)
 cfjar=D/'curseforge'/src.name;shutil.copy2(src,cfjar)
 assert hashfile(cfjar)==c['sha256']
 nz=D/'nexus'/(src.stem+'.zip')
 with zipfile.ZipFile(nz,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  z.write(src,arcname=src.name)
 with zipfile.ZipFile(nz) as z:
  assert z.testzip() is None and z.namelist()==[src.name]
  assert hashlib.sha256(z.read(src.name)).hexdigest()==c['sha256']
 name=f"RSO Localization - {c['mc']} - {c['loader'].capitalize()}"
 assert len(name)<=50
 n=row['runtime_qa']['language_values_checked'];locales=row['runtime_qa']['locale_dictionaries_checked']
 sodium=r['sodium']['version']
 extra=' Fabric API 0.42.0+1.16 (or compatible newer 1.16.5 build) is required.' if c['mc']=='1.16.5' else ''
 note=''
 if c['mc']=='1.21.4' and c['loader']=='neoforge':note=' OpenGL diagnostic messages were recorded; independent visual verification is pending.'
 if c['mc']=='1.21.2' and c['loader']=='neoforge':note=' Requires the tested beta versions of the upstream mods.'
 if c['mc'] in ('26.1','26.1.1') and c['loader']=='fabric':note=' Uses RSO 2.2.0; newer RSO requires a Sodium version not available for this game.'
 log=f"Initial localization beta for Minecraft {c['mc']} ({c['loader'].capitalize()}). Fills missing translations without intentionally overriding official entries. Tested with Reese's Sodium Options {c['upstream_mod_version']} and Sodium {sodium}.{extra} Loaded {locales} locale dictionaries and checked {n} merged language values in the live client; the German options screen rendered for 60 frames. AI-generated translations; native-speaker review pending.{note}"
 write('changelogs/'+src.stem+'.txt',log)
 rows.append({**c,'version':v,'tested_sodium':sodium,'tested_sodium_sha512':r['sodium']['sha512'],'upstream_sha512':row.get('upstream_sha512',r['upstream_sha512']),'upstream_version_id':row['id'],'upstream_version_url':'https://modrinth.com/mod/reeses-sodium-options/version/'+row['id'],'source_keys':len(upstream['languages']['en_us']),'locale_dictionaries':locales,'language_values_checked':n,'jar_metadata_dependencies':jar_meta,'curseforge_file':cfjar.relative_to(D).as_posix(),'curseforge_display_name':name,'curseforge_release_type':'beta','curseforge_game_versions':[c['mc']],'curseforge_loaders':[c['loader'].capitalize()],'curseforge_environment':'Client','curseforge_relations':deps,'nexus_archive':nz.relative_to(D).as_posix(),'nexus_sha256':hashfile(nz),'nexus_display_name':name,'nexus_file_category':'Optional' if c['mc']=='26.4-rc-2' else 'Main','platform_changelog':log,'curseforge_status':'not_uploaded','nexus_status':'not_uploaded','platform_exact_dependency_availability':'not yet checked for this specific combination','cf_game_tag_availability':'verify before upload'})
assert len({r['output'] for r in rows})==64 and len({r['nexus_display_name'] for r in rows})==64
assert collections.Counter(r['loader'] for r in rows)=={'fabric':34,'neoforge':16,'quilt':14}
assert sum(len(r['curseforge_relations']) for r in rows)==129
assert sum(r['language_values_checked'] for r in rows)==204903
for size in (400,800):
 b=(D/f'logo-{size}.png').read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==(size,size)
desc="""# Reese's Sodium Options Localization

An independent client-side translation add-on for Reese's Sodium Options. It fills missing language entries while keeping existing translations supplied by the original mod. Select your language in Minecraft's language menu; no separate in-game configuration is required.

## Features
- Up to 138 completed non-English locale dictionaries for the Minecraft 26.4 build, alongside the original English baseline.
- 12,246 additional language entries for the 26.4 version of RSO. Older versions receive only the keys relevant to the installed original mod and supported Minecraft languages.
- Separate files for 64 tested Minecraft/loader combinations, including Fabric, NeoForge and Quilt. Not every Minecraft version in the range is supported.
- No intentional replacement of upstream translations and no bundled copies of Sodium or Reese's Sodium Options.
- Lightweight client-side language resources; NeoForge uses a minimal mod entrypoint.

## Installation
1. Install the correct mod loader and Minecraft version.
2. Install the matching Sodium and Reese's Sodium Options versions listed in the individual file changelog or compatibility table.
3. For Minecraft 1.16.5, also install compatible Fabric API (tested with 0.42.0+1.16).
4. Place the matching localization JAR in the mods directory. For ZIP downloads, extract the single JAR first.
5. Launch Minecraft, select your language, and open the Sodium video settings.

## Compatibility and status
Initial public beta candidate: 1.0.0-beta.1. The source and runtime reports are available on GitHub. All 64 listed candidates passed a client language-loading test and a 60-frame settings-screen render in German. The cumulative live test total is 204,903 merged language-value comparisons; this is a technical check, not a measure of translation quality. Older Minecraft versions use different language sets. Some original mod versions provide only one or three translatable strings. NeoForge 1.21 and 1.21.9 are not offered because no matching Sodium dependency was found in the audited version listing. Versions with no upstream language resources are not included. The 1.21.4 NeoForge test logged OpenGL diagnostics; further visual verification is pending. Original minimum Java runtimes have not all been tested.

## Translation transparency
The majority of the new translations were generated using ChatGPT, with deterministic assembly, validation and regional adaptations. Native-speaker review is pending. Six experimental dictionaries (Gothic, Nahuatl, Popoloca, Quenya, Tzotzil and Viossa) are not packaged. Missing entries may fall back to upstream English. Please report mistranslations with the Minecraft version, mod loader, language code and the relevant text. AI-generated content is disclosed rather than presented as professionally reviewed translation.

## Credits and license
Reese's Sodium Options by FlashyReese, copyright (c) 2021 FlashyReese, MIT License. This independent add-on preserves the original license and credits, and distributes its localization source under MIT. The original mod and Sodium remain separate required downloads. This is not an official project or an endorsement by the original authors.

Original mod: """+original+"""
\nOriginal download: """+cf+"""reeses-sodium-options
\nSodium: """+cf+"""sodium
\nSource, compatibility and issue tracker: """+repo+"""/tree/qa-complete-validated
\nIssues: """+repo+"""/issues
"""
write('description-en.md',desc)
write('summary-en.txt',"Adds missing languages to Reese's Sodium Options while preserving its existing translations. Fabric, NeoForge and Quilt; AI-generated translation beta.")
write('description-fr.md',"""# Reese's Sodium Options Localization

Addon de traduction indépendant, côté client, qui complète les clés manquantes de Reese's Sodium Options sans écraser volontairement ses traductions existantes.

La version 26.4 contient 138 dictionnaires non anglophones intégrés (12 246 entrées supplémentaires). Les 64 combinaisons Minecraft/loader testées couvrent Fabric, NeoForge et Quilt, selon les fichiers disponibles. Les anciennes versions n'ont pas toutes les mêmes langues ni les mêmes clés.

Installation : installe les versions compatibles de Sodium et Reese's Sodium Options indiquées dans le changelog du fichier, puis place le JAR de traduction dans le dossier mods. Pour la 1.16.5, Fabric API est également obligatoire. Pour les téléchargements ZIP, extrais le JAR avant installation.

Les traductions sont majoritairement générées par ChatGPT ; elles n'ont pas reçu de relecture linguistique native complète. Six dictionnaires expérimentaux sont exclus. Les 204 903 comparaisons de valeurs et les tests de rendu en allemand attestent du chargement technique, pas de la qualité linguistique. Les deux combinaisons NeoForge 1.21 et 1.21.9 ne sont pas proposées. Les diagnostics OpenGL de la 1.21.4 NeoForge restent documentés. Les versions minimales de Java n'ont pas toutes été testées.

Crédits : FlashyReese, Reese's Sodium Options, copyright (c) 2021 FlashyReese, licence MIT. Projet indépendant et non officiel, sans distribution du mod original ni de Sodium. Sources et signalement des erreurs : """+repo)
write('changelog-en.txt',"""1.0.0-beta.1 - Initial localization beta

- Added 12,246 missing entries for Minecraft 26.4 across 138 non-English locale dictionaries.
- Adapted translations to the exact source keys and language sets of supported earlier versions.
- Preserved existing upstream translations, placeholders and license notices.
- Validated 64 exact mod/loader/game combinations through live language-loading and GUI tests.
- Corrected historical dependency compatibility for Fabric 26.1/26.1.1, NeoForge 1.21.2 and Fabric 1.16.5.
- Excluded six experimental language drafts and two dependency-blocked NeoForge combinations.

AI-generated translations; native review pending. See each file's changelog for the exact tested dependencies and version-specific caveats.""")
write('compatibility.md','# Tested compatibility\n\nUse the exact original mod and Sodium versions in this table. Availability on each distribution platform must be verified before upload.\n\n| Minecraft | Loader | Reese\'s Sodium Options | Sodium | Locales |\n|---|---|---|---|---:|\n'+'\n'.join(f"| {r['mc']} | {r['loader'].capitalize()} | {r['upstream_mod_version']} | {r['tested_sodium']} | {r['locale_dictionaries']} |" for r in rows)+'\n\nMinecraft 1.16.5 also requires Fabric API. NeoForge 1.21 and 1.21.9 are excluded. All files remain beta candidates.')
with (D/'compatibility.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Minecraft','Loader','RSO','Sodium','Locale dictionaries','File','SHA-256'])
 for r in rows:w.writerow([r['mc'],r['loader'],r['upstream_mod_version'],r['tested_sodium'],r['locale_dictionaries'],r['output'],r['sha256']])
manifest={'project_name':"Reese's Sodium Options Localization",'slug':'reeses-sodium-options-localization','version':'1.0.0-beta.1','license':'MIT','environment':'Client','category_suggestion':'Miscellaneous / Translations','publication_status':'staged locally; not submitted','source':repo,'credits':{'author':'FlashyReese','original':original,'license':'MIT'},'curseforge':{'class':'Mods','category':'Miscellaneous','logo':'logo-400.png','default_relations':base_rel,'file_specific_relation_1_16_5':api_rel,'summary':'summary-en.txt','description':'description-en.md','release_type':'Beta'},'nexus':{'game':'Minecraft','logo':'logo-800.png','description':'description-en.md','tag_required':'AI-Generated Content','additional_disclosure':'AI Media: ChatGPT-assisted page text and original logo generated by assistant-authored drawing script','permissions':'MIT license; verify matching platform permission selections before publishing','file_category':'Main; RC optional','requirements':[x['url'] for x in base_rel],'additional_1_16_5':api_rel['url']},'policy_sources':['https://support.curseforge.com/support/solutions/articles/9000199552','https://support.curseforge.com/support/solutions/articles/9000197242','https://help.nexusmods.com/article/180-ai-policy-changes-2026','https://help.nexusmods.com/article/28-file-submission-guidelines'],'blocked':['1.21 NeoForge','1.21.9 NeoForge'],'review_excluded':load(P/'translation-progress.json')['remaining'],'files':rows}
dump(D/'publication-manifest.json',manifest)
shutil.copy2(P/'LICENSE',D/'LICENSE')
write('UPLOAD-CHECKLIST.md',"""# Publication checklist

- Keep the tested 1.0.0-beta.1 file contents and exact SHA-256 values.
- Confirm the project is new and not an unrelated project with a similar name.
- Confirm title, English summary, description, MIT license, client environment and original logo crop before submission.
- CurseForge: default required relations to Reese's Sodium Options (511319) and Sodium (394468). Add Fabric API (306612) specifically to 1.16.5.
- Verify that each exact tested dependency is obtainable for each game/loader on CurseForge; do not imply the latest dependency is necessarily compatible. Check game/loader tags, including the RC, before selecting. If unavailable, hold the file rather than mislabeling.
- Nexus: use the AI-Generated Content tag, disclose AI-generated promotional/page assets (AI Media), credit and link the original MIT project. Check actual permissions and select settings consistent with the license; keep draft if the platform requires further authorization.
- Upload the 64 per-combination files only after checking selectors and platform requirements. Nexus ZIPs contain one exact JAR at root; CurseForge gets the direct JAR.
- Never include the two blocked NeoForge JARs, original upstream JARs, test probes, or six pending dictionaries.
- Keep a journal of submissions, approval and public download checks separately. A submitted file is not necessarily approved.
- No publication action is performed by this preparation script.""")
print('STAGED',len(rows),'CF JARS',len(list((D/'curseforge').glob('*.jar'))),'NEXUS ZIPS',len(list((D/'nexus').glob('*.zip'))),'COMPARISONS',sum(r['language_values_checked'] for r in rows),flush=True)
