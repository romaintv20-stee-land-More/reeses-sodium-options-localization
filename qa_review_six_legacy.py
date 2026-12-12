from pathlib import Path
import inspect
import qa_review_six_121 as old
P=Path(__file__).resolve().parent
source=inspect.getsource(old.setup)
mark=" source=inspect.getsource(base.sodium)"
idx=source.index(" req={");end=source.index(mark,idx)
source=source[:idx]+""" req={'1.19.4':'0.4.10+build.24','1.19.3':'0.4.9+build.23','1.19.2':'0.4.4+build.18','1.19.1':'0.4.4+build.18','1.19':'0.4.4+build.18','1.18.2':'0.4.1+build.15','1.17.1':'0.3.4+build.13','1.16.5':'0.2.0+build.4'}[mc]
"""+source[end:]
source=source.replace(" if keys==3 and mc!='1.21.11':"," if True:")
source=source.replace("net.caffeinemc.mods.sodium.client.gui.SodiumGameOptionPages","me.jellysquid.mods.sodium.client.gui.SodiumGameOptionPages")
source=source.replace("probe=probe.replace('setScreenAndShow','setScreen')","probe=probe.replace('setScreenAndShow','setScreen').replace('++rsoqa$ticks<30','++rsoqa$ticks<180').replace(\"'21','-cp'\",\"'17','-cp'\").replace('JAVA_21','JAVA_17')")
source=source.replace(" mappings=Path.home()/'.gradle/caches/neoformruntime/artifacts'/f'minecraft_{mc}_client_mappings.txt'"," mappings=P/'upstream/game-metadata'/f'{mc}-client-mappings.txt'")
source=source.replace("  for cls,member,n in [(mcclass", "  if mc!='1.19.4':\n   probe=probe.replace('.getSelected()', '.getSelected().getCode()').replace('java.util.List.of(\"en_us\",locale),info.bidirectional()', 'java.util.List.of(mc.getLanguageManager().getLanguage(\"en_us\"),info)')\n  probe=probe.replace('net.minecraft.client.gui.GuiGraphics','com.mojang.blaze3d.vertex.PoseStack').replace('GuiGraphics graphics','PoseStack graphics')\n  graphics='com.mojang.blaze3d.vertex.PoseStack'\n  for cls,member,n in [(mcclass")
source=source.replace("(li,'bidirectional',0),(cl,'loadFrom',3),","(li,'bidirectional',0),(cl,'loadFrom',3),")
source=source.replace("(langclass,'getOrDefault',1)]:","(langclass,'getOrDefault',1)]:\n   if mc!='1.19.4' and member=='bidirectional':continue\n   if mc!='1.19.4' and member=='loadFrom':n=2")
source=source.replace("  probe=probe.replace('method=\"tick\"'", "  if mc!='1.19.4':probe=probe.replace('.getCode(','.'+'getCode'+'(')\n  probe=probe.replace('method=\"tick\"'")
source=source.replace("method('net.minecraft.client.gui.components.Renderable','render',4)","method('net.minecraft.client.gui.components.Renderable' if mc in ('1.19.3','1.19.4') else 'net.minecraft.client.gui.components.Widget','render',4)")
source=source.replace("method(screen,'tick',0)","('method_25393' if mc=='1.16.5' else method(screen,'tick',0))")
source=source.replace(" g=modern.load(P/'upstream/game-metadata'/f'{mc}.json')"," if mc=='1.16.5':probe=probe.replace('pages.getMethod(\"performance\").invoke(null),','')\n g=modern.load(P/'upstream/game-metadata'/f'{mc}.json')")
ns=dict(old.__dict__);exec(source,ns)
setup=ns['setup']
ns['setup']=setup;exec(inspect.getsource(old.test),ns)
test=ns['test']
if __name__=='__main__':
 import sys,traceback
 for mc in sys.argv[1:]:
  try:test(mc,'fabric')
  except Exception as e:
   print('QA_PREPARATION_ERROR',mc,repr(e),flush=True);traceback.print_exc()
