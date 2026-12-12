from pathlib import Path
import json,zipfile,hashlib,shutil,subprocess,os,time,sys,re,inspect
import qa_modern_batch as modern
import qa_264_probe as base
P=Path(__file__).resolve().parent
Q=P/'qa-review-six'/'runtime-121';Q.mkdir(parents=True,exist_ok=True)
modern.Q=Q
base.Q=Q
A=modern.A
matrix=json.loads(json.dumps(modern.matrix))
B=P/'qa-review-six'/'experimental-backports'
report=json.loads((B/'report.json').read_text(encoding='utf-8'))
entries={(r['mc'],r['loader']):r for r in report['rows']}
for row in matrix['stable']:
 item=entries.get((row['mc'],row['loader']))
 if not item:continue
 row['output']=item['experimental_file']
 row['sha256']=item['experimental_sha256']
 row['language_files']=len([n for n in zipfile.ZipFile(B/row['output']).namelist() if n.startswith('assets/reeses-sodium-options/lang/') and n.endswith('.json')])
def setup(mc,loader):
 row=next(r for r in matrix['stable'] if r['mc']==mc and r['loader']==loader)
 a=modern.load(P/'upstream/backports'/f"{row['id']}.json")
 keys=len(a['languages']['en_us']);locales=row['language_files']
 donor=A/('historical-wave1/qa-fabric-'+mc if mc in ('1.21.11','1.21.1') else 'compatibility-wave3/qa-fabric-'+mc)
 args=[json.loads(l) for l in (donor/'java-args.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
 fcp=[Path(x) for x in args[args.index('-cp')+1].split(';')]
 q=Q/(mc+'-'+loader);q.mkdir(exist_ok=True)
 run=q/'run' if loader=='neoforge' else q
 mods=run/'mods';mods.mkdir(parents=True,exist_ok=True)
 addon=B/row['output']
 orig=P/'upstream/backports'/f"{row['id']}.jar"
 assert hashlib.sha256(addon.read_bytes()).hexdigest()==row['sha256']
 assert hashlib.sha512(orig.read_bytes()).hexdigest()==a['sha512']
 shutil.copy2(addon,mods/addon.name);shutil.copy2(orig,mods/('rso-upstream-'+row['id']+'.jar'))
 # Exact upstream Sodium release, verified by hash and metadata.
 req={'1.21.11':'0.8.15+mc1.21.11','1.21.10':'0.7.3+mc1.21.10','1.21.9':'0.7.3+mc1.21.10','1.21.8':'0.7.3+mc1.21.8','1.21.7':'0.6.13+mc1.21.6','1.21.6':'0.6.13+mc1.21.6','1.21.5':'0.6.13+mc1.21.5','1.21.4':'0.6.13+mc1.21.4','1.21.3':'0.6.13+mc1.21.3','1.21.2':'0.6.13+mc1.21.3','1.21.1':'0.8.15+mc1.21.1','1.21':'0.6.13+mc1.21.1'}[mc]
 if mc=='1.21.1' and loader=='quilt':req='0.6.13+mc1.21.1'
 if mc=='1.21.2' and loader=='neoforge':req='0.6.0-beta.5+mc1.21.3'
 source=inspect.getsource(base.sodium).replace("'[\"26.4\"]'",repr(json.dumps([mc])))
 ns=dict(base.__dict__);exec(source,ns)
 sod,dep=ns['sodium']('neoforge' if loader=='neoforge' else 'fabric',req,mods)
 probe=inspect.getsource(base.make_probe).replace('len(expected)==91',f'len(expected)=={keys}').replace('len(all_expected)==138',f'len(all_expected)=={locales}')
 probe=probe.replace('GuiGraphicsExtractor','GuiGraphics').replace('method="extractRenderState"','method="render"').replace('GuiGraphics graphics,CallbackInfo ci','GuiGraphics graphics,int mouseX,int mouseY,float delta,CallbackInfo ci').replace("'25','-cp'","'21','-cp'")
 probe=probe.replace('setScreenAndShow','setScreen')
 probe=probe.replace('Object tab=getClass().getMethod("rso$getSelectedTabKey").invoke(this);','Object tab=getClass().getName();')
 if keys==3 and mc!='1.21.11':
  probe=probe.replace('Class<?> c=Class.forName("me.flashyreese.mods.reeses_sodium_options.client.gui.SodiumVideoOptionsScreen");','Class<?> c=Class.forName("me.flashyreese.mods.reeses_sodium_options.client.gui.SodiumVideoOptionsScreen"); Class<?> pages=Class.forName("net.caffeinemc.mods.sodium.client.gui.SodiumGameOptionPages"); java.util.List<?> opts=java.util.List.of(pages.getMethod("general").invoke(null),pages.getMethod("quality").invoke(null),pages.getMethod("performance").invoke(null),pages.getMethod("advanced").invoke(null));')
  probe=probe.replace('c.getConstructor(Screen.class).newInstance((Screen)(Object)this)','c.getConstructor(Screen.class,java.util.List.class).newInstance((Screen)(Object)this,opts)')
 g=modern.load(P/'upstream/game-metadata'/f'{mc}.json')
 official=[p for p in fcp if p.is_file() and p.stat().st_size>10000000 and hashlib.sha1(p.read_bytes()).hexdigest()==g['client_sha1']]
 assert official
 cp=[p for p in fcp if p not in official]
 if loader=='neoforge':
  nd=P.parent/'jei-runtime-12111-stable' if mc=='1.21.11' else A/(('historical-wave1/qa-' if mc=='1.21.1' else 'compatibility-wave3/qa-')+mc)
  nf=row['neoforge_compile_version']
  art=nd/'build/moddev/artifacts'/f'neoforge-{nf}.jar';assert art.exists(),art
  cp.append(art)
  for n in ('settings.gradle','gradle.properties'):
   src=nd/n if (nd/n).exists() else modern.nf_donor/n
   shutil.copy2(src,q/n)
  script=(nd/'build.gradle').read_text(encoding='utf-8')
  # Remove any test-specific dependency/source customization from donor, use minimal project.
  plugin=re.search(r"id 'net.neoforged.moddev' version '([^']+)'",script)
  assert plugin,script[:500]
  if mc=='1.21.1':nf='21.1.262'
  (q/'build.gradle').write_text("plugins { id 'java-library'; id 'net.neoforged.moddev' version '"+plugin[1]+"' }\njava.toolchain.languageVersion = JavaLanguageVersion.of(21)\nneoForge { version = '"+nf+"'; runs { client { client(); gameDirectory = project.file('run'); jvmArgument '-Xmx2G' } } }\n",encoding='utf-8')
  gradle=next((P.parent/'build-tools/gradle-9.4.1').rglob('gradle.bat'))
  cmd=['cmd.exe','/d','/c',str(gradle)]+([] if mc=='1.21.1' else ['--offline'])+['--no-daemon','runClient']
  lv=row['fml_compile_version']
  probe=probe.replace('loader/13.0.0','loader/'+lv).replace('loader-13.0.0.jar','loader-'+lv+'.jar')
  cfg=run/'config';cfg.mkdir(exist_ok=True)
  shutil.copy2(P/'qa-modern/26.2-neoforge/run/config/neoforge-client.toml',cfg/'neoforge-client.toml')
 else:
  # Translate named probe symbols to the exact official/intermediary mappings.
  mappings=Path.home()/'.gradle/caches/neoformruntime/artifacts'/f'minecraft_{mc}_client_mappings.txt'
  tiny=next(p for p in fcp if p.name==f'intermediary-{mc}.jar')
  with zipfile.ZipFile(tiny) as z:ts=[l.split('\t') for l in z.read('mappings/mappings.tiny').decode().splitlines()]
  classes={r[1]:r[2].replace('/','.') for r in ts if r[0]=='CLASS'}
  methods={(r[1],r[2],r[3]):r[4] for r in ts if r[0]=='METHOD'}
  names={};members={};cur=None
  for line in mappings.read_text(encoding='utf-8').splitlines():
   if line.startswith('#'):continue
   if not line.startswith(' '):
    if ' -> ' in line:cur,obf=line.rstrip(':').split(' -> ');names[cur]=obf.replace('.','/')
   elif cur:
    m=re.match(r'\s*(?:\d+:\d+:)?(\S+) (\w+)\(([^)]*)\) -> (\S+)$',line)
    if m:members.setdefault((cur,m[2]),[]).append((m[1],m[3],m[4]))
  prim={'void':'V','boolean':'Z','byte':'B','char':'C','short':'S','int':'I','long':'J','float':'F','double':'D'}
  def desc(n):
   if n.endswith('[]'):return '['+desc(n[:-2])
   return prim.get(n) or 'L'+names.get(n,n.replace('.','/'))+';'
  def method(cls,name,n):
   ms=[(ret,params,obf) for ret,params,obf in members.get((cls,name),[]) if (len(params.split(',')) if params else 0)==n]
   got={methods[(names[cls],'('+''.join(desc(v) for v in params.split(',') if v)+')'+desc(ret),obf)] for ret,params,obf in ms if (names[cls],'('+''.join(desc(v) for v in params.split(',') if v)+')'+desc(ret),obf) in methods}
   if len(got)!=1:raise RuntimeError(('mapping',mc,cls,name,ms,got))
   return next(iter(got))
  mcclass='net.minecraft.client.Minecraft';langclass='net.minecraft.locale.Language'
  lm='net.minecraft.client.resources.language.LanguageManager';cl='net.minecraft.client.resources.language.ClientLanguage';li='net.minecraft.client.resources.language.LanguageInfo';title='net.minecraft.client.gui.screens.TitleScreen';screen='net.minecraft.client.gui.screens.Screen';graphics='net.minecraft.client.gui.GuiGraphics'
  for cls,member,n in [(mcclass,'getLanguageManager',0),(mcclass,'getResourceManager',0),(mcclass,'setScreen',1),(lm,'getSelected',0),(lm,'getLanguage',1),(li,'bidirectional',0),(cl,'loadFrom',3),(langclass,'getOrDefault',1)]:
   probe=probe.replace('.'+member+'(','.'+method(cls,member,n)+'(')
  probe=probe.replace('Minecraft.getInstance()','Minecraft.'+method(mcclass,'getInstance',0)+'()').replace('Language.getInstance()','Language.'+method(langclass,'getInstance',0)+'()')
  probe=probe.replace('method="tick"','method="'+method(screen,'tick',0)+'"').replace('method="render"','method="'+method('net.minecraft.client.gui.components.Renderable','render',4)+'"')
  # Replace fully qualified class names, then the simple names used in Java.
  for cls in (mcclass,langclass,lm,cl,li,title,screen,graphics):
   mapped=classes[names[cls]]
   probe=probe.replace(cls,mapped)
   probe=re.sub(r'\b'+re.escape(cls.split('.')[-1])+r'\b',mapped.split('.')[-1],probe)
  inter=next((donor/'.fabric/remappedJars').glob('*/client-intermediary.jar'));cp.append(inter)
  if loader=='quilt':
   qdon=P.parent/'modmenu-translation-expansion/consolidated-candidates-dec6'/('qa-quilt-'+mc)
   if (qdon/'java-args.txt').exists():
    args=[json.loads(l) for l in (qdon/'java-args.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    donor=qdon
   else:
    # Construct an isolated Quilt launch from exact Fabric client libraries and the
    # already tested Quilt 0.30.2 launcher; only the mapping archives change.
    template=qdon.parent/'qa-quilt-1.21.7'
    qa=[json.loads(l) for l in (template/'java-args.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
    qcp=[Path(x) for x in qa[qa.index('-cp')+1].split(';')]
    qinter=next(i for i,x in enumerate(qcp) if x.name=='intermediary-1.21.7.jar')
    finter=next(i for i,x in enumerate(fcp) if x.name==f'intermediary-{mc}.jar')
    fl=next(i for i,x in enumerate(fcp) if x.name.startswith('fabric-loader-'))
    hashed=next(x for x in qcp if x.name=='hashed-1.21.7.jar')
    target=hashed.parent.parent/mc/f'hashed-{mc}.jar'
    assert target.exists(),target
    loadercp=[target if x==hashed else fcp[finter] if i==qinter else x for i,x in enumerate(qcp[:qinter+1])]
    newcp=loadercp+fcp[fl+1:]
    assert all(x.exists() for x in newcp)
    assert any(hashlib.sha1(x.read_bytes()).hexdigest()==g['client_sha1'] for x in official if x in newcp)
    args[args.index('-cp')+1]=';'.join(map(str,newcp))
    idx=next(i for i,x in enumerate(args) if x.endswith('.KnotClient'))
    args[idx]='org.quiltmc.loader.impl.launch.knot.KnotClient'
    print('QA_QUILT_PROFILE',mc,'quilt-loader-0.30.2',flush=True)
  args=[x.replace(str(donor.resolve()),str(q.resolve())).replace(donor.resolve().as_posix(),q.resolve().as_posix()) if x.startswith(('-Djava.library.path=','-Djna.tmpdir=','-Dorg.lwjgl.system.SharedLibraryExtractPath=','-Dio.netty.native.workdir=')) else x for x in args]
  args[args.index('--gameDir')+1]=str(run)
  args[args.index('--username')+1]='RSOQA'
  for i,x in enumerate(args):
   if x.startswith('-Xmx'):args[i]='-Xmx2G'
  (q/'java-client.args').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in args)+'\n',encoding='utf-8')
  cmd=[str(base.J/'java.exe'),'@'+str(q/'java-client.args')]
 (run/'options.txt').write_text('onboardAccessibility:false\npauseOnLostFocus:false\nlang:de_de\nfullscreen:false\n',encoding='utf-8')
 ns=dict(base.__dict__);exec(probe,ns)
 n=ns['make_probe']('neoforge' if loader=='neoforge' else 'fabric',q,orig,addon,sod,cp)
 return q,cmd,{'mc':mc,'loader':loader,'addon_sha256':row['sha256'],'upstream_sha512':a['sha512'],'sodium':dep,'expected_keys':n,'expected_locales':locales,'expected_comparisons':keys*locales,'locale':'de_de','runtime_profile':'isolated '+loader,'qa_configuration_note':'NeoForge warning UI disabled only in isolated test profile' if loader=='neoforge' else 'Official client with intermediary-mapped test probe'}
def test(mc,loader):
 source=inspect.getsource(modern.test)
 row=next(r for r in matrix['stable'] if r['mc']==mc and r['loader']==loader)
 a=modern.load(P/'upstream/backports'/f"{row['id']}.json")
 keys=len(a['languages']['en_us']);locales=row['language_files']
 source=source.replace('RSOQA_TRANSLATIONS 91 mismatches=0',f'RSOQA_TRANSLATIONS {keys} mismatches=0').replace('RSOQA_SWEEP locales=138 keys=12558 mismatches=0',f'RSOQA_SWEEP locales={locales} keys={keys*locales} mismatches=0').replace('Live resource manager, 138 locale dictionaries','Live resource manager, '+str(locales)+' locale dictionaries')
 ns=dict(modern.__dict__);ns['setup']=setup;exec(source,ns);ns['test'](mc,loader)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  mc,loader=arg.rsplit('-',1)
  try:test(mc,loader)
  except Exception as e:
   import traceback
   print('QA_PREPARATION_ERROR',mc,loader,repr(e),flush=True);traceback.print_exc()
