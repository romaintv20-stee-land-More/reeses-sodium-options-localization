from pathlib import Path
import json,re,shutil,unicodedata
P=Path(__file__).resolve().parent
R=P/'review-pending'
en=json.loads((P/'source-en_us.json').read_text(encoding='utf-8-sig'))
keys=list(en)
assert len(keys)==91
def load(name):
 out={}
 for line in (R/name).read_text(encoding='utf-8-sig').splitlines():
  if not line.strip():continue
  i,v=line.split('|',1);i=int(i)
  assert i not in out and 0<=i<len(keys)
  out[i]=v
 return out
def dump(path,obj):
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def fmt(s):return sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
v=load('vp_vl-pass46.tsv')
v.update({
 26:'Utsjen fu ekran',
 47:'Mahse namae fu tsatain oba na apukotoba.',
 55:'Mah nai lehtinamae-teksto kiva sebja au myshpil bli unsejena langsam.',
 73:'Altid',
 82:'Li oba-presmi sentaku brukena, pogjen-presmi au suruk-kawari-presmi sejena altid. Presmi ka dekinai bruk mahse os nai brukena.'
})
q=load('qya-pass46.tsv')
q.update({
 25:"Reese's Sodium Options ná i vinya fanwa i cilmion Sodium. Qui sina cilmë lacaraitë, i nótulca fanwa Sodiumo apantaina nauva. Yá yuhtal sina cilmë, i fanwa entë latyaina nauva.",
 48:'Quilion nostali',
 55:'Nuhta i lassion essi tecëo levë ar i tanaro vanwië.',
 70:'Endentalëo pelas',
 71:'Vista yá i otolmiëo endentalë pelas ná tecina os i endentaina turmar.',
 90:'Vista i fanwa i cilmion Sodium meter carë i fanwa asamahtë.'
})
# These remain tentative reconstructions, not native-speaker-reviewed localizations.
for loc,vals in [('vp_vl',v),('qya_aa',q)]:
 path=R/(loc+'.json')
 rows=json.loads(path.read_text(encoding='utf-8-sig'))
 assert len(rows)==len(keys)
 for i,row in enumerate(rows):
  assert row['key']==keys[i] and row['english']==en[keys[i]]
  if i not in vals or row['status']=='invariant':continue
  x=unicodedata.normalize('NFC',vals[i].strip())
  assert x and '\ufffd' not in x and fmt(x)==fmt(row['english']),(loc,i,x)
  for url in re.findall(r'https?://[^\s]+',row['english']):assert url in x
  row['candidate']=x
  row['status']='unreviewed_draft'
 assert all(r['candidate'] for r in rows),(loc,[i for i,r in enumerate(rows) if not r['candidate']])
 # Store corrections in the source tables so the review is reproducible.
 (R/('vp_vl-pass46.tsv' if loc=='vp_vl' else 'qya-pass46.tsv')).write_text(''.join(f'{i}|{vals[i]}\n' for i in sorted(vals)),encoding='utf-8')
 dump(path,rows)
report={}
for loc in ['got_de','nah','pls','qya_aa','tzo_mx','vp_vl']:
 rows=json.loads((R/(loc+'.json')).read_text(encoding='utf-8-sig'))
 assert len(rows)==91
 for i,r in enumerate(rows):
  assert r['key']==keys[i] and r['english']==en[keys[i]]
  if r['candidate']:assert fmt(r['candidate'])==fmt(r['english']),(loc,i)
 report[loc]={'total':len(rows),'unreviewed_draft':sum(r['status']=='unreviewed_draft' for r in rows),'invariant':sum(r['status']=='invariant' for r in rows),'needs_translation':sum(r['status']=='needs_translation' for r in rows)}
dump(R/'status.json',report)
readme=R/'README.md'
s=readme.read_text(encoding='utf-8-sig')
marker='## Review pass 46'
if marker in s:s=s.split(marker)[0]
s+="""
## Review pass 46
Complete candidate coverage (91/91 keys each, including invariants) for Viossa and Neo-Quenya. These are experimental AI-authored proposals, not verified translations. No runtime assets have been added. Revisions use the verified 26.4 vanilla locale vocabulary for UI terminology. Viossa uses descriptive compounds and requires community review; Neo-Quenya uses reconstructed modern interface expressions and neologisms. Some technical descriptions may still be semantically or grammatically wrong. In particular, focus, scrollbars, overlays and UI grouping must be reviewed before integration.
References:
- https://vikoli.org/Viossa
- https://viossa.net/en/resources
- https://eldamo.org/content/words/word-939421317.html
- https://eldamo.org/content/words/word-1865969637.html
- https://eldamo.org/content/vocabulary-indexes/vocabulary-words-nq.html
- https://www.eldamo.org/content/neologism-indexes/neologisms-nq.html
Only individual lexical meanings were consulted; neither source establishes correctness of the full sentences.
"""
readme.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
old="[P/'update_review_44.py',P/'update_review_45.py']"
assert old in s
s=s.replace(old,"[P/'update_review_44.py',P/'update_review_45.py',P/'update_review_46.py']")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print(json.dumps(report),flush=True)
