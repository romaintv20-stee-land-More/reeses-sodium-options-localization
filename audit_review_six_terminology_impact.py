from pathlib import Path
import json
P=Path(__file__).resolve().parent
R=P/'review-pending'
Q=P/'qa-review-six'/'backport-audit'
report=json.loads((R/'vanilla-terminology-review.json').read_text(encoding='utf-8-sig'))
proposals={(r['locale'],e['key']):e for r in report['results'] for e in r['entries'] if e['status']=='proposed_alignment'}
mapping=json.loads((Q/'report.json').read_text(encoding='utf-8-sig'))
impacts=[]
for row in mapping['rows']:
    mc,l=row['mc'],row['loader']
    data=json.loads((Q/f'{mc}-{l}.json').read_text(encoding='utf-8-sig'))
    changes=[]
    for (loc,key),e in proposals.items():
        if data.get(loc,{}).get(key)==e['current']:
            changes.append({'locale':loc,'key':key})
    if changes:impacts.append({'mc':mc,'loader':l,'changes':changes})
out={'status':'hypothetical impact of proposed short-label alignment; no files altered','proposals':len(proposals),'archives_affected':len(impacts),'archive_values_affected':sum(len(r['changes']) for r in impacts),'rows':impacts}
(R/'vanilla-terminology-impact.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='rows'}))
print([(r['mc'],r['loader'],len(r['changes'])) for r in impacts])
