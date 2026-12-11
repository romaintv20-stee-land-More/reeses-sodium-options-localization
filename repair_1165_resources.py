from pathlib import Path
import json,shutil,hashlib,zipfile,sys
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
r=next(r for r in matrix['stable'] if r['mc']=='1.16.5' and r['loader']=='fabric')
old=dict(r)
f=P/'build-preview'/r['output']
assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
backup=P/'build-preview/superseded';backup.mkdir(exist_ok=True)
shutil.copy2(f,backup/f.name)
s=(P/'build_backports.py').read_text(encoding='utf-8-sig')
mark="  entries['fabric.mod.json']=json.dumps(mod,indent=2).encode()"
assert mark in s
if "if mc=='1.16.5':" not in s:
 s=s.replace(mark,"  if mc=='1.16.5':\n   mod['depends']['fabric']='>=0.42.0'\n   info['additional_required_dependency']='Fabric API >=0.42.0 (1.16.5 resource loader)'\n"+mark)
 (P/'build_backports.py').write_text(s,encoding='utf-8')
sys.argv=['build_backports.py','1.16.5']
env={'__file__':str(P/'build_backports.py')}
exec(s[:s.index("for r in matrix['stable']+matrix['snapshots']:")],env)
r.update(env['build'](r))
assert r['unfilled_entries_excluding_six_review_codes']==0
assert r['entries']==old['entries']
r['previous_build']={'sha256':old['sha256'],'reason':'Sodium 0.2.0 does not bundle Fabric resource loader. Runtime test showed untranslated key until Fabric API installed.'}
r.pop('runtime_qa',None)
with zipfile.ZipFile(f) as z,zipfile.ZipFile(backup/f.name) as b:
 assert json.loads(z.read('fabric.mod.json'))['depends']['fabric']=='>=0.42.0'
 assert set(z.namelist())==set(b.namelist())
 assert all(z.read(n)==b.read(n) for n in z.namelist() if n!='fabric.mod.json')
api=P.parent/'appleskin-translation-expansion/compatibility-wave3/qa-fabric-1.16.5/mods/fabric-api-0.42.0+1.16.jar'
h='20defa796ea605fbad3285a7216c3bf8ac88bffbd0eee997c77e49dd6fbcf86631ef4ab75ab571d3d402181d1aa5c2bd945985a5119b411ef014b31c4ee1a5fb'
assert hashlib.sha512(api.read_bytes()).hexdigest()==h
q=P/'qa-121/1.16.5-fabric'
shutil.copy2(api,q/'mods'/api.name)
dump(q/'resource-dependency.json',{'id':'IQ3UGSc2','file':api.name,'sha512':h,'version':'0.42.0+1.16','minecraft':'1.16.5'})
dump(P/'build-matrix.json',matrix)
print('REBUILT',r['mc'],r['sha256'],r['additional_required_dependency'])
