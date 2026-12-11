from pathlib import Path
import json,re,shutil
P=Path(__file__).resolve().parent
R=P/'review-pending'
en=json.loads((P/'source-en_us.json').read_text(encoding='utf-8-sig'))
keys=list(en)
def load(name):
 rows={}
 for line in (R/name).read_text(encoding='utf-8-sig').splitlines():
  if not line.strip():continue
  i,v=line.split('|',1)
  i=int(i)
  assert i not in rows and 0<=i<len(keys)
  rows[i]=v
 return rows
nah=load('nah-draft.tsv')
assert len(nah)==91
nah.update({14:'Xikpatla alaxiwkētl īpatiyōtl',24:"Xiktlatīli Reese's Sodium Options",54:'Tlalokotsolli molīnilistli',62:'Xiktlāti tlatlapehpenilistli tlen axmo ahsi',64:'Xiktlāti kalakilispa tlen axmo ahsi',78:'Kinēxtia boton inik mokwapatīs achtopan patiyōtl kēmmān patiyōtl tlen onka axsan sē īka achtopan patiyōtl.',81:'Nochipa xikinēxti botonmeh tlen ika tlatekiti'})
qya=load('qya-labels.tsv')
# Remove labels whose draft omits an important part of the source meaning.
for i in [8,9,29,31,42,60,72,81,88]:qya.pop(i,None)
qya.update({35:'Cilina comë',40:'Á holta comir er lassëo',74:'Allumë',23:'Ilyë cilmi'})
def fmt(s):return sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
def dump(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for loc,candidates in [('nah',nah),('qya_aa',qya)]:
 path=R/(loc+'.json')
 rows=json.loads(path.read_text(encoding='utf-8-sig'))
 assert len(rows)==len(keys)
 for i,row in enumerate(rows):
  assert row['key']==keys[i] and row['english']==en[keys[i]]
  if row['status']=='invariant':continue
  v=candidates.get(i,'')
  if v:
   assert v.strip() and '\ufffd' not in v and fmt(v)==fmt(row['english']),(loc,i,v)
   for url in re.findall(r'https?://[^\s]+',row['english']): assert url in v
  row['candidate']=v
  row['status']='unreviewed_draft' if v else 'needs_translation'
 dump(path,rows)
 # Keep source TSV in lockstep with the JSON, including revisions.
 src=R/('nah-draft.tsv' if loc=='nah' else 'qya-labels.tsv')
 src.write_text(''.join(f"{i}|{row['candidate']}\n" for i,row in enumerate(rows) if row['status']=='unreviewed_draft' or (loc=='nah' and row['status']=='invariant')),encoding='utf-8')
report={}
for loc in ['got_de','nah','pls','qya_aa','tzo_mx','vp_vl']:
 rows=json.loads((R/(loc+'.json')).read_text(encoding='utf-8-sig'))
 report[loc]={'total':len(rows),'unreviewed_draft':sum(r['status']=='unreviewed_draft' for r in rows),'invariant':sum(r['status']=='invariant' for r in rows),'needs_translation':sum(r['status']=='needs_translation' for r in rows)}
dump(R/'status.json',report)
readme=R/'README.md'
s=readme.read_text(encoding='utf-8-sig')
marker='## Review pass 44'
if marker in s:s=s.split(marker)[0]
s+= """
## Review pass 44
Nahuatl now has a full 91-key candidate set, including two invariants. It uses the orthographic conventions and interface terminology of the Minecraft nah locale (patiyōtl, alaxiwkētl, tlatlapehpenilistli). Some descriptive compounds and borrowed technical terms are provisional; this is not a native-speaker-approved translation. Quenya has an expanded partial candidate set using the qya_aa interface conventions and Eldamo lexical references. Neither is included in runtime resources. The two TSV files are the editable candidate tables; the JSON files track review status per key.

References consulted:
- https://nahuatl.wired-humanities.org/content/tlapepena
- https://nahuatl.wired-humanities.org/node/172766
- https://nahuatl.wired-humanities.org/content/tzacua-2
- https://eldamo.org/content/words/word-545997331.html
- https://eldamo.org/content/category-indexes/categories-q.html
- https://eldamo.org/content/words/word-3389605587.html
- https://eldamo.org/content/word-indexes/words-nq.html

Review priorities: grammatical agreement and dialect consistency in Nahuatl; the use of modern technical terms, verb inflections and missing long tooltips in Quenya. Lexical references support word choice only, not sentence-level approval.
"""
readme.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
line="paths+=sorted((P/'review-pending').glob('*.tsv'))+[P/'update_review_44.py']\n"
if line not in s:s=s.replace("out=P/'.github-sync';",line+"out=P/'.github-sync';")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print(json.dumps(report),flush=True)
