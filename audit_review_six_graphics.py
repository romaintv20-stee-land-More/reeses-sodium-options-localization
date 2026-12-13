from pathlib import Path
import json,re
P=Path(__file__).resolve().parent
Q=P/'qa-review-six'
B=Q/'experimental-backports'
report=json.loads((B/'report.json').read_text(encoding='utf-8-sig'))
results=[]
for r in report['rows']:
    if r['runtime_status']!='translation_and_gui_pass':continue
    f=P/r['runtime_report']
    log=(f.parent/'console.log').read_text(encoding='utf-8',errors='replace')
    errors=[line for line in log.splitlines() if 'GL_INVALID_OPERATION' in line]
    if not errors:continue
    mc,l=r['mc'],r['loader']
    paths=[P/'qa-121'/f'{mc}-{l}'/'console.log',P/'qa-modern'/f'{mc}-{l}'/'console.log',P/'qa-transition'/f'{mc}-{l}'/'console.log']
    if mc=='26.4':paths.append(P/'qa-26.4'/l/'console.log')
    baselines=[]
    for p in paths:
        if p.exists():
            s=p.read_text(encoding='utf-8',errors='replace')
            baselines.append({'path':p.relative_to(P).as_posix(),'gl_invalid_operation_count':s.count('GL_INVALID_OPERATION'),'gui_rendered':'RSOQA_SCREEN_RENDERED frames=60' in s})
    results.append({'mc':mc,'loader':l,'sha256':r['experimental_sha256'],'gl_invalid_operation_count':len(errors),'baseline_logs':baselines,'gui_rendered':True,'translation_comparisons_passed':r['runtime_checks'],'note':'OpenGL debug messages are not proof of an addon regression; a clean graphics run is not certified.'})
out={'scope':'OpenGL diagnostics separate from translation resource checks; matching historical baseline warnings are informational and not a causal diagnosis.','rows':results}
(P/'review-pending/runtime-graphics-diagnostics.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out))
