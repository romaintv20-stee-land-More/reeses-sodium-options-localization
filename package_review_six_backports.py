from pathlib import Path
import json,zipfile,hashlib,re
P=Path(__file__).resolve().parent
Q=P/'qa-review-six'/'backport-audit'
B=P/'qa-review-six'/'experimental-backports';B.mkdir(exist_ok=True)
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
audit=load(Q/'report.json')
matrix=load(P/'build-matrix.json')
sources={(r['mc'],r['loader']):r for r in matrix['stable']+matrix['snapshots'] if r.get('output')}
rows=[]
for r in audit['rows']:
    mc,l=r['mc'],r['loader'];source=sources[mc,l]
    original=P/'build-preview'/source['output']
    assert hashlib.sha256(original.read_bytes()).hexdigest()==r['original_sha256']
    additions=load(Q/f'{mc}-{l}.json')
    up=load(P/'upstream/backports'/f"{source['id']}.json")['languages']
    with zipfile.ZipFile(original) as z:entries={n:z.read(n) for n in z.namelist()}
    before=dict(entries)
    for loc,vals in additions.items():
        name=f'assets/reeses-sodium-options/lang/{loc}.json'
        assert name not in entries
        assert not set(vals)&set(up.get(loc,{}))
        assert set(vals)<=set(up['en_us'])
        entries[name]=(json.dumps(vals,ensure_ascii=False,indent=2)+'\n').encode()
    if 'fabric.mod.json' in entries:
        name='fabric.mod.json';meta=json.loads(entries[name])
        meta['version']='1.0.0-beta.1+reviewqa'
        meta['description']='PRIVATE QA ONLY: unreviewed translation drafts; do not distribute.'
        entries[name]=json.dumps(meta,ensure_ascii=False,indent=2).encode()
    else:
        name='META-INF/neoforge.mods.toml';meta=entries[name].decode()
        assert 'version="1.0.0-beta.1"' in meta
        meta=meta.replace('version="1.0.0-beta.1"','version="1.0.0-beta.1+reviewqa"',1)
        meta=re.sub(r'^description="[^"\n]*"$','description="PRIVATE QA ONLY: unreviewed translation drafts; do not distribute."',meta,count=1,flags=re.M)
        entries[name]=meta.encode()
    assert all(entries[n]==v for n,v in before.items() if n!=name)
    dest=B/source['output'].replace('beta.1','beta.1-reviewqa')
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for n,v in sorted(entries.items()):
            i=zipfile.ZipInfo(n,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and set(z.namelist())==set(entries)
        assert all(z.read(n)==v for n,v in entries.items())
    rows.append({**r,'experimental_file':dest.name,'experimental_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'archive_check':'pass','runtime_status':'not_tested_with_experimental_archive','linguistic_approval':False})
    assert hashlib.sha256(original.read_bytes()).hexdigest()==r['original_sha256']
report={'status':'local experimental archives only; not publication candidates','totals':{**audit['totals'],'experimental_archives_validated':len(rows),'original_hash_failures':0},'rows':rows,'source_variants':audit['source_variants']}
(B/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report['totals'],indent=2))
