from pathlib import Path
import json,zipfile,hashlib,urllib.request,re,os,subprocess,tomllib,collections,xml.etree.ElementTree as ET,concurrent.futures,sys
P=Path(__file__).resolve().parent
cache=Path.home()/'.gradle/caches'
mcache=cache/'neoformruntime/artifacts'
modules=cache/'modules-2/files-2.1'
out=P/'build-preview';out.mkdir(exist_ok=True)
gcache=P/'upstream/game-metadata';gcache.mkdir(exist_ok=True)
matrix=json.loads((P/'build-matrix.json').read_text(encoding='utf-8'))
audit={x['id']:x for x in json.loads((P/'backport-audit.json').read_text(encoding='utf-8'))}
en=json.loads((P/'source-en_us.json').read_text(encoding='utf-8'))
official=json.loads((P/'upstream/fabric-languages.json').read_text(encoding='utf-8'))
progress=json.loads((P/'translation-progress.json').read_text(encoding='utf-8'))
excluded=set(progress['remaining'])
full={loc:dict(v) for loc,v in official.items() if loc not in excluded}
for f in (P/'assets/reeses-sodium-options/lang').glob('*.json'):
 assert f.stem not in excluded
 full.setdefault(f.stem,{}).update(json.loads(f.read_text(encoding='utf-8')))
full.pop('en_us',None)
historical=json.loads((P/'historical-translations.json').read_text(encoding='utf-8'))
for key,item in historical.items():
 assert en[key]==item['english']
 for loc,v in item['translations'].items():full.setdefault(loc,{})[key]=v
variants=json.loads((P/'historical-variants.json').read_text(encoding='utf-8'))
def fmt(s):return sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
def fetch(url,sha=None):
 b=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'RTV20/compatibility-audit'}),timeout=45).read()
 if sha:assert hashlib.sha1(b).hexdigest()==sha,url
 return b
manifest=json.loads(fetch('https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'))
versions={v['id']:v for v in manifest['versions']}
def get_game(mc):
 if (gcache/(mc+'.json')).exists():
  verified=json.loads((gcache/(mc+'.json')).read_text(encoding='utf-8'));assert verified['minecraft']==mc;return verified
 v=versions[mc]
 path=mcache/f'minecraft_{mc}_version_manifest.json'
 raw=path.read_bytes() if path.exists() else b''
 if hashlib.sha1(raw).hexdigest()!=v['sha1']:raw=fetch(v['url'],v['sha1'])
 meta=json.loads(raw)
 client=meta['downloads']['client']
 f=mcache/f'minecraft_{mc}_client.jar'
 if f.exists():
  raw=f.read_bytes()
  assert hashlib.sha1(raw).hexdigest()==client['sha1'],mc
 else:
  # Older versions are fetched from the official client URL only if needed.
  raw=fetch(client['url'],client['sha1'])
 import io
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  info=json.loads(z.read('version.json'))
 assert info['id']==mc,(mc,info['id'])
 idx=json.loads(fetch(meta['assetIndex']['url'],meta['assetIndex']['sha1']))['objects']
 locales={'en_us'}|{Path(k).stem for k in idx if re.fullmatch(r'minecraft/lang/[^/]+\.json',k)}
 if 'pack.mcmeta' in idx:
  h=idx['pack.mcmeta']['hash'];pk=json.loads(fetch('https://resources.download.minecraft.net/'+h[:2]+'/'+h,h))
  if 'language' in pk:locales=set(pk['language'])|{'en_us'}
 assert len(locales)>50,(mc,len(locales))
 result={'minecraft':mc,'client_sha1':client['sha1'],'asset_index_sha1':meta['assetIndex']['sha1'],'java':meta.get('javaVersion',{}).get('majorVersion',8),'pack_version':info['pack_version'],'locales':sorted(locales)}
 (gcache/(mc+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 return result
def find_game(mc):
 try:return mc,get_game(mc),None
 except Exception as e:return mc,None,repr(e)
# Use verified official game metadata from the local cache when available.
chosen=sorted({r['mc'] for r in matrix['stable'] if r['status']!='archive_validated_runtime_not_tested' and 'error' not in audit[r['id']]},key=lambda x:tuple(map(int,x.split('.'))),reverse=True)
if len(sys.argv)>1:chosen=sys.argv[1:]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 games={mc:(g,err) for mc,g,err in pool.map(find_game,chosen)}
for mc,(g,e) in games.items():print('GAME',mc,g and g['pack_version'],g and len(g['locales']),e or '',flush=True)
nf_versions={'26.3':'26.3.0.118','26.2':'26.2.0.95','26.1.2':'26.1.2.130','26.1.1':'26.1.1.15-beta','26.1':'26.1.0.19-beta','1.21.11':'21.11.48','1.21.10':'21.10.64','1.21.9':'21.9.16-beta','1.21.8':'21.8.57','1.21.7':'21.7.25-beta','1.21.6':'21.6.20-beta','1.21.5':'21.5.101','1.21.4':'21.4.161','1.21.3':'21.3.100','1.21.2':'21.2.1-beta','1.21.1':'21.1.248','1.21':'21.0.167'}
def pom(group,artifact,version):
 p=list((modules/group/artifact/version).rglob('*.pom'));assert p,(group,artifact,version)
 return ET.fromstring(p[0].read_bytes())
ns={'m':'http://maven.apache.org/POM/4.0.0'}
def deps(root):
 return [{c.tag.split('}')[-1]:c.text for c in node} for node in root.findall('m:dependencies/m:dependency',ns)]
def onejar(group,artifact,version,classifier=''):
 p=list((modules/group/artifact/version).rglob(artifact+'-'+version+('-'+classifier if classifier else '')+'.jar'));assert len(p)==1,(group,artifact,version,classifier,p)
 return p[0]
def compile_nf(mc,java):
 nf=nf_versions[mc]
 dep=next(d for d in deps(pom('net.neoforged','neoforge',nf)) if d['groupId']=='net.neoforged.fancymodloader' and d['artifactId']=='loader')
 lv=dep['version']; jars=[onejar(dep['groupId'],'loader',lv)]
 merge=next(d for d in deps(pom(dep['groupId'],'loader',lv)) if d['artifactId']=='mergetool' and d.get('classifier')=='api')
 jars.append(onejar(merge['groupId'],merge['artifactId'],merge['version'],'api'))
 root=out/'nf-compile'/mc;root.mkdir(parents=True,exist_ok=True)
 src=root/'Localization.java'
 src.write_text('package rtv20.rsolocalization;\nimport net.neoforged.fml.common.Mod;\nimport net.neoforged.api.distmarker.Dist;\n@Mod(value="reeses_sodium_options_localization",dist=Dist.CLIENT)\npublic final class Localization { public Localization() {} }\n',encoding='utf-8')
 javac=Path(r'C:\Program Files\Java\jdk-25.0.3\bin\javac.exe')
 subprocess.run([str(javac),'-Werror','-proc:none','--release',str(java),'-cp',os.pathsep.join(map(str,jars)),'-d',str(root),str(src)],check=True,capture_output=True)
 b=(root/'rtv20/rsolocalization/Localization.class').read_bytes()
 assert b[:4]==b'\xca\xfe\xba\xbe'
 return b,nf,lv
repo='https://github.com/romaintv20-stee-land-More/reeses-sodium-options-localization'
version='1.0.0-beta.1'
name="Reese's Sodium Options Localization"
def build(r):
 mc,l,vid=r['mc'],r['loader'],r['id']
 g,err=games[mc]
 assert g,err
 a=audit[vid];assert 'error' not in a,a
 data=json.loads((P/'upstream/backports'/f'{vid}.json').read_text(encoding='utf-8'))
 assert mc in data['game_versions'] and l in data['loaders']
 jar=P/'upstream/backports'/f'{vid}.jar';assert hashlib.sha512(jar.read_bytes()).hexdigest()==data['sha512']
 old=data['languages'];src=old['en_us']
 match={k for k,v in src.items() if en.get(k)==v}
 entries={};filled=0;unfilled=0;missing_by_key=collections.Counter()
 for loc in sorted(set(g['locales'])-{'en_us'}-excluded):
  base=old.get(loc,{})
  valid={k:full.get(loc,{}).get(k) for k in sorted(match-set(base))}
  for k,v in src.items():
   if k not in base and k in variants and variants[k]['english']==v:
    candidate=variants[k]['translations'].get(loc)
    if candidate is not None:valid[k]=candidate
  valid={k:v for k,v in valid.items() if isinstance(v,str) and v.strip() and fmt(v)==fmt(src[k])}
  assert not set(valid)&set(base)
  missing=set(src)-set(base)-set(valid);unfilled+=len(missing);missing_by_key.update(missing)
  if valid:
   entries[f'assets/reeses-sodium-options/lang/{loc}.json']=json.dumps(valid,ensure_ascii=False,indent=2).encode('utf-8')+b'\n'
   filled+=len(valid)
 if not entries:raise ValueError('No additional matching translations')
 numlang=len(entries)
 # Minecraft pack metadata uses modern min/max only when the game reports major/minor.
 pack=g['pack_version']
 resource=pack.get('resource') if isinstance(pack,dict) else pack
 pm={'description':name+' - experimental preview'}
 if resource is not None:pm['pack_format']=resource
 else:
  pv=[pack['resource_major'],pack['resource_minor']]
  pm.update({'min_format':pv,'max_format':pv})
 entries.update({'LICENSE':(P/'LICENSE').read_bytes(),'LICENSE-upstream.txt':data['license'].encode('utf-8'),'pack.mcmeta':json.dumps({'pack':pm},indent=2).encode()})
 info={'upstream_sha512':data['sha512'],'source_keys':len(src),'exact_source_matches':len(match),'language_files':numlang,'entries':filled,'unfilled_entries_excluding_six_review_codes':unfilled,'missing_by_key':dict(missing_by_key),'game_locale_count':len(g['locales']),'review_codes_excluded':sorted(set(g['locales'])&excluded)}
 if l in ('fabric','quilt'):
  upstream=json.loads(data['metadata']['fabric.mod.json'])
  # Quilt officially lists this upstream artifact; its Fabric compatibility remains to be runtime tested.
  assert upstream['id']=='reeses-sodium-options' and upstream.get('license')=='MIT'
  mod={'schemaVersion':1,'id':'reeses-sodium-options-localization','version':version,'name':name,'description':'AI-assisted translation preview; incomplete keys use upstream English fallback.','environment':'client','license':'MIT','authors':['Romain Collonge'],'contact':{'sources':repo},'depends':{'minecraft':upstream['depends']['minecraft'] if mc=='26.4-rc-2' else '='+mc,'java':'>='+str(g['java']),upstream['id']:'='+upstream['version']}}
  if mc=='1.16.5':
   mod['depends']['fabric']='>=0.42.0'
   info['additional_required_dependency']='Fabric API >=0.42.0 (1.16.5 resource loader)'
  entries['fabric.mod.json']=json.dumps(mod,indent=2).encode()
  info['upstream_mod_version']=upstream['version']
  info['quilt_uses_fabric_metadata']=l=='quilt'
 else:
  upstream=tomllib.loads(data['metadata']['META-INF/neoforge.mods.toml'])
  u=upstream['mods'][0];uid=u['modId'];uv=u['version']
  assert uid=='reeses_sodium_options' and upstream['license']=='MIT'
  cls,nf,lv=compile_nf(mc,g['java'])
  modid='reeses_sodium_options_localization'
  toml=f'''modLoader="javafml"
loaderVersion="*"
license="MIT"
[[mods]]
modId="{modid}"
version="{version}"
displayName="{name}"
description="AI-assisted translation preview; incomplete keys use upstream English fallback."
authors="Romain Collonge"
[[dependencies.{modid}]]
modId="minecraft"
type="required"
versionRange="[{mc}]"
ordering="NONE"
side="CLIENT"
[[dependencies.{modid}]]
modId="{uid}"
type="required"
versionRange="[{uv}]"
ordering="AFTER"
side="CLIENT"
'''
  entries.update({'META-INF/neoforge.mods.toml':toml.encode(),'rtv20/rsolocalization/Localization.class':cls,'META-INF/MANIFEST.MF':b'Manifest-Version: 1.0\r\n\r\n'})
  info.update({'upstream_mod_version':uv,'neoforge_compile_version':nf,'fml_compile_version':lv})
 f=out/f'reeses-sodium-options-localization-{version}-mc{mc}-{l}.jar'
 with zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for k,v in sorted(entries.items()):
   i=zipfile.ZipInfo(k,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
 with zipfile.ZipFile(f) as z:
  assert z.testzip() is None and set(z.namelist())==set(entries)
  assert all(z.read(k)==v for k,v in entries.items())
 return {**info,'status':'archive_validated_runtime_not_tested','output':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'size':f.stat().st_size}
for r in matrix['stable']+matrix['snapshots']:
 if r['mc'] not in games:continue
 try:
  r.update(build(r));r.pop('error',None)
  print('BUILT',r['mc'],r['loader'],r['entries'],'MISSING',r['unfilled_entries_excluding_six_review_codes'],flush=True)
 except Exception as e:
  msg=repr(e)
  if isinstance(e,subprocess.CalledProcessError):msg+=e.stderr.decode(errors='replace')[-1500:]
  r.update(status='build_blocked',error=msg)
  print('BLOCKED',r['mc'],r['loader'],msg,flush=True)
matrix['archive_validated']=sum(r['status']=='archive_validated_runtime_not_tested' for r in matrix['stable'])
matrix['pending_stable']=len(matrix['stable'])-matrix['archive_validated']
(P/'build-matrix.json').write_text(json.dumps(matrix,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('TOTAL',matrix['archive_validated'],'PENDING',matrix['pending_stable'],flush=True)
