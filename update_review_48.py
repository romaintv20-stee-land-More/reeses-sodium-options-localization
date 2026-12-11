from pathlib import Path
import json,re,shutil,unicodedata
P=Path(__file__).resolve().parent
R=P/'review-pending'
en=json.loads((P/'source-en_us.json').read_text(encoding='utf-8-sig'))
keys=list(en)
def dump(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def fmt(s):return sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
path=R/'pls.json'
rows=json.loads(path.read_text(encoding='utf-8-sig'))
missing={i for i,r in enumerate(rows) if not r['candidate']}
vals={}
for line in (R/'pls-pass48.tsv').read_text(encoding='utf-8-sig').splitlines():
 if not line.strip():continue
 i,v=line.split('|',1);i=int(i)
 assert i not in vals
 vals[i]=unicodedata.normalize('NFC',v.strip())
assert set(vals)==missing or not missing,(set(vals)^missing)
for i,r in enumerate(rows):
 assert r['key']==keys[i] and r['english']==en[keys[i]]
 if i in vals:
  v=vals[i]
  assert v and '\ufffd' not in v and fmt(v)==fmt(r['english'])
  for url in re.findall(r'https?://[^\s]+',r['english']):assert url in v
  r['candidate']=v
  r['status']='unreviewed_draft'
assert len(rows)==91 and all(r['candidate'] for r in rows)
dump(path,rows)
report={}
for loc in ['got_de','nah','pls','qya_aa','tzo_mx','vp_vl']:
 rows=json.loads((R/(loc+'.json')).read_text(encoding='utf-8-sig'))
 assert len(rows)==91
 for i,r in enumerate(rows):
  assert r['key']==keys[i] and r['english']==en[keys[i]] and r['candidate']
  assert fmt(r['candidate'])==fmt(r['english'])
  for url in re.findall(r'https?://[^\s]+',r['english']):assert url in r['candidate'],(loc,i)
 report[loc]={'total':91,'unreviewed_draft':sum(r['status']=='unreviewed_draft' for r in rows),'invariant':sum(r['status']=='invariant' for r in rows),'needs_translation':0}
dump(R/'status.json',report)
readme=R/'README.md'
s=readme.read_text(encoding='utf-8-sig').split('## Review pass 48')[0]
s+="""
## Review pass 48
All six review queues now contain candidates for all 91 keys. The final Ngigua candidates are extremely provisional, use Spanish technical borrowings and may contain semantic or grammatical errors. They are NOT approved for runtime distribution. The complete candidate set is not proof of linguistic accuracy. No English filler was used for the missing entries.
References consulted: https://www.popoloca-tlacoyalco.com/es/diccionario and https://www.popoloca-tlacoyalco.com/sites/www.popoloca-tlacoyalco.com/files/uploads/Dicionario%20Popoloca.pdf (partial draft dictionary; lexical reference only). Minecraft 26.4 vanilla Ngigua terminology was inspected locally. A native speaker of the matching variety should revise the full set, not just the final 33 entries.
"""
readme.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
if "P/'update_review_48.py'" not in s:
 s=s.replace("P/'update_review_47.py']","P/'update_review_47.py',P/'update_review_48.py']")
 f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print(json.dumps(report),flush=True)
