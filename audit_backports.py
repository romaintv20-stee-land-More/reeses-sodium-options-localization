from pathlib import Path
import json,urllib.request,zipfile,hashlib,concurrent.futures,collections,re
P=Path(__file__).resolve().parent
cache=P/'upstream/backports';cache.mkdir(exist_ok=True)
matrix=json.loads((P/'build-matrix.json').read_text())
en=json.loads((P/'source-en_us.json').read_text())
def fetch(url):
 return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'RTV20/compatibility-audit'}),timeout=25).read()
def run(vid):
 try:
  m=json.loads(fetch('https://api.modrinth.com/v2/version/'+vid))
  f=next((x for x in m['files'] if x['primary']),m['files'][0])
  dst=cache/(vid+'.jar')
  if not dst.exists() or hashlib.sha512(dst.read_bytes()).hexdigest()!=f['hashes']['sha512']:
   b=fetch(f['url']);assert hashlib.sha512(b).hexdigest()==f['hashes']['sha512'];dst.write_bytes(b)
  with zipfile.ZipFile(dst) as z:
   assert z.testzip() is None
   langs={};lic=[]
   for n in z.namelist():
    if re.fullmatch(r'assets/reeses-sodium-options/lang/[^/]+\.json',n):langs[Path(n).stem]=json.loads(z.read(n))
    if re.fullmatch(r'(?:META-INF/)?LICENSE[^/]*',n,re.I):lic.append((n,z.read(n).decode('utf-8-sig')))
   src=langs['en_us']
   license_text=next((v for n,v in lic if 'Permission is hereby granted' in v and 'THE SOFTWARE IS PROVIDED' in v),None)
   assert license_text,'MIT license text missing'
   meta={n:z.read(n).decode() for n in ['fabric.mod.json','quilt.mod.json','META-INF/neoforge.mods.toml','META-INF/mods.toml'] if n in z.namelist()}
   data={'id':vid,'sha512':f['hashes']['sha512'],'filename':f['filename'],'game_versions':m['game_versions'],'loaders':m['loaders'],'license':license_text,'metadata':meta,'languages':langs,'keys':len(src),'exact_matches':sum(en.get(k)==v for k,v in src.items()),'unmatched':{k:v for k,v in src.items() if en.get(k)!=v}}
   (cache/(vid+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
   return {k:data[k] for k in ('id','keys','exact_matches','unmatched','filename','game_versions','loaders','sha512')}
 except Exception as e:return {'id':vid,'error':str(e)}
ids=list(dict.fromkeys(r['id'] for r in matrix['stable']+matrix['snapshots']))
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
 results=list(pool.map(run,ids))
(P/'backport-audit.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
for r in results:print(r['id'],r.get('keys'),r.get('exact_matches'),r.get('error',''),flush=True)
print('AUDITED',len(results),'SUCCESS',sum('error' not in x for x in results),flush=True)
