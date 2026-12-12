from pathlib import Path
import json,re,hashlib,zipfile
P=Path(__file__).resolve().parent
Q=P/'qa-review-six'
B=Q/'experimental-backports'
path=B/'report.json'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
report=load(path)
index={(r['mc'],r['loader']):r for r in report['rows']}
evidence={}
for q in sorted(Q.glob('runtime-*')):
    for f in sorted(q.rglob('result.json')):
        r=load(f)
        row=index.get((r.get('mc'),r.get('loader')))
        if not row or r.get('addon_sha256')!=row['experimental_sha256']:continue
        if r.get('status')!='translation_and_gui_pass' or not all(r.get('markers',{}).get(k) for k in ('language','translations','screen_open','rendered','sweep')) or r['markers'].get('error'):continue
        archive=B/row['experimental_file']
        assert hashlib.sha256(archive.read_bytes()).hexdigest()==r['addon_sha256']
        with zipfile.ZipFile(archive) as z:
            locales=len([n for n in z.namelist() if re.fullmatch(r'assets/reeses-sodium-options/lang/[^/]+\.json',n)])
        log=(f.parent/'console.log').read_text(encoding='utf-8',errors='replace')
        assert re.search(r'RSOQA_SCREEN_RENDERED frames=60',log)
        m=re.search(r'RSOQA_SWEEP locales=(\d+) keys=(\d+) mismatches=0',log)
        assert m and int(m[1])==locales and int(m[2])==locales*r['expected_keys']
        k=(r['mc'],r['loader'])
        row.update(runtime_status='translation_and_gui_pass',runtime_checks=int(m[2]),runtime_locales=locales,runtime_report=f.relative_to(P).as_posix())
        evidence[k]={**r,'expected_locales':locales,'expected_comparisons':int(m[2]),'result_path':f.relative_to(P).as_posix()}
for row in report['rows']:
    if (row['mc'],row['loader']) in {('1.21','neoforge'),('1.21.9','neoforge')}:
        row['runtime_status']='blocked_upstream_sodium'
        row['runtime_blocker']='No upstream Sodium release matching both Minecraft and NeoForge in previous verified inventory.'
passed=[r for r in report['rows'] if r['runtime_status']=='translation_and_gui_pass']
assert len(passed)==len(evidence),'Missing exact-hash evidence for previously recorded pass'
report['totals'].update(runtime_validated_exact_experimental_archives=len(passed),runtime_comparisons=sum(r['runtime_checks'] for r in passed),runtime_blocked=sum(r['runtime_status']=='blocked_upstream_sodium' for r in report['rows']),runtime_pending=sum(r['runtime_status']=='not_tested_with_experimental_archive' for r in report['rows']))
def dump(p,v):
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(p)
dump(path,report)
dump(B/'runtime-evidence.json',{'status':'experimental_runtime_only','linguistic_approval':False,'results':list(evidence.values())})
print(json.dumps(report['totals'],indent=2))
for r in passed:print(r['mc'],r['loader'],r['runtime_locales'],r['runtime_checks'])
