# Additional writing-style variants, not independent natural languages.
import re
protected=re.compile(r"(https?://[^\s]+|%(?:\d+\$)?[sdf]|%%|Reese's Sodium Options|Sodium|FlashyReese|Ko-fi|Shift)")
def map_unprotected(s,fn):
 return ''.join(t if i%2 else fn(t) for i,t in enumerate(protected.split(s)))
# Historical Indonesian Van Ophuijsen-era spelling. Preserve brands, links and parameters.
# These spellings are consistent with vanilla qid examples Penjetelan and soember.
orthography={'ny':'nj','sy':'sj','kh':'ch','j':'dj','y':'j','c':'tj','u':'oe'}
rx=re.compile('ny|sy|kh|[j y c u]'.replace(' ',''),re.IGNORECASE)
def old_indonesian(s):
 def sub(m):
  v=orthography[m.group().lower()]
  return v[0].upper()+v[1:] if m.group()[0].isupper() else v
 return rx.sub(sub,s)
translations['qid']={k:map_unprotected(v,old_indonesian) for k,v in translations['id_id'].items()}
provenance['qid']='Historical Indonesian orthography adaptation of the ChatGPT-authored id_id dictionary; expert review pending'
# Upside-down English: reverse graphemes and rotate the glyphs. Keep format tokens and links intact.
flip=dict(zip('abcdefghijklmnopqrstuvwxyz','ɐqɔpǝɟᵷɥᴉɾʞꞁɯuodbɹsʇnʌʍxʎz'))
# Explicit mapping for the letters with ambiguous rotated forms.
flip.update({'a':'ɐ','b':'q','c':'ɔ','d':'p','e':'ǝ','f':'ɟ','g':'ᵷ','h':'ɥ','i':'ᴉ','j':'ɾ','k':'ʞ','l':'ꞁ','m':'ɯ','n':'u','o':'o','p':'d','q':'b','r':'ɹ','s':'s','t':'ʇ','u':'n','v':'ʌ','w':'ʍ','x':'x','y':'ʎ','z':'z'})
flip.update(dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ','∀𐐒ƆᗡƎℲפHIſꓘꞀWNOԀΌᴚS⊥∩ɅMX⅄Z')))
flip.update({'!':'¡','?':'¿','.':'˙',',':"'",'(' :')',')':'(','[':']',']':'[','{':'}','}':'{','…':'˙˙˙',"'":',','6':'9','9':'6'})
def upside(s):
 pieces=re.split(r'(https?://[^\s]+|%(?:\d+\$)?[sdf]|%%)',s)
 # Do not reverse a placeholder or URL internally.
 return ''.join(t if i%2 else ''.join(flip.get(c,c) for c in reversed(t)) for i,t in reversed(list(enumerate(pieces))))
translations['en_ud']={k:upside(v) for k,v in en.items()}
provenance['en_ud']='Deterministic upside-down English styling of upstream MIT dictionary; placeholder and URL preservation; visual review pending'
for l in ['en_pt','lol_us','enws','enp']:
 provenance[l]='ChatGPT-authored creative English style variant; not an independent natural language; style review pending'
for l in ['yi_de','vec_it','szl','fur_it','yo_ng','ig_ng']:
 provenance[l]='ChatGPT-authored full dictionary; experimental rare or regional language draft; native/expert review pending'
