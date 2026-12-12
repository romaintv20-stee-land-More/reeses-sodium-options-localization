from pathlib import Path
import inspect,json,zipfile,hashlib,sys
import qa_264_probe as base
P=Path(__file__).resolve().parent
Q=P/'qa-review-six'/'runtime-264-exact';Q.mkdir(parents=True,exist_ok=True)
B=P/'qa-review-six'/'experimental-backports'
report=json.loads((B/'report.json').read_text(encoding='utf-8'))
rows={r['loader']:r for r in report['rows'] if r['mc']=='26.4'}
base.Q=Q
base.rows={l:{**base.rows[l],'output':r['experimental_file'],'sha256':r['experimental_sha256']} for l,r in rows.items()}
ns=dict(base.__dict__);ns['B_EXP']=B
exec(inspect.getsource(base.make_probe).replace('len(all_expected)==138','len(all_expected)==144'),ns)
exec(inspect.getsource(base.prepare).replace("addon=P/'build-preview'/row['output']","addon=B_EXP/row['output']"),ns)
exec(inspect.getsource(base.test).replace('locales=138 keys=12558','locales=144 keys=13104').replace('12558 values across 138 dictionaries','13104 values across 144 dictionaries'),ns)
for loader in sys.argv[1:]:
    try:ns['test'](loader)
    except Exception as e:
        print('QA_PREPARATION_ERROR',loader,repr(e),flush=True)
