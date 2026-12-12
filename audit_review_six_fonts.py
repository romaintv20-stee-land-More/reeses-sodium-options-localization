from pathlib import Path
import json,zipfile,hashlib,io,unicodedata
P=Path(__file__).resolve().parent
A=Path.home()/'AppData/Roaming/.minecraft/assets'
meta=json.loads((P/'upstream/game-metadata/26.4-official.json').read_text(encoding='utf-8-sig'))
index=A/'indexes'/f"{meta['assetIndex']['id']}.json"
assert hashlib.sha1(index.read_bytes()).hexdigest()==meta['assetIndex']['sha1']
objects=json.loads(index.read_bytes())['objects']
def asset(name):
    v=objects[name];h=v['hash'];b=(A/'objects'/h[:2]/h).read_bytes()
    assert hashlib.sha1(b).hexdigest()==h,name
    return b
client=Path.home()/'Documents/BeyondMore-QA/26.4-Fabric/client.jar'
assert hashlib.sha1(client.read_bytes()).hexdigest()==meta['downloads']['client']['sha1']
with zipfile.ZipFile(client) as z:
    bitmap={ord(c) for p in json.loads(z.read('assets/minecraft/font/include/default.json'))['providers'] if p['type']=='bitmap' for line in p['chars'] for c in line if c!='\x00'}
    spaces={ord(c) for p in json.loads(z.read('assets/minecraft/font/include/space.json'))['providers'] if p['type']=='space' for c in p['advances']}
font=json.loads(asset('minecraft/font/include/unifont.json'))
provider=next(p for p in font['providers'] if p['type']=='unihex' and p['hex_file']=='minecraft:font/unifont.zip' and not p.get('filter'))
with zipfile.ZipFile(io.BytesIO(asset('minecraft/font/unifont.zip'))) as z:
    glyphs={int(line.split(b':',1)[0],16) for n in z.namelist() if n.endswith('.hex') for line in z.read(n).splitlines() if b':' in line}
supported=bitmap|spaces|glyphs
variants=json.loads((P/'review-pending/historical-variants-six.json').read_text(encoding='utf-8-sig'))['variants']
results=[]
for loc in ('got_de','nah','pls','qya_aa','tzo_mx','vp_vl'):
    rows=json.loads((P/'review-pending'/f'{loc}.json').read_text(encoding='utf-8-sig'))
    text=[r['candidate'] for r in rows]+[v['translations'][loc] for v in variants.values()]
    used={ord(c) for s in text for c in s}
    missing=sorted(used-supported)
    vanilla=json.loads(asset(f'minecraft/lang/{loc}.json'))
    vchars={ord(c) for s in vanilla.values() if isinstance(s,str) for c in s}
    def describe(c):return {'codepoint':f'U+{c:04X}','char':chr(c),'name':unicodedata.name(chr(c),'UNKNOWN')}
    results.append({'locale':loc,'candidate_strings':len(text),'unique_codepoints':len(used),'missing_font_codepoints':[describe(c) for c in missing],'not_in_vanilla_locale':[describe(c) for c in sorted(used-vchars)]})
report={'minecraft':'26.4','scope':'Static coverage of verified default bitmap/space providers and generic Unifont; does not prove actual shaping, glyph appearance, line fitting or linguistic correctness. Vanilla character differences are informational, not errors.','client_sha1':meta['downloads']['client']['sha1'],'asset_index_sha1':meta['assetIndex']['sha1'],'results':results,'total_missing_codepoints':sum(len(r['missing_font_codepoints']) for r in results)}
out=P/'review-pending/font-coverage-26.4.json'
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'total_missing':report['total_missing_codepoints'],'results':[{k:r[k] for k in ('locale','candidate_strings','unique_codepoints','missing_font_codepoints')} for r in results]},ensure_ascii=True))
