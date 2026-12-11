from pathlib import Path
import json,re,shutil,unicodedata
P=Path(__file__).resolve().parent
R=P/'review-pending'
en=json.loads((P/'source-en_us.json').read_text(encoding='utf-8-sig'))
keys=list(en)
assert len(keys)==91
def load(name):
 result={}
 for line in (R/name).read_text(encoding='utf-8-sig').splitlines():
  if not line.strip():continue
  i,v=line.split('|',1)
  i=int(i)
  assert i not in result and 0<=i<len(keys)
  result[i]=v
 return result
def dump(path,obj):
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def fmt(s):return sorted(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
def latin_gothic(v):
 table=dict(zip('abgdeqzhþiklmnjuprstwfχyō','𐌰𐌱𐌲𐌳𐌴𐌵𐌶𐌷𐌸𐌹𐌺𐌻𐌼𐌽𐌾𐌿𐍀𐍂𐍃𐍄𐍅𐍆𐍇𐍉𐍉'))
 table.update({'o':'𐍉','ē':'𐌴','ī':'𐌹','ū':'𐌿','ƕ':'𐍈'})
 chunks=re.split(r'(@RSO@|Shift|%s)',v)
 for i in range(0,len(chunks),2):
  chunks[i]=''.join(table.get(c,c) for c in chunks[i])
  assert not re.search('[a-zA-Z]',chunks[i]),chunks[i]
 return ''.join(chunks).replace('@RSO@',en[keys[22]])
drafts={
 'got_de':{i:latin_gothic(v) for i,v in load('got_de-draft.tsv').items()},
 'qya_aa':load('qya-extra.tsv'),
 'tzo_mx':load('tzo_mx-draft.tsv'),
 'pls':load('pls-draft.tsv'),
 'vp_vl':load('vp_vl-draft.tsv')
}
# Omit candidates which omit an explicit modifier or action, rather than silently counting them.
for loc,indices in {
 'got_de':[8,9,58],
 'qya_aa':[33,42,70,75],
 'tzo_mx':[58,72,74],
 'pls':[72],
 'vp_vl':[50,51,81,84,86]
}.items():
 for i in indices:drafts[loc].pop(i,None)
for loc,vals in drafts.items():
 path=R/(loc+'.json')
 rows=json.loads(path.read_text(encoding='utf-8-sig'))
 assert len(rows)==len(keys)
 for i,row in enumerate(rows):
  assert row['key']==keys[i] and row['english']==en[keys[i]]
  if i not in vals or row['status']=='invariant':continue
  v=unicodedata.normalize('NFC',vals[i].strip())
  assert v and '\ufffd' not in v and fmt(v)==fmt(row['english']),(loc,i,v)
  for url in re.findall(r'https?://[^\s]+',row['english']):assert url in v
  row['candidate']=v
  row['status']='unreviewed_draft'
 dump(path,rows)
report={}
for loc in ['got_de','nah','pls','qya_aa','tzo_mx','vp_vl']:
 rows=json.loads((R/(loc+'.json')).read_text(encoding='utf-8-sig'))
 for i,r in enumerate(rows):
  assert r['key']==keys[i] and r['english']==en[keys[i]]
  if r['candidate']:
   assert fmt(r['candidate'])==fmt(r['english']),(loc,i)
 report[loc]={'total':len(rows),'unreviewed_draft':sum(r['status']=='unreviewed_draft' for r in rows),'invariant':sum(r['status']=='invariant' for r in rows),'needs_translation':sum(r['status']=='needs_translation' for r in rows)}
dump(R/'status.json',report)
readme=R/'README.md'
s=readme.read_text(encoding='utf-8-sig')
marker='## Review pass 45'
if marker in s:s=s.split(marker)[0]
s+="""
## Review pass 45
Expanded candidate sets for Gothic, Quenya, Tzotzil, San Marcos Tlacoyalco Ngigua (Popoloca), and Viossa. The source TSVs are working notes and may contain deliberately excluded candidates; JSON is authoritative for the review queue. These remain outside packaged resources. Short interface labels are grounded in the respective 26.4 vanilla locale where applicable; longer descriptive phrases are provisional AI-authored candidates. No specialist endorsement is implied. Gothic script conversion is deterministic and is not a translation engine. Viossa compounds and Neo-Quenya technical vocabulary are tentative.
Reference resources consulted:
- https://www.eldamo.org/content/category-indexes/categories-nq.html
- https://www.eldamo.org/intro-quenya/index.html
- https://mexico.sil.org/resources/archives/1383
- https://mexico.sil.org/es/resources/archives/10949
- https://www.popoloca-tlacoyalco.com/es/diccionario
- https://mexico.sil.org/es/lengua_cultura/popoloca/popoloca-pls
- https://vikoli.org/Viossa
- https://viossa.net/resources

Priority: resolve missing long descriptions and obtain dialect-appropriate review. The Ngigua candidates are especially limited; they must not be used as evidence of full translation coverage.
"""
readme.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
old="[P/'update_review_44.py']"
assert old in s
s=s.replace(old,"[P/'update_review_44.py',P/'update_review_45.py']")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print(json.dumps(report),flush=True)
