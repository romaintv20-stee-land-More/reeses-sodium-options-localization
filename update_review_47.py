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
def save(name,vals):
 (R/name).write_text(''.join(f'{i}|{vals[i]}\n' for i in sorted(vals)),encoding='utf-8')
tzo=load('tzo-pass47.tsv')
tzo.update({
 25:"Sjelta li pantalla st'ujebal Sodium ta Reese's Sodium Options. Mi mo'oj ta tunesel, chvinaj li bats'i pantalla yu'un Sodium. Mi chavalik ta tunesel li t'ujebal li'e, chaj jamel yan velta li pantallae.",
 27:"K'ucha'al ta x-atin li sistemae",
 44:"Jayib ora ta smalael li kolta k'op",
 54:"Bik'tajesbil li molinajele",
 57:"Mi chanet' li bats'i voton yu'un raton ta chapanvanel yu'un tojoliletik, stak' a sut ta tojolil ta pat.",
 60:"Jayib t'ujebal ta sa'el ta jbel",
 61:"St'uj jayib t'ujebal xch'ot xchi'uk li sa'ele stak' a ta ta jbel.",
 71:"St'uj k'usi ora chvinaj smoj li chapanvanel t'ujbil ta teklaetik.",
 77:"Voton sventa cha'likesel ta sba t'ujebal",
 81:"Ak'o ta ilel li votonetik sventa ak'sion sbejel k'ak'al"
})
# Neo-Gothic working transliteration; preserve Latin product names, URLs and placeholders.
got=load('got-pass47.tsv')
got.update({
 3:"þo gawalein ni magan brukjan",
 25:"@RSO@ inmaidjiþ gawaleiniskairm @SOD@. jabai ni brukjada, biuhts skairms @SOD@ ataugjada. þizos gawaleinais brukjan uslukiþ skairm aftra.",
 44:"beideins hilpawaurdis",
 45:"walei ƕan lagga mela taikns skal wisan ufar gawaleinai faur hilpawaurd ataugjada.",
 55:"aflagjiþ wagjan laube namne boko jah taiknis leitil leitil fraqistnan.",
 58:"inmaidjan slupjandins wairþa miþ Shift jah musis ƕaila",
 59:"jabai bairis Shift, magt musis ƕaila wandjan ufar slupjand du inmaidjan wairþ is.",
 75:"hilpawaurda leikstiuris",
 76:"ataugiþ knappane hilpawaurda bi gadede þan leikstiuri brukis.",
 84:"uslukiþ @FLASH@ is Ko-fi laub in þeinamma webskairma.",
 90:"inmaidjiþ gawaleiniskairm @SOD@ du azetizaba brukjan."
})
ng=load('pls-pass47.tsv')
# Reject short candidates that do not encode the relevant concept.
for i in [37]:ng.pop(i,None)
ng.update({29:"Iikono mod ngaìn enkabesaado pestaaña",31:"Etiikeeta bersioon mod ngaìn enkabesaado pestaaña",33:"Moodo íxin tsejee enkabesaado pestaaña",58:"Nchekjamanga thí xrantjaxin kuníxin Shift kù juadathu"})
def goth_script(v):
 table=dict(zip('abgdeqzhþiklmnjuprstwfχyō','𐌰𐌱𐌲𐌳𐌴𐌵𐌶𐌷𐌸𐌹𐌺𐌻𐌼𐌽𐌾𐌿𐍀𐍂𐍃𐍄𐍅𐍆𐍇𐍉𐍉'))
 table.update({'o':'𐍉','ē':'𐌴','ī':'𐌹','ū':'𐌿','ƕ':'𐍈'})
 chunks=re.split(r'(@RSO@|@SOD@|@FLASH@|Ko-fi|Shift|https?://[^\s]+|%s)',v)
 for i in range(0,len(chunks),2):
  chunks[i]=''.join(table.get(c,c) for c in chunks[i])
  assert not re.search('[a-zA-Z]',chunks[i]),chunks[i]
 return ''.join(chunks).replace('@RSO@',en[keys[22]]).replace('@SOD@','Sodium').replace('@FLASH@','FlashyReese')
for name,vals in [('tzo-pass47.tsv',tzo),('got-pass47.tsv',got),('pls-pass47.tsv',ng)]:save(name,vals)
for loc,vals in [('tzo_mx',tzo),('got_de',{i:goth_script(v) for i,v in got.items()}),('pls',ng)]:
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
 if loc!='pls':assert all(r['candidate'] for r in rows),(loc,[i for i,r in enumerate(rows) if not r['candidate']])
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
marker='## Review pass 47'
if marker in s:s=s.split(marker)[0]
s+="""
## Review pass 47
Tzotzil and Neo-Gothic now have candidate coverage of all 91 keys, not linguistically verified. The Ngigua/Popoloca candidate set has been expanded using the respective verified Minecraft 26.4 locale for interface vocabulary. Tzotzil contains tentative Spanish technical borrowings and grammatical constructions; Neo-Gothic contains reconstructed technical terminology and potentially incorrect inflections. Neither should be presented as a faithful translation without specialist review. Ngigua remains incomplete, and blank entries are intentional. All six review queues remain separate from the distributable assets.
References for lexical research:
- https://repository.si.edu/items/318b5c11-94f8-46c6-a6ae-767cf580d5a5
- https://repository.si.edu/items/a70be555-6352-4213-8f43-d0587d012c91
- https://airushimmadaga.wordpress.com/dictionary-english-gothic/
The Gothic dictionary marks reconstructed forms, including the modern word for screen. These lexical sources are not sentence-level validation. The Tzotzil dictionary records a specific variety; the Minecraft locale's dialect and terminology must be reviewed separately. No third-party dictionary files are copied into runtime assets.
"""
readme.write_text(s,encoding='utf-8')
f=P/'prepare_github_sync.py';s=f.read_text(encoding='utf-8-sig')
old="[P/'update_review_44.py',P/'update_review_45.py',P/'update_review_46.py']"
assert old in s
s=s.replace(old,"[P/'update_review_44.py',P/'update_review_45.py',P/'update_review_46.py',P/'update_review_47.py']")
f.write_text(s,encoding='utf-8')
shutil.copyfile(P/'.github-sync/index.json',P/'.github-sync/previous-index.json')
print(json.dumps(report),flush=True)
