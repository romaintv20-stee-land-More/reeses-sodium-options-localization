from pathlib import Path
import json,shutil,sys,hashlib
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
backup=P/'build-preview/superseded';backup.mkdir(exist_ok=True)
audit=load(P/'backport-audit.json')
ns={'__file__':str(P/'audit_backports.py')}
src=(P/'audit_backports.py').read_text(encoding='utf-8-sig').split('ids=list(')[0]
exec(src,ns)
new=ns['run']('icTy71Cf')
assert 'error' not in new,new
assert new['keys']==3 and new['exact_matches']==3
audit=[x for x in audit if x['id']!='icTy71Cf']+[new]
dump(P/'backport-audit.json',audit)
sys.argv=['build_backports.py','1.21.2']
src=(P/'build_backports.py').read_text(encoding='utf-8-sig')
end=src.index("for r in matrix['stable']+matrix['snapshots']:")
env={'__file__':str(P/'build_backports.py')}
exec(src[:end],env)
r=next(r for r in matrix['stable'] if r['loader']=='neoforge' and r['mc']=='1.21.2')
old=dict(r)
assert old['id']=='xAiCe6w8'
jar=P/'build-preview'/old['output'];assert hashlib.sha256(jar.read_bytes()).hexdigest()==old['sha256']
shutil.copy2(jar,backup/jar.name)
r.update(id='icTy71Cf',version='1.8.0-beta.5+mc1.21.3',previous_upstream={'id':old['id'],'mod_version':old['upstream_mod_version'],'sha256':old['sha256'],'reason':'Latest audited RSO requires Sodium >=0.6.5; only Sodium 0.6.0-beta.3 through beta.5 published for NeoForge 1.21.2. Exact upstream RSO 1.8.0-beta.5 declares compatibility with these betas.'})
r.update(env['build'](r))
assert r['unfilled_entries_excluding_six_review_codes']==0
r.pop('error',None);r.pop('runtime_qa',None)
print('REBUILT',r['mc'],r['upstream_mod_version'],r['entries'],flush=True)
dump(P/'build-matrix.json',matrix)
