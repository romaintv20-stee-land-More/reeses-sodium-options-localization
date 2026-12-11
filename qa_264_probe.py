from pathlib import Path
import json,zipfile,hashlib,urllib.request,urllib.parse,shutil,subprocess,os,time,sys,re,base64
P=Path(__file__).resolve().parent
Q=P/'qa-26.4';Q.mkdir(exist_ok=True)
B=Path.home()/'Documents/BeyondMore-QA/26.4-Fabric'
J=Path(r'C:\Program Files\Java\jdk-25.0.3\bin')
matrix=json.loads((P/'build-matrix.json').read_text(encoding='utf-8'))
rows={r['loader']:r for r in matrix['stable'] if r['mc']=='26.4'}
def fetch(url):
 return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'RTV20/translation-QA'}),timeout=30).read()
def sodium(loader,req,mods):
 query=urllib.parse.urlencode({'game_versions':'["26.4"]','loaders':json.dumps([loader])})
 vs=json.loads(fetch('https://api.modrinth.com/v2/project/sodium/version?'+query))
 for v in vs:
  f=next((x for x in v['files'] if x['primary']),v['files'][0])
  cache=Q/'dependencies'/f['filename'];cache.parent.mkdir(exist_ok=True)
  if req not in v['version_number'] and req not in f['filename']:continue
  if not cache.exists():cache.write_bytes(fetch(f['url']))
  assert hashlib.sha512(cache.read_bytes()).hexdigest()==f['hashes']['sha512']
  with zipfile.ZipFile(cache) as z:
   if loader=='fabric':
    ver=json.loads(z.read('fabric.mod.json'))['version']
   else:
    import tomllib
    ver=tomllib.loads(z.read('META-INF/neoforge.mods.toml').decode())['mods'][0]['version']
   if ver!=req:continue
  shutil.copy2(cache,mods/cache.name)
  return cache,{'version':ver,'sha512':f['hashes']['sha512'],'file':f['filename']}
 raise RuntimeError('Exact Sodium dependency not found: '+loader+' '+req)
def make_probe(loader,q,original,addon,sod,cp):
 lang='de_de'
 with zipfile.ZipFile(original) as z:
  en=json.loads(z.read('assets/reeses-sodium-options/lang/en_us.json'))
  path='assets/reeses-sodium-options/lang/'+lang+'.json'
  expected=json.loads(z.read(path)) if path in z.namelist() else {}
 with zipfile.ZipFile(addon) as z:expected.update(json.loads(z.read(path)))
 assert set(expected)==set(en) and len(expected)==91
 all_expected={}
 with zipfile.ZipFile(original) as a,zipfile.ZipFile(addon) as b:
  for path in b.namelist():
   if not re.fullmatch(r'assets/reeses-sodium-options/lang/[^/]+\.json',path):continue
   loc=Path(path).stem
   values=json.loads(a.read(path)) if path in a.namelist() else {}
   values.update(json.loads(b.read(path)))
   assert set(values)==set(en),(loc,len(values))
   all_expected[loc]=values
 assert len(all_expected)==138
 sweep=q/'rsoqa-expected.tsv'
 sweep.write_text(''.join(loc+'\t'+key+'\t'+base64.b64encode(value.encode('utf-8')).decode('ascii')+'\n' for loc,values in sorted(all_expected.items()) for key,value in sorted(values.items())),encoding='utf-8')

 src=q/'probe-src';src.mkdir(exist_ok=True)
 classes=q/'probe-classes';classes.mkdir(exist_ok=True)
 def js(s):return json.dumps(s,ensure_ascii=True)
 table='\n'.join('check('+js(k)+','+js(v)+');' for k,v in sorted(expected.items()))
 (src/'TitleProbe.java').write_text('''package rtv20.rsoqa;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.locale.Language;
@Mixin(TitleScreen.class)
public abstract class TitleProbe {
 @Unique private int rsoqa$ticks;
 @Unique private static boolean rsoqa$started;
 @Unique private static int rsoqa$checked;
 @Unique private static int rsoqa$bad;
 @Unique private static void check(String key,String expected){
  String actual=Language.getInstance().getOrDefault(key);
  rsoqa$checked++;
  if(!actual.equals(expected)){rsoqa$bad++;System.out.println("RSOQA_MISMATCH "+key+" actual="+actual+" expected="+expected);}
 }
 @Inject(method="tick",at=@At("TAIL"))
 private void rsoqa$run(CallbackInfo ci){
  if(rsoqa$started || ++rsoqa$ticks<30)return;
  rsoqa$started=true;
  try {
   Minecraft mc=Minecraft.getInstance();
   System.out.println("RSOQA_LANGUAGE "+mc.getLanguageManager().getSelected());
   '''+table+'''
   System.out.println("RSOQA_TRANSLATIONS "+rsoqa$checked+" mismatches="+rsoqa$bad);
   if(rsoqa$bad!=0)return;
   int localeCount=0, total=0, mismatch=0;
   String last="";
   net.minecraft.locale.Language loaded=null;
   for(String line:java.nio.file.Files.readAllLines(java.nio.file.Path.of('''+js(str(sweep))+'''),java.nio.charset.StandardCharsets.UTF_8)){
    String[] row=line.split("\\t",3);
    String locale=row[0];
    if(!locale.equals(last)){
     var info=mc.getLanguageManager().getLanguage(locale);
     if(info==null)throw new IllegalStateException("Missing locale "+locale);
     loaded=net.minecraft.client.resources.language.ClientLanguage.loadFrom(mc.getResourceManager(),java.util.List.of("en_us",locale),info.bidirectional());
     localeCount++;last=locale;
    }
    String want=new String(java.util.Base64.getDecoder().decode(row[2]),java.nio.charset.StandardCharsets.UTF_8);
    String actual=loaded.getOrDefault(row[1]);
    total++;
    if(!actual.equals(want)){
     mismatch++;
     System.out.println("RSOQA_SWEEP_MISMATCH "+locale+" "+row[1]+" actual="+actual+" expected="+want);
    }
   }
   System.out.println("RSOQA_SWEEP locales="+localeCount+" keys="+total+" mismatches="+mismatch);
   if(mismatch!=0)return;

   Class<?> c=Class.forName("me.flashyreese.mods.reeses_sodium_options.client.gui.SodiumVideoOptionsScreen");
   Screen sc=(Screen)c.getConstructor(Screen.class).newInstance((Screen)(Object)this);
   mc.setScreenAndShow(sc);
   System.out.println("RSOQA_SCREEN_OPEN "+sc.getClass().getName());
  }catch(Throwable ex){System.out.println("RSOQA_ERROR "+ex);ex.printStackTrace();}
 }
}
''',encoding='utf-8')
 (src/'RenderProbe.java').write_text('''package rtv20.rsoqa;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import net.minecraft.client.gui.GuiGraphicsExtractor;
@Mixin(targets="me.flashyreese.mods.reeses_sodium_options.client.gui.SodiumVideoOptionsScreen")
public abstract class RenderProbe {
 @Unique private int rsoqa$frames;
 @Inject(method="extractRenderState",at=@At("TAIL"),remap=false)
 private void rsoqa$render(GuiGraphicsExtractor graphics,CallbackInfo ci){
  if(++rsoqa$frames==60){
   try {
    Object tab=getClass().getMethod("rso$getSelectedTabKey").invoke(this);
    System.out.println("RSOQA_SCREEN_RENDERED frames=60 selected="+tab);
   }catch(Throwable ex){System.out.println("RSOQA_ERROR "+ex);}
  }
 }
}
''',encoding='utf-8')
 source=[str(src/'TitleProbe.java'),str(src/'RenderProbe.java')]
 extras={}
 if loader=='neoforge':
  root=Path.home()/'.gradle/caches/modules-2/files-2.1'
  cp+=list((root/'net.neoforged.fancymodloader/loader/13.0.0').rglob('loader-13.0.0.jar'))+list((root/'net.neoforged/mergetool/2.0.0').rglob('*-api.jar'))
  (src/'ProbeMod.java').write_text('package rtv20.rsoqaloader;\nimport net.neoforged.fml.common.Mod;\nimport net.neoforged.api.distmarker.Dist;\n@Mod(value="rsoqa_probe",dist=Dist.CLIENT)\npublic final class ProbeMod {}\n',encoding='utf-8')
  source.append(str(src/'ProbeMod.java'))
  extras['META-INF/neoforge.mods.toml']=b'modLoader="javafml"\nloaderVersion="*"\nlicense="MIT"\n[[mods]]\nmodId="rsoqa_probe"\nversion="1.0.0"\ndisplayName="RSO QA Probe"\n[[mixins]]\nconfig="rsoqa.mixins.json"\n'
 else:
  extras['fabric.mod.json']=json.dumps({'schemaVersion':1,'id':'rsoqa_probe','version':'1.0.0','name':'RSO QA Probe','environment':'client','mixins':['rsoqa.mixins.json']}).encode()
 extras['rsoqa.mixins.json']=json.dumps({'required':True,'package':'rtv20.rsoqa','compatibilityLevel':'JAVA_21','client':['TitleProbe','RenderProbe'],'injectors':{'defaultRequire':1}}).encode()
 subprocess.run([str(J/'javac.exe'),'-proc:none','--release','25','-cp',os.pathsep.join(map(str,cp+[original,sod])),'-d',str(classes)]+source,check=True)
 probe=(q if loader=='fabric' else q/'run')/'mods/rsoqa-probe.jar'
 with zipfile.ZipFile(probe,'w',zipfile.ZIP_DEFLATED) as z:
  for f in classes.rglob('*.class'):z.write(f,f.relative_to(classes).as_posix())
  for n,b in extras.items():z.writestr(n,b)
 return len(expected)
def prepare(loader):
 q=Q/loader;q.mkdir(exist_ok=True)
 run=q if loader=='fabric' else q/'run'
 mods=run/'mods';mods.mkdir(parents=True,exist_ok=True)
 # Dedicated QA directories only; never mutate other project profiles.
 row=rows[loader];addon=P/'build-preview'/row['output']
 assert hashlib.sha256(addon.read_bytes()).hexdigest()==row['sha256']
 a=json.loads((P/'upstream/backports'/f"{row['id']}.json").read_text(encoding='utf-8'))
 orig=P/'upstream/backports'/f"{row['id']}.jar";assert hashlib.sha512(orig.read_bytes()).hexdigest()==a['sha512']
 shutil.copy2(addon,mods/addon.name);shutil.copy2(orig,mods/('rso-upstream-'+row['id']+'.jar'))
 req='0.9.4+mc26.4'
 sod,dep=sodium(loader,req,mods)
 args=(B/'java-client.args').read_text(encoding='utf-8')
 cp=[Path(x) for x in args.splitlines()[args.splitlines().index('"-cp"')+1].strip('"').split(';')]
 assert all(f.exists() for f in cp)
 if loader=='fabric':
  # Fabric API from the verified existing test profile, if needed by Sodium.
  shutil.copy2(next((B/'run/mods').glob('fabric-api-*.jar')),mods)
  args=args.replace(str(B).replace('\\','/')+'/run',str(run).replace('\\','/')).replace(str(B).replace('\\','/')+'/natives',str(q/'natives').replace('\\','/')).replace('BNMFabricQA','RSOQA').replace('-Xmx6G','-Xmx2G')
  (q/'java-client.args').write_text(args,encoding='utf-8')
  cmd=[str(J/'java.exe'),'@'+str(q/'java-client.args')]
 else:
  donor=P/'../three-addon-update-dec11/qa-neoforge-26.4'
  for n in ('settings.gradle','gradle.properties','build.gradle'):shutil.copy2(donor/n,q/n)
  gradle=P/'../build-tools/gradle-9.4.1/bin/gradle.bat'
  if not gradle.exists():gradle=next((P/'../build-tools/gradle-9.4.1').rglob('gradle.bat'))
  cmd=['cmd.exe','/d','/c',str(gradle),'--offline','--no-daemon','runClient']
 (run/'options.txt').write_text('onboardAccessibility:false\npauseOnLostFocus:false\nlang:de_de\nfullscreen:false\n',encoding='utf-8')
 count=make_probe(loader,q,orig,addon,sod,cp)
 return q,run,cmd,{'loader':loader,'mc':'26.4','addon_sha256':row['sha256'],'upstream_sha512':a['sha512'],'sodium':dep,'expected_keys':count,'locale':'de_de'}
def test(loader):
 q,run,cmd,result=prepare(loader)
 print('QA_PREPARED',loader,flush=True)
 env=os.environ.copy();env['ALSOFT_DRIVERS']='null';env['JAVA_HOME']=str(J.parent)
 log=q/'console.log';start=time.monotonic();status='timeout';markers={}
 with log.open('wb') as out:
  proc=subprocess.Popen(cmd,cwd=q,env=env,stdout=out,stderr=subprocess.STDOUT)
  try:
   while time.monotonic()-start<240:
    s=log.read_text(encoding='utf-8',errors='replace')
    markers={'language':'RSOQA_LANGUAGE de_de' in s,'translations':'RSOQA_TRANSLATIONS 91 mismatches=0' in s,'screen_open':'RSOQA_SCREEN_OPEN' in s,'rendered':'RSOQA_SCREEN_RENDERED frames=60' in s,'sweep':'RSOQA_SWEEP locales=138 keys=12558 mismatches=0' in s,'error':any(x in s for x in ['RSOQA_ERROR','RSOQA_MISMATCH','RSOQA_SWEEP_MISMATCH','Incompatible mods found','Crash report saved','Mixin apply for mod','Unreported exception thrown!','OutOfMemoryError','Could not execute entrypoint'])}
    if markers['error']:status='test_failed';break
    if all(markers[k] for k in ('language','translations','screen_open','rendered','sweep')):status='translation_and_gui_pass';break
    if proc.poll() is not None:status='process_exited';break
    time.sleep(2)
  finally:
   if proc.poll() is None:
    # Terminate only this isolated process tree, never arbitrary Java processes.
    subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,timeout=15)
    try:proc.wait(timeout=10)
    except subprocess.TimeoutExpired:proc.terminate()
 result.update(status=status,markers=markers,elapsed_seconds=round(time.monotonic()-start,1),exit_code=proc.poll(),scope='91 German values checked in active client; 12558 values across 138 dictionaries checked using ClientLanguage.loadFrom and live resource manager; actual RSO screen rendered; no native linguistic review')
 (q/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print('QA_RESULT',json.dumps(result),flush=True)
 if status!='translation_and_gui_pass':
  print(log.read_text(encoding='utf-8',errors='replace')[-6000:],flush=True)
if __name__=='__main__':
 for l in sys.argv[1:] or ['fabric','neoforge']:
  try:test(l)
  except Exception as e:print('QA_PREPARATION_ERROR',l,repr(e),flush=True)
