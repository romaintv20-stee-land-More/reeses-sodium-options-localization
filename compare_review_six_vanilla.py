from pathlib import Path
import json,zipfile,hashlib
P=Path(__file__).resolve().parent
A=Path.home()/'AppData/Roaming/.minecraft/assets'
meta=json.loads((P/'upstream/game-metadata/26.4-official.json').read_text(encoding='utf-8-sig'))
idx=A/'indexes'/f"{meta['assetIndex']['id']}.json"
assert hashlib.sha1(idx.read_bytes()).hexdigest()==meta['assetIndex']['sha1']
objects=json.loads(idx.read_bytes())['objects']
def lang(c):
    h=objects[f'minecraft/lang/{c}.json']['hash'];b=(A/'objects'/h[:2]/h).read_bytes()
    assert hashlib.sha1(b).hexdigest()==h
    return json.loads(b)
client=Path.home()/'Documents/BeyondMore-QA/26.4-Fabric/client.jar'
assert hashlib.sha1(client.read_bytes()).hexdigest()==meta['downloads']['client']['sha1']
with zipfile.ZipFile(client) as z: en=json.loads(z.read('assets/minecraft/lang/en_us.json'))
# Select same-meaning, short UI labels, not arbitrary matches from unrelated contexts.
mapping={
'rso.controller.guide.toggle':'options.key.toggle',
'rso.controller.guide.done':'gui.done',
'rso.controller.guide.edit':'selectWorld.edit',
'rso.controller.guide.reset':'controls.reset',
'rso.options.group.general':'options.worldOptions.general.title',
'rso.options.disabled_option_visibility.value.shown':'options.visible',
'rso.options.disabled_option_visibility.value.hidden':'options.hidden',
'rso.options.focus_border_mode.value.always':'debug.entry.always',
'rso.options.focus_border_mode.value.never':'options.musicToast.never',
}
result=[]
for loc in ('got_de','nah','pls','qya_aa','tzo_mx','vp_vl'):
    vanilla=lang(loc)
    rows=json.loads((P/'review-pending'/f'{loc}.json').read_text(encoding='utf-8-sig'))
    entries=[]
    for r in rows:
        k=mapping.get(r['key'])
        if not k:continue
        assert en[k].casefold()==r['english'].casefold(),(k,en[k],r['english'])
        if not vanilla.get(k) or vanilla[k]==en[k]:
            entries.append({'key':r['key'],'vanilla_key':k,'status':'no_localized_reference'})
        else:
            same=vanilla[k]==r['candidate']
            entries.append({'key':r['key'],'vanilla_key':k,'status':'consistent' if same else 'proposed_alignment','current':r['candidate'],'suggested':vanilla[k]} if not same else {'key':r['key'],'vanilla_key':k,'status':'consistent'})
    result.append({'locale':loc,'entries':entries})
all_entries=[e for r in result for e in r['entries']]
summary={s:sum(e['status']==s for e in all_entries) for s in ('consistent','proposed_alignment','no_localized_reference')}
report={'status':'local terminology review proposals only; not applied; not linguistic certification','source':'Verified official Minecraft 26.4 locale assets; exact English label match with manually selected analogous UI context. Short conventional labels only. Alternatives may be equally valid.','notes':'Undo and Support excluded because the matching vanilla key has a different context. Unit formatting intentionally retained. No public assets or experimental test archives modified.','totals':summary,'results':result}
(P/'review-pending/vanilla-terminology-review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary))
