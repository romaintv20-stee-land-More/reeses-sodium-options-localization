from pathlib import Path
import json,shutil,sys,hashlib
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
backup=P/'build-preview/superseded';backup.mkdir(exist_ok=True)
audit=load(P/'backport-audit.json')
# Use the exact same upstream SHA512 and MIT audit as the earlier build.
ns={'__file__':str(P/'audit_backports.py')}
src=(P/'audit_backports.py').read_text(encoding='utf-8-sig').split('ids=list(')[0]
exec(src,ns)
new=ns['run']('wkblahhj')
assert 'error' not in new,new
assert new['keys']==51
audit=[x for x in audit if x['id']!='wkblahhj']+[new]
dump(P/'backport-audit.json',audit)
# Reuse builder in a dedicated namespace, without executing its matrix-writing loop.
sys.argv=['build_backports.py','26.1','26.1.1']
src=(P/'build_backports.py').read_text(encoding='utf-8-sig')
end=src.index("for r in matrix['stable']+matrix['snapshots']:")
env={'__file__':str(P/'build_backports.py')}
exec(src[:end],env)
for r in matrix['stable']:
 if r['loader']!='fabric' or r['mc'] not in ('26.1','26.1.1'):continue
 old=dict(r)
 assert old['id']=='laVM31w1'
 jar=P/'build-preview'/old['output'];assert hashlib.sha256(jar.read_bytes()).hexdigest()==old['sha256']
 shutil.copy2(jar,backup/jar.name)
 r.update(id='wkblahhj',version='2.2.0+mc26.1.2',previous_upstream={'id':old['id'],'mod_version':old['upstream_mod_version'],'sha256':old['sha256'],'reason':'Requires Sodium >=0.9.1; no matching 0.9.x releases in upstream game-version query. Replaced with 2.2.0 requiring >=0.8.7.'})
 r.update(env['build'](r))
 assert r['unfilled_entries_excluding_six_review_codes']==0
 r.pop('error',None);r.pop('runtime_qa',None)
 print('REBUILT',r['mc'],r['upstream_mod_version'],r['entries'],flush=True)
dump(P/'build-matrix.json',matrix)
