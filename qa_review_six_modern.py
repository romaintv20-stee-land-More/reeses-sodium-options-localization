from pathlib import Path
import json,zipfile,hashlib,shutil,subprocess,os,time,sys,re,inspect
import qa_modern_batch as modern
import qa_264_probe as base
P=Path(__file__).resolve().parent
Q=P/'qa-review-six'/'runtime-transition';Q.mkdir(parents=True,exist_ok=True)
modern.Q=Q
B=P/'qa-review-six'/'experimental-backports'
report=json.loads((B/'report.json').read_text(encoding='utf-8'))
entries={(r['mc'],r['loader']):r for r in report['rows']}
for row in modern.matrix['stable']:
 item=entries.get((row['mc'],row['loader']))
 if not item:continue
 row['output']=item['experimental_file']
 row['sha256']=item['experimental_sha256']
 with zipfile.ZipFile(B/row['output']) as z:
  row['language_files']=len([n for n in z.namelist() if n.startswith('assets/reeses-sodium-options/lang/') and n.endswith('.json')])
modern.donors.update({mc:modern.A/('compatibility-wave3/qa-fabric-'+mc) for mc in ('26.1','26.1.1','1.21.10')})
modern.donors['1.21.11']=modern.A/'historical-wave1/qa-fabric-1.21.11'
def setup(mc,loader):
 row=next(r for r in modern.matrix['stable'] if r['mc']==mc and r['loader']==loader)
 a=modern.load(P/'upstream/backports'/f"{row['id']}.json")
 keys=len(a['languages']['en_us']);locales=row['language_files']
 source=inspect.getsource(modern.setup).replace("addon=P/'build-preview'/row['output']", "addon=experiment_root/row['output']")
 source=source.replace("'0.9.4+mc'+mc",repr({'26.1':'0.8.9+mc26.1.1','26.1.1':'0.8.9+mc26.1.1','1.21.11':'0.8.15+mc1.21.11'}.get(mc,'0.9.4+mc'+mc)))
 # Each probe checks the audited source's actual key count.
 source=source.replace("s=inspect.getsource(base.make_probe).replace", "s=probe_source.replace")
 probe=inspect.getsource(base.make_probe).replace('len(expected)==91',f'len(expected)=={keys}').replace('len(all_expected)==138',f'len(all_expected)=={locales}')
 # Old RSO does not expose selected-tab introspection. Still require real frame rendering.
 probe=probe.replace('Object tab=getClass().getMethod("rso$getSelectedTabKey").invoke(this);','Object tab=getClass().getName();')
 if mc.startswith('1.21'):
  assert loader=='neoforge'
  probe=probe.replace('GuiGraphicsExtractor','GuiGraphics').replace('method="extractRenderState"','method="render"').replace("'25','-cp'","'21','-cp'")
  # Compile against the exact cached named game artifact for NeoForge (not obfuscated client).
  donor=P.parent/'jei-runtime-12111-stable'
  source=source.replace("for n in ('settings.gradle','gradle.properties'):shutil.copy2(nf_donor/n,q/n)","for n in ('settings.gradle','gradle.properties'):shutil.copy2(nf_donor/n,q/n)")
  source=source.replace("script=(nf_donor/'build.gradle').read_text(encoding='utf-8').replace('26.4.0.16-beta',row['neoforge_compile_version'])","script=(legacy_donor/'build.gradle').read_text(encoding='utf-8')")
  source=source.replace(" n=ns['make_probe'](loader,q,orig,addon,sod,cp)"," cp=[f for f in cp if f not in official]+list((legacy_donor/'build/moddev/artifacts').glob('neoforge-21.11.48.jar'))\n n=ns['make_probe'](loader,q,orig,addon,sod,cp)")
  source=source.replace("GuiGraphicsExtractor graphics,CallbackInfo ci","GuiGraphics graphics,CallbackInfo ci").replace("GuiGraphicsExtractor graphics,int mouseX,int mouseY,float delta,CallbackInfo ci","GuiGraphics graphics,int mouseX,int mouseY,float delta,CallbackInfo ci")
  ns_extra={'legacy_donor':donor}
 else:ns_extra={}
 # Only suppress known dependency warning dialog in isolated NeoForge test directory.
 cfg=Q/(mc+'-'+loader)/'run/config'
 if loader=='neoforge':
  cfg.mkdir(parents=True,exist_ok=True)
  donor_cfg=P/'qa-modern/26.2-neoforge/run/config/neoforge-client.toml'
  shutil.copy2(donor_cfg,cfg/'neoforge-client.toml')
 ns=dict(modern.__dict__);ns.update(ns_extra);ns['probe_source']=probe;ns['experiment_root']=B;exec(source,ns)
 q,cmd,r=ns['setup'](mc,loader)
 if mc.startswith('1.21'):
  # Gradle toolchain picks Java 21 for game; keep build environment unchanged.
  pass
 r['expected_locales']=locales;r['expected_comparisons']=keys*locales
 r['qa_configuration_note']='NeoForge isolated test profile showLoadWarnings=false; dependency warnings remain logged; no JAR modification.'
 return q,cmd,r
def test(mc,loader):
 source=inspect.getsource(modern.test)
 row=next(r for r in modern.matrix['stable'] if r['mc']==mc and r['loader']==loader)
 a=modern.load(P/'upstream/backports'/f"{row['id']}.json")
 keys=len(a['languages']['en_us']);locales=row['language_files']
 source=source.replace('RSOQA_TRANSLATIONS 91 mismatches=0',f'RSOQA_TRANSLATIONS {keys} mismatches=0').replace('RSOQA_SWEEP locales=138 keys=12558 mismatches=0',f'RSOQA_SWEEP locales={locales} keys={keys*locales} mismatches=0').replace('Live resource manager, 138 locale dictionaries','Live resource manager, '+str(locales)+' locale dictionaries')
 ns=dict(modern.__dict__);ns['setup']=setup;exec(source,ns);ns['test'](mc,loader)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  mc,loader=arg.rsplit('-',1)
  try:test(mc,loader)
  except Exception as e:print('QA_PREPARATION_ERROR',mc,loader,repr(e),flush=True)
