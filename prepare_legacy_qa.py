from pathlib import Path
import json,urllib.request,hashlib,concurrent.futures,re
P=Path(__file__).resolve().parent
cache=P/'upstream/game-metadata';cache.mkdir(exist_ok=True)
def fetch(url,sha=None):
 b=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'RTV20/translation-QA'}),timeout=45).read()
 if sha:assert hashlib.sha1(b).hexdigest()==sha,url
 return b
manifest=json.loads(fetch('https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'))
def run(mc):
 v=next(x for x in manifest['versions'] if x['id']==mc)
 m=json.loads(fetch(v['url'],v['sha1']))
 item=m['downloads']['client_mappings'];f=cache/(mc+'-client-mappings.txt')
 if not f.exists() or hashlib.sha1(f.read_bytes()).hexdigest()!=item['sha1']:f.write_bytes(fetch(item['url'],item['sha1']))
 assert hashlib.sha1(f.read_bytes()).hexdigest()==item['sha1']
 out=[]
 c=''
 for l in f.read_text(encoding='utf-8').splitlines():
  if not l.startswith((' ','#')):c=l.split(' -> ')[0]
  if c in ['net.minecraft.client.resources.language.ClientLanguage','net.minecraft.client.resources.language.LanguageInfo','net.minecraft.client.resources.language.LanguageManager','net.minecraft.locale.Language'] and any(' '+n+'(' in l for n in ['loadFrom','getLanguage','getSelected','bidirectional','getOrDefault']):out.append((c,l.strip()))
 return mc,m.get('javaVersion',{}).get('majorVersion'),out
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for r in pool.map(run,['1.19.4','1.19.3','1.19.2','1.19.1','1.19','1.18.2','1.17.1','1.16.5']):print(r,flush=True)
