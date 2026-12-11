from pathlib import Path
import json,urllib.request,hashlib,zipfile,io,concurrent.futures,re
P=Path(__file__).resolve().parent
cache=P/'upstream/backports'
def fetch(u):
 return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'RTV20/compatibility-audit'}),timeout=30).read()
versions=json.loads(fetch('https://api.modrinth.com/v2/project/reeses-sodium-options/version'))
games={'1.17','1.18','1.18.1','1.19.3-pre1','1.19.3-pre2','22w42a','22w43a','22w44a','22w45a','22w46a'}
selected=[v for v in versions if games.intersection(v['game_versions']) and 'fabric' in v['loaders']]
def audit(v):
 try:
  f=next((x for x in v['files'] if x['primary']),v['files'][0])
  dst=cache/(v['id']+'.jar')
  b=dst.read_bytes() if dst.exists() else fetch(f['url'])
  assert hashlib.sha512(b).hexdigest()==f['hashes']['sha512']
  if not dst.exists():dst.write_bytes(b)
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   assert z.testzip() is None
   langs=[n for n in z.namelist() if '/lang/' in n]
   license_text=next(z.read(n).decode('utf-8-sig') for n in z.namelist() if re.fullmatch(r'(?:META-INF/)?LICENSE[^/]*',n,re.I))
   assert 'Permission is hereby granted' in license_text and 'THE SOFTWARE IS PROVIDED' in license_text
   meta=json.loads(z.read('fabric.mod.json'))
   classes=[n for n in z.namelist() if n.endswith('.class')]
   # Report search literals and candidate translation keys, not decompile or alter the original.
   literals=[]
   for n in classes:
    raw=z.read(n)
    matches=[m.decode('ascii') for m in set(re.findall(rb'rso\.[a-zA-Z0-9_.-]+',raw))]
    if b'Search options' in raw:matches.append('literal: Search options')
    if matches:literals.append({'class':n,'matches':sorted(matches)})
   return {'id':v['id'],'version':meta['version'],'games':sorted(games.intersection(v['game_versions'])),'sha512':f['hashes']['sha512'],'language_resources':langs,'class_string_indicators':literals,'license':'MIT','minecraft_requirement':meta.get('depends',{}).get('minecraft')}
 except Exception as e:return {'id':v['id'],'error':repr(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(audit,selected))
(P/'legacy-alternatives-audit.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
for r in results:print(r['id'],r.get('version'),len(r.get('language_resources',[])),r.get('class_string_indicators'),r.get('error',''),flush=True)
print('TOTAL',len(results),'WITH LANGUAGE FILES',sum(bool(r.get('language_resources')) for r in results))
