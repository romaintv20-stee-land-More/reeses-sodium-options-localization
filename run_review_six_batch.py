from pathlib import Path
import json,subprocess,sys
P=Path(__file__).resolve().parent
report=P/'qa-review-six'/'experimental-backports'/'report.json'
def refresh():
    subprocess.run([sys.executable,str(P/'collect_review_six_runtime.py')],cwd=P,check=True)
    return json.loads(report.read_text(encoding='utf-8-sig'))
def command(mc,l):
    if mc=='26.4':return 'qa_review_six_264_exact.py',[l]
    if mc=='26.4-rc-2':return 'qa_review_six_rc2.py',[]
    if mc.startswith('26.'):return 'qa_review_six_modern.py',[mc+'-'+l]
    if mc.startswith('1.21'):return 'qa_review_six_121.py',[mc+'-'+l]
    if mc.startswith('1.20'):return 'qa_review_six_120.py',[mc+'-'+l]
    return 'qa_review_six_legacy.py',[mc]
if __name__=='__main__':
    count=int(sys.argv[1]) if len(sys.argv)>1 else 4
    if count<1:raise SystemExit('Specify a positive bounded batch size')
    r=refresh()
    pending=[x for x in r['rows'] if x['runtime_status']=='not_tested_with_experimental_archive']
    for row in pending[:count]:
        mc,l=row['mc'],row['loader']
        script,args=command(mc,l)
        print('BATCH_TEST',mc,l,script,flush=True)
        subprocess.run([sys.executable,str(P/script),*args],cwd=P,check=False)
        r=refresh()
        result=next(x for x in r['rows'] if x['mc']==mc and x['loader']==l)
        print('BATCH_RESULT',mc,l,result['runtime_status'],flush=True)
