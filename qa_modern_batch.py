from pathlib import Path
import json,zipfile,hashlib,shutil,subprocess,os,time,sys,re,inspect
import qa_264_probe as base
P=Path(__file__).resolve().parent
Q=P/'qa-modern';Q.mkdir(exist_ok=True)
J=base.J
matrix=json.loads((P/'build-matrix.json').read_text(encoding='utf-8'))
F=P.parent/'three-addon-update-dec11'
A=P.parent/'appleskin-translation-expansion'
donors={'26.3':F/'qa-modmenu-26.3-fabric-retry1','26.2':F/'qa-modmenu-26.2-fabric','26.1.2':A/'historical-wave1/qa-fabric-26.1.2'}
nf_donor=F/'qa-neoforge-26.4'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def setup(mc,loader):
 row=next(r for r in matrix['stable'] if r['mc']==mc and r['loader']==loader)
 q=Q/(mc+'-'+loader);q.mkdir(exist_ok=True)
 run=q if loader=='fabric' else q/'run'
 mods=run/'mods';mods.mkdir(parents=True,exist_ok=True)
 addon=P/'build-preview'/row['output']
 orig=P/'upstream/backports'/f"{row['id']}.jar"
 a=load(orig.with_suffix('.json'))
 assert hashlib.sha256(addon.read_bytes()).hexdigest()==row['sha256']
 assert hashlib.sha512(orig.read_bytes()).hexdigest()==a['sha512']
 shutil.copy2(addon,mods/addon.name);shutil.copy2(orig,mods/('rso-upstream-'+row['id']+'.jar'))
 donor=donors[mc].resolve()
 args=[json.loads(l) for l in (donor/'java-args.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
 cp=[Path(x) for x in args[args.index('-cp')+1].split(';')]
 assert all(f.exists() for f in cp),[str(f) for f in cp if not f.exists()]
 # Check classpath contains the matching official client.
 g=load(P/'upstream/game-metadata'/f'{mc}.json')
 official=[f for f in cp if f.is_file() and f.stat().st_size>10000000 and hashlib.sha1(f.read_bytes()).hexdigest()==g['client_sha1']]
 assert official,'Exact game client not found in donor classpath'
 base.Q=Q
 # Reuse tested dependency resolver with explicit Minecraft version.
 s=inspect.getsource(base.sodium).replace("'[\"26.4\"]'",repr(json.dumps([mc])))
 ns=dict(base.__dict__);exec(s,ns)
 sod,dep=ns['sodium'](loader,'0.9.4+mc'+mc,mods)
 if loader=='fabric':
  # Redirect only writable game/native directories.
  args=[x.replace(str(donor),str(q)).replace(donor.as_posix(),q.as_posix()) if x.startswith(('-Djava.library.path=','-Djna.tmpdir=','-Dorg.lwjgl.system.SharedLibraryExtractPath=','-Dio.netty.native.workdir=')) else x for x in args]
  args[args.index('--gameDir')+1]=str(run)
  args[args.index('--username')+1]='RSOQA'
  for i,x in enumerate(args):
   if x.startswith('-Xmx'):args[i]='-Xmx2G'
  (q/'java-client.args').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in args)+'\n',encoding='utf-8')
  cmd=[str(J/'java.exe'),'@'+str(q/'java-client.args')]
 else:
  for n in ('settings.gradle','gradle.properties'):shutil.copy2(nf_donor/n,q/n)
  script=(nf_donor/'build.gradle').read_text(encoding='utf-8').replace('26.4.0.16-beta',row['neoforge_compile_version'])
  (q/'build.gradle').write_text(script,encoding='utf-8')
  gradle=next((P.parent/'build-tools/gradle-9.4.1').rglob('gradle.bat'))
  cmd=['cmd.exe','/d','/c',str(gradle),'--offline','--no-daemon','runClient']
 (run/'options.txt').write_text('onboardAccessibility:false\npauseOnLostFocus:false\nlang:de_de\nfullscreen:false\n',encoding='utf-8')
 # The earlier screen API takes mouse coordinates and delta.
 s=inspect.getsource(base.make_probe).replace('GuiGraphicsExtractor graphics,CallbackInfo ci','GuiGraphicsExtractor graphics,int mouseX,int mouseY,float delta,CallbackInfo ci')
 if loader=='neoforge':
  # The exact FML version and API dependency used in the original build.
  lv=row['fml_compile_version']
  s=s.replace('loader/13.0.0','loader/'+lv).replace('loader-13.0.0.jar','loader-'+lv+'.jar')
 ns=dict(base.__dict__);exec(s,ns)
 n=ns['make_probe'](loader,q,orig,addon,sod,cp)
 return q,cmd,{'mc':mc,'loader':loader,'addon_sha256':row['sha256'],'upstream_sha512':a['sha512'],'sodium':dep,'expected_keys':n,'locale':'de_de','runtime_profile':'isolated '+('production Fabric' if loader=='fabric' else 'NeoForge development')}
def test(mc,loader):
 q,cmd,result=setup(mc,loader);print('QA_PREPARED',mc,loader,flush=True)
 env=os.environ.copy();env['ALSOFT_DRIVERS']='null';env['JAVA_HOME']=str(J.parent)
 log=q/'console.log';start=time.monotonic();status='timeout';markers={}
 with log.open('wb') as out:
  proc=subprocess.Popen(cmd,cwd=q,env=env,stdout=out,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<180:
    s=log.read_text(encoding='utf-8',errors='replace')
    markers={'language':'RSOQA_LANGUAGE de_de' in s,'translations':'RSOQA_TRANSLATIONS 91 mismatches=0' in s,'screen_open':'RSOQA_SCREEN_OPEN' in s,'rendered':'RSOQA_SCREEN_RENDERED frames=60' in s,'sweep':'RSOQA_SWEEP locales=138 keys=12558 mismatches=0' in s,'error':any(x in s for x in ['RSOQA_ERROR','RSOQA_MISMATCH','RSOQA_SWEEP_MISMATCH','Incompatible mods found','Crash report saved','Mixin apply for mod','Unreported exception thrown!','OutOfMemoryError','Could not execute entrypoint'])}
    if markers['error']:status='test_failed';break
    if all(markers[k] for k in ('language','translations','screen_open','rendered','sweep')):status='translation_and_gui_pass';break
    if proc.poll() is not None:status='process_exited';break
    time.sleep(2)
  finally:
   if proc.poll() is None:subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,timeout=15)
   try:proc.wait(timeout=10)
   except subprocess.TimeoutExpired:proc.terminate()
 result.update(status=status,markers=markers,elapsed_seconds=round(time.monotonic()-start,1),exit_code=proc.poll(),evidence=[l[l.index('RSOQA_'):] for l in log.read_text(encoding='utf-8',errors='replace').splitlines() if 'RSOQA_' in l],scope='Live resource manager, 138 locale dictionaries, GUI in German; no linguistic review. Test process intentionally closed on success.')
 dump(q/'result.json',result)
 print('QA_RESULT',mc,loader,status,markers,flush=True)
 if status!='translation_and_gui_pass':print(log.read_text(encoding='utf-8',errors='replace')[-3500:],flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  mc,loader=arg.rsplit('-',1)
  try:test(mc,loader)
  except Exception as e:
   print('QA_PREPARATION_ERROR',mc,loader,repr(e),flush=True)
