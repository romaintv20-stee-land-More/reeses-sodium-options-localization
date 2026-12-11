from pathlib import Path
import json,hashlib,shutil,re
P=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
matrix=load(P/'build-matrix.json')
summary=[]
for mc in ('26.3','26.2','26.1.2'):
 for loader in ('fabric','neoforge'):
  q=P/'qa-modern'/(mc+'-'+loader)
  if not (q/'result.json').exists():continue
  r=load(q/'result.json')
  row=next(x for x in matrix['stable'] if x['mc']==mc and x['loader']==loader)
  assert r['addon_sha256']==row['sha256']==hashlib.sha256((P/'build-preview'/row['output']).read_bytes()).hexdigest()
  if r['status']=='translation_and_gui_pass':
   assert r['markers']['sweep'] and not r['markers']['error']
   assert all(r['markers'][k] for k in ('language','translations','screen_open','rendered'))
   assert 'RSOQA_SWEEP locales=138 keys=12558 mismatches=0' in r['evidence']
   assert 'RSOQA_TRANSLATIONS 91 mismatches=0' in r['evidence']
   assert any(l.startswith('RSOQA_SCREEN_RENDERED frames=60') for l in r['evidence'])
   r['language_values_checked']=12558
   r['locale_dictionaries_checked']=138
   row['runtime_qa']={'status':'translation_and_gui_pass','report':'qa-report-modern.json','language_values_checked':12558,'locale_dictionaries_checked':138,'gui_locale':'de_de','addon_sha256':r['addon_sha256']}
  else:r['language_values_checked']=0
  if loader=='neoforge' and mc in ('26.2','26.1.2'):
   r['qa_configuration_note']='showLoadWarnings=false only in isolated QA profile; Sodium deprecated logoFile warning remains in logs. Original add-on and dependency JARs unchanged.'
  if mc=='26.2' and loader=='neoforge':r['first_attempt']='Stopped isolated client at NeoForge dependency warning dialog; repeat passed.'
  summary.append(r)
n=sum(r.get('runtime_qa',{}).get('status')=='translation_and_gui_pass' for r in matrix['stable']+matrix['snapshots'])
new=sum(r['status']=='translation_and_gui_pass' for r in summary)
total=sum(r['language_values_checked'] for r in summary)
matrix['runtime_validated']=n
matrix['note']=f'All 76 inventoried combinations assessed. 66 local preview JARs archive-validated; ten combinations have no upstream language resources. {n} archives passed live language-loader sweep and GUI rendering; {66-n} await runtime validation. Six experimental linguistic review dictionaries excluded; no public distribution.'
dump(P/'build-matrix.json',matrix)
dump(P/'qa-report-modern.json',{'results':summary,'new_runtime_validated_combinations':new,'new_language_value_comparisons':total,'total_runtime_validated_combinations':n,'scope':'Live Minecraft language-loader checks, not linguistic/native review or GUI render of every locale. Fabric production client; NeoForge development client. GUI opened in German. No world gameplay tested. Isolated QA processes intentionally terminated after successful markers.'})
f=P/'README.md'
s=f.read_text(encoding='utf-8-sig').split('## Runtime QA modern batch')[0]
s+=f"""
## Runtime QA modern batch
The 26.3, 26.2 and 26.1.2 batch produced {new} additional successful runtime tests, with {total:,} live language-value comparisons. The successful cases opened the real RSO settings screen in German and rendered 60 frames. Each successful test loaded all 138 included locale dictionaries and checked the exact 12,558 merged values against the audited original mod and add-on archives. See qa-report-modern.json and qa_modern_batch.py. In total {n}/66 applicable preview archives have passed runtime checks. NeoForge was tested with development clients; Fabric with production clients. Linguistic/native review and world gameplay are outside the scope. Six linguistic review dictionaries are still excluded; no public distribution.
"""
f.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths += [P/'qa_modern_batch.py',P/'qa-report-modern.json',P/'record_qa_modern.py']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print('RUNTIME VALIDATED',n,'NEW',new,'NEW COMPARISONS',total,'TOTAL COMPARISONS',25116+total,flush=True)
