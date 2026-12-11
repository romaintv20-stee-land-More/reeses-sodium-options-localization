from pathlib import Path
import json,hashlib,shutil,re
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
summary=[]
for loader in ('fabric','neoforge'):
 q=P/'qa-26.4'/loader
 r=load(q/'result.json')
 assert r['status']=='translation_and_gui_pass' and r['markers']['sweep'] and not r['markers']['error']
 assert all(r['markers'][k] for k in ('language','translations','screen_open','rendered'))
 row=next(x for x in matrix['stable'] if x['mc']=='26.4' and x['loader']==loader)
 assert r['addon_sha256']==row['sha256']==hashlib.sha256((P/'build-preview'/row['output']).read_bytes()).hexdigest()
 lines=(q/'console.log').read_text(encoding='utf-8',errors='replace').splitlines()
 evidence=[l.split('RSOQA_',1)[1] for l in lines if 'RSOQA_' in l]
 assert 'SWEEP locales=138 keys=12558 mismatches=0' in evidence
 assert 'TRANSLATIONS 91 mismatches=0' in evidence
 assert any(l.startswith('SCREEN_RENDERED frames=60') for l in evidence)
 r['evidence']=['RSOQA_'+l for l in evidence]
 r['exit_code_explanation']='QA harness intentionally terminates the isolated process tree after success markers; nonzero exit is not a spontaneous game crash.'
 r['language_values_checked']=12558
 r['locale_dictionaries_checked']=138
 row['runtime_qa']={'status':'translation_and_gui_pass','report':'qa-report-26.4.json','language_values_checked':12558,'locale_dictionaries_checked':138,'gui_locale':'de_de','addon_sha256':r['addon_sha256']}
 summary.append(r)
matrix['runtime_validated']=2
matrix['note']='All 76 inventoried combinations assessed. 66 local preview JARs archive-validated; ten combinations have no upstream language resources. Both 26.4 loaders passed live language-loader sweep and GUI rendering. Remaining 64 archives await runtime testing. Six experimental linguistic review dictionaries excluded; no public distribution.'
dump(P/'build-matrix.json',matrix)
dump(P/'qa-report-26.4.json',{'results':summary,'total_language_value_comparisons':25116,'runtime_validated_combinations':2,'scope':'Live Minecraft language-loader checks, not linguistic/native review or GUI render of every locale. Fabric production client; NeoForge development client. GUI opened in German. No world gameplay tested. Initial NeoForge harness failure caused by the probe entrypoint being in the reserved mixin package; corrected only the test harness, not the add-on.'})
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig').split('## Runtime QA 26.4')[0]
s+="""
## Runtime QA 26.4
Both 26.4 preview archives passed client launch, exact comparison of all 91 German translations, live loading and exact comparison of 12,558 RSO values across 138 included locale dictionaries per loader, and opening/rendering the real RSO settings screen for 60 frames. Fabric used loader 0.20.1; NeoForge used 26.4.0.16-beta in a development client. Sodium was exactly 0.9.4+mc26.4. The test harness closes its isolated process tree after success markers; its exit code is not evidence of a spontaneous crash. The initial NeoForge probe package error was fixed in the test harness only. See qa-report-26.4.json and qa_264_probe.py. This is not a visual test of every language, native linguistic validation, or world gameplay test. The remaining 64 archives still require runtime testing. No mod release has been uploaded.
"""
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'qa_264_probe.py',P/'qa-report-26.4.json',P/'record_qa_264.py']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('RUNTIME VALIDATED',len(summary),'LANGUAGE COMPARISONS',sum(r['language_values_checked'] for r in summary))
