from pathlib import Path
import inspect
import qa_review_six_121 as old
P=Path(__file__).resolve().parent
source=inspect.getsource(old.setup)
mark=" source=inspect.getsource(base.sodium)"
idx=source.index(" req={");end=source.index(mark,idx)
source=source[:idx]+""" req={'1.20':'0.4.10+build.27','1.20.1':'0.5.13+mc1.20.1','1.20.2':'0.5.5','1.20.3':'0.5.8+mc1.20.4','1.20.4':'0.5.8+mc1.20.4','1.20.5':'0.5.8+mc1.20.6','1.20.6':'0.5.11+mc1.20.6'}[mc]
"""+source[end:]
source=source.replace(" if keys==3 and mc!='1.21.11':"," if True:")
source=source.replace("net.caffeinemc.mods.sodium.client.gui.SodiumGameOptionPages","me.jellysquid.mods.sodium.client.gui.SodiumGameOptionPages")
source=source.replace("probe=probe.replace('setScreenAndShow','setScreen')","probe=probe.replace('setScreenAndShow','setScreen').replace('++rsoqa$ticks<30','++rsoqa$ticks<180')")
source=source.replace(" mappings=Path.home()/'.gradle/caches/neoformruntime/artifacts'/f'minecraft_{mc}_client_mappings.txt'"," mappings=P/'upstream/game-metadata'/f'{mc}-client-mappings.txt'")
source=source.replace(" g=modern.load(P/'upstream/game-metadata'/f'{mc}.json')"," g=modern.load(P/'upstream/game-metadata'/f'{mc}.json')\n if g['java']==17:probe=probe.replace(\"'21','-cp'\",\"'17','-cp'\").replace('JAVA_21','JAVA_17')")
# Old class constructors are the same in these releases, independent of dictionary size.
# Keep the original QA profiles and scripts intact.
ns=dict(old.__dict__)
exec(source,ns)
setup=ns['setup']
test_source=inspect.getsource(old.test)
ns['setup']=setup
exec(test_source,ns)
test=ns['test']
if __name__=='__main__':
 import sys,traceback
 for arg in sys.argv[1:]:
  mc,loader=arg.rsplit('-',1)
  try:test(mc,loader)
  except Exception as e:
   print('QA_PREPARATION_ERROR',mc,loader,repr(e),flush=True);traceback.print_exc()
