from pathlib import Path
import inspect,json,hashlib
import qa_264_probe as base
P=Path(__file__).resolve().parent
mc='26.4-rc-2'
m=json.loads((P/'upstream/game-metadata'/f'{mc}-official.json').read_text())
stable=json.loads((P/'upstream/game-metadata/26.4-official.json').read_text())
assert m['libraries']==stable['libraries'] and m['assetIndex']==stable['assetIndex']
q=P/'qa-review-six'/'runtime-rc2';q.mkdir(parents=True,exist_ok=True)
client=q/'client.jar'
item=m['downloads']['client']
if not client.exists():client.write_bytes(base.fetch(item['url']))
assert hashlib.sha1(client.read_bytes()).hexdigest()==item['sha1']
assert hashlib.sha1((base.B/'client.jar').read_bytes()).hexdigest()==stable['downloads']['client']['sha1']
base.Q=q
B_EXP=P/'qa-review-six'/'experimental-backports'
report=json.loads((B_EXP/'report.json').read_text(encoding='utf-8'))
item=next(r for r in report['rows'] if r['mc']==mc and r['loader']=='fabric')
base.rows={'fabric':{**next(r for r in base.matrix['snapshots'] if r['mc']==mc),'output':item['experimental_file'],'sha256':item['experimental_sha256']}}
base.B_EXP=B_EXP
exec(inspect.getsource(base.make_probe).replace('len(all_expected)==138','len(all_expected)==144'),base.__dict__)
source=inspect.getsource(base.sodium).replace("'[\"26.4\"]'",repr(json.dumps([mc])))
exec(source,base.__dict__)
source=inspect.getsource(base.prepare).replace("addon=P/'build-preview'/row['output']","addon=B_EXP/row['output']").replace("req='0.9.4+mc26.4'","req='0.9.4-beta.2+mc26.4r2'")
source=source.replace(" cp=[Path(x)"," args=args.replace((B/'client.jar').as_posix(),client.as_posix()).replace('26.4-fabric-0.20.1','26.4-rc-2-fabric-0.20.1')\n cp=[Path(x)")
source=source.replace(" assert all(f.exists() for f in cp)"," assert all(f.exists() for f in cp) and client in cp")
# The release's Fabric API is not guaranteed compatible; Sodium carries required libraries.
source=source.replace("  shutil.copy2(next((B/'run/mods').glob('fabric-api-*.jar')),mods)","  pass")
source=source.replace("'mc':'26.4'","'mc':'26.4-rc-2'")
base.client=client
exec(source,base.__dict__)
exec(inspect.getsource(base.test).replace('locales=138 keys=12558','locales=144 keys=13104').replace('12558 values across 138 dictionaries','13104 values across 144 dictionaries'),base.__dict__)
base.test('fabric')
