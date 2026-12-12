from pathlib import Path
import json,zipfile,hashlib,collections,re
P=Path(__file__).resolve().parent
Q=P/'qa-review-six'/'backport-audit';Q.mkdir(parents=True,exist_ok=True)
codes=['got_de','nah','pls','qya_aa','tzo_mx','vp_vl']
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
en=load(P/'source-en_us.json')
drafts={loc:{r['key']:r['candidate'] for r in load(P/'review-pending'/f'{loc}.json')} for loc in codes}
matrix=load(P/'build-matrix.json')
variants=load(P/'review-pending/historical-variants-six.json')['variants']
fmt=lambda s:sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
rows=[];missing=collections.defaultdict(list)
for row in matrix['stable']+matrix['snapshots']:
    if not row.get('output') or not row.get('sha256'):continue
    mc,l,vid=row['mc'],row['loader'],row['id']
    data=load(P/'upstream/backports'/f'{vid}.json')
    game={'locales':load(P/'minecraft-locales-26.4.json')} if mc=='26.4' else load(P/'upstream/game-metadata'/f'{mc}.json')
    src=data['languages']['en_us'];langs=data['languages']
    path=P/'build-preview'/row['output']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    assert hashlib.sha512((P/'upstream/backports'/f'{vid}.jar').read_bytes()).hexdigest()==data['sha512']
    out={};existing=0;gaps=0
    applicable=sorted(set(game['locales'])&set(codes))
    for loc in applicable:
        official=langs.get(loc,{})
        existing+=len(set(src)&set(official))
        vals={}
        for k,v in src.items():
            if k in official:continue
            candidate=drafts[loc].get(k)
            if en.get(k)!=v:
                item=variants.get(k,{})
                candidate=item.get('translations',{}).get(loc) if item.get('english')==v else None
            if candidate and fmt(v)==fmt(candidate):
                assert all(t in candidate for t in ('Sodium','Shift') if t in v)
                vals[k]=candidate
            else:
                gaps+=1;missing[(k,v)].append({'mc':mc,'loader':l,'locale':loc})
        if vals:out[loc]=vals
    row_out={'mc':mc,'loader':l,'supported_review_locales':applicable,'upstream_values_preserved':existing,'exact_source_draft_values':sum(map(len,out.values())),'missing_or_changed_source_values':gaps,'draft_dictionaries_to_add':len(out),'original_sha256':row['sha256']}
    rows.append(row_out)
    (Q/f'{mc}-{l}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
report={'status':'experimental backport mapping only; no release or linguistic approval','rows':rows,'totals':{'combinations':len(rows),'applicable_locale_combinations':sum(len(r['supported_review_locales']) for r in rows),'exact_source_draft_values':sum(r['exact_source_draft_values'] for r in rows),'upstream_values_preserved':sum(r['upstream_values_preserved'] for r in rows),'missing_or_changed_source_values':sum(r['missing_or_changed_source_values'] for r in rows),'combinations_with_gaps':sum(r['missing_or_changed_source_values']>0 for r in rows)},'source_variants':[{'key':k,'english':v,'affected':a} for (k,v),a in sorted(missing.items())]}
(Q/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report['totals'],indent=2))
for (k,v),a in sorted(missing.items()):print(k,repr(v),len(a))
