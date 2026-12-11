from pathlib import Path
import json,zipfile,hashlib,subprocess,re,collections,os
P=Path(__file__).resolve().parent
out=P/'build-preview';out.mkdir(exist_ok=True)
en=json.loads((P/'source-en_us.json').read_text(encoding='utf-8-sig'))
official=json.loads((P/'upstream/fabric-languages.json').read_text(encoding='utf-8-sig'))
targets=json.loads((P/'targets.json').read_text())
progress=json.loads((P/'translation-progress.json').read_text())
assert progress['completed_including_english']==139
excluded=set(progress['remaining'])
assert len(excluded)==6
assert official==json.loads((P/'upstream/neoforge-languages.json').read_text(encoding='utf-8-sig'))
def fmt(s):return sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
assets={}
for f in sorted((P/'assets/reeses-sodium-options/lang').glob('*.json')):
 loc=f.stem
 assert loc not in excluded
 data=json.loads(f.read_text(encoding='utf-8-sig'))
 assert not set(data)&set(official.get(loc,{})),loc
 assert set(data)|set(official.get(loc,{}))==set(en),loc
 for k,v in data.items():assert v.strip() and fmt(v)==fmt(en[k]),(loc,k)
 assets[f.relative_to(P).as_posix()]=f.read_bytes()
assert sum(len(json.loads(v)) for v in assets.values())==12246
for t in targets:
 b=(P/'upstream'/t['filename']).read_bytes()
 assert hashlib.sha512(b).hexdigest()==t['sha512']
# Resource pack format from verified game metadata.
pack=json.loads((P/'../three-addon-update-dec11/minecraft-26.4-internal-version.json').read_text())['pack_version']
assert (pack['resource_major'],pack['resource_minor'])==(104,0)
common={**assets,'LICENSE':(P/'LICENSE').read_bytes(),'pack.mcmeta':json.dumps({'pack':{'description':"Reese's Sodium Options Localization - experimental preview",'min_format':[104,0],'max_format':[104,0]}},indent=2).encode()}
version='1.0.0-beta.1'
repo='https://github.com/romaintv20-stee-land-More/reeses-sodium-options-localization'
fabric={'schemaVersion':1,'id':'reeses-sodium-options-localization','version':version,'name':"Reese's Sodium Options Localization",'description':'Missing translation entries for Reese\'s Sodium Options. AI-assisted experimental preview. Six complete review drafts are excluded.','environment':'client','license':'MIT','authors':['Romain Collonge'],'contact':{'sources':repo,'issues':repo+'/issues'},'depends':{'minecraft':'=26.4','java':'>=25','reeses-sodium-options':'=2.2.9+mc26.4'}}
def package(loader,extra):
 f=out/f'reeses-sodium-options-localization-{version}-mc26.4-{loader}.jar'
 entries={**common,**extra}
 with zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for k,v in sorted(entries.items()):
   info=zipfile.ZipInfo(k,(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(info,v)
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None
  assert set(z.namelist())==set(entries)
  assert all(z.read(k)==v for k,v in entries.items())
 return {'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'size':f.stat().st_size,'language_files':len(assets),'entries':12246,'status':'archive_validated_runtime_not_tested'}
result={'minecraft':'26.4','upstream':'2.2.9','excluded_review_locales':sorted(excluded),'files':[]}
result['files'].append(package('fabric',{'fabric.mod.json':json.dumps(fabric,indent=2).encode()}))
(out/'build-report.json').write_text(json.dumps(result,indent=2))
# Build our own minimal NeoForge entrypoint against the exact cached FML dependency.
root=Path.home()/'.gradle/caches/modules-2/files-2.1/net.neoforged.fancymodloader/loader/13.0.0'
jars=[f for f in root.rglob('*.jar') if not any(x in f.name for x in ('sources','javadoc'))]
assert len(jars)==1,jars
distjars=list((Path.home()/'.gradle/caches/modules-2/files-2.1/net.neoforged/mergetool/2.0.0').rglob('*-api.jar'))
assert len(distjars)==1,distjars
src=out/'src/Localization.java';src.parent.mkdir(exist_ok=True)
src.write_text('package rtv20.rsolocalization;\nimport net.neoforged.fml.common.Mod;\nimport net.neoforged.api.distmarker.Dist;\n@Mod(value="reeses_sodium_options_localization",dist=Dist.CLIENT)\npublic final class Localization { public Localization() {} }\n',encoding='utf-8')
classes=out/'classes';classes.mkdir(exist_ok=True)
javac=Path(r'C:\Program Files\Java\jdk-25.0.3\bin\javac.exe')
subprocess.run([str(javac),'-Werror','-proc:none','--release','25','-cp',os.pathsep.join(map(str,jars+distjars)),'-d',str(classes),str(src)],check=True)
cls=classes/'rtv20/rsolocalization/Localization.class'
assert cls.read_bytes()[:4]==b'\xca\xfe\xba\xbe'
toml="""modLoader="javafml"
loaderVersion="*"
license="MIT"
[[mods]]
modId="reeses_sodium_options_localization"
version="1.0.0-beta.1"
displayName="Reese's Sodium Options Localization"
description="AI-assisted experimental translation preview. Six review dictionaries excluded."
authors="Romain Collonge"
[[dependencies.reeses_sodium_options_localization]]
modId="minecraft"
type="required"
versionRange="[26.4]"
ordering="NONE"
side="CLIENT"
[[dependencies.reeses_sodium_options_localization]]
modId="reeses_sodium_options"
type="required"
versionRange="[2.2.9+mc26.4]"
ordering="AFTER"
side="CLIENT"
"""
result['files'].append(package('neoforge',{'META-INF/neoforge.mods.toml':toml.encode(),'rtv20/rsolocalization/Localization.class':cls.read_bytes(),'META-INF/MANIFEST.MF':b'Manifest-Version: 1.0\r\n\r\n'}))
(out/'build-report.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
