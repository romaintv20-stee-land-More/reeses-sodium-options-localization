from pathlib import Path
import json,re,collections,hashlib,shutil
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/n).read_text(encoding='utf-8-sig'))
def dump(n,v):
 p=P/n;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
en=read('source-en_us.json'); keys=list(en); assert len(keys)==91
official=read('upstream/fabric-languages.json')
if (P/'upstream/neoforge-languages.json').exists():assert official==read('upstream/neoforge-languages.json')
assert official['en_us']==en
locales=set(read('minecraft-locales-26.4.json'))
translations={};provenance={}
for filename,langs in [('batch-01-fr-de-it.tsv',['fr_fr','de_de','it_it']),('batch-02-pt-ru-nl.tsv',['pt_br','ru_ru','nl_nl']),('batch-03-ja-ko-pl.tsv',['ja_jp','ko_kr','pl_pl']),('batch-04-zh-tw-tr.tsv',['zh_tw','tr_tr']),('batch-05-sv-da-no.tsv',['sv_se','da_dk','no_no']),('batch-06-cs-sk-hr.tsv',['cs_cz','sk_sk','hr_hr']),('batch-07-fi-hu-ro.tsv',['fi_fi','hu_hu','ro_ro']),('batch-08-id-ms-vi.tsv',['id_id','ms_my','vi_vn']),('batch-09-ca-el-bg.tsv',['ca_es','el_gr','bg_bg']),('batch-10-ar-he-fa.tsv',['ar_sa','he_il','fa_ir']),('batch-11-hi-th-ta.tsv',['hi_in','th_th','ta_in']),('batch-12-af-et-sl.tsv',['af_za','et_ee','sl_si']),('batch-13-lt-lv-sr.tsv',['lt_lt','lv_lv','sr_sp']),('batch-14-mk-sq-gl.tsv',['mk_mk','sq_al','gl_es']),('batch-15-be-nn-is.tsv',['be_by','nn_no','is_is']),('batch-16-eo-az-eu.tsv',['eo_uy','az_az','eu_es']),('batch-17-fil-ka-kn.tsv',['fil_ph','ka_ge','kn_in']),('batch-19-kk-ky-uz.tsv',['kk_kz','ky_kg','uz_uz']),('batch-20-hy-mn-lb.tsv',['hy_am','mn_mn','lb_lu']),('batch-21-cy-ga-gd.tsv',['cy_gb','ga_ie','gd_gb']),('batch-22-oc-ast-fo.tsv',['oc_fr','ast_es','fo_fo']),('batch-23-mt-fy-nds.tsv',['mt_mt','fy_nl','nds_de']),('batch-24-so-jv-lo.tsv',['so_so','jv_id','lo_la']),('batch-25-tt-la-io.tsv',['tt_ru','la_la','io_en']),('batch-26-br-isv-tok.tsv',['br_fr','isv','tok']),('batch-27-yi-vec-szl.tsv',['yi_de','vec_it','szl']),('batch-28-pirate-lolcat-bard.tsv',['en_pt','lol_us','enws']),('batch-29-fur-yo-ig.tsv',['fur_it','yo_ng','ig_ng']),('batch-30-anglish.tsv',['enp']),('batch-32-lzh-bar-cbk.tsv',['lzh','bar','cbk_zam']),('batch-33-ba-hn-li.tsv',['ba_ru','hn_no','li_li']),('batch-34-fra-sxu-brb.tsv',['fra_de','sxu','brb']),('batch-35-haw-lmo-ksh.tsv',['haw_us','lmo','ksh']),('batch-36-go-esan-qcb.tsv',['go_fr','esan','qcb_es']),('batch-37-belatn-ry-hal.tsv',['be_latn','ry_ua','hal_ua']),('batch-38-vro-se-rpr.tsv',['vro','se_no','rpr']),('batch-39-jawi-kw.tsv',['zlm_arab','kw_gb']),('batch-40-sah-cv.tsv',['sah_sah','cv_cu']),('batch-41-jbo.tsv',['jbo_en']),('batch-42-tlh.tsv',['tlh_aa']),('batch-43-ovd.tsv',['ovd'])]:
 rows={}
 for line in (P/filename).read_text(encoding='utf-8-sig').splitlines():
  if not line.strip():continue
  i,*vals=line.split('|');i=int(i)
  assert i not in rows and len(vals)==len(langs),(filename,i)
  rows[i]=vals
 assert set(rows)==set(range(len(keys))),(filename,set(range(len(keys)))-set(rows))
 for j,locale in enumerate(langs):
  translations[locale]={k:rows[i][j] for i,k in enumerate(keys)}
  provenance[locale]='ChatGPT-authored full dictionary; upstream keys preserved in generated add-on'
def override(lang,base,replacements=(),edits=None,source=None):
 translations[lang]=dict(base)
 for k,v in translations[lang].items():
  for a,b in replacements:v=v.replace(a,b)
  translations[lang][k]=v
 for i,v in (edits or {}).items():translations[lang][keys[i]]=v
 provenance[lang]=source or 'Regional adaptation of a ChatGPT-authored dictionary; native review pending'
for l in ['fr_ca','fr_ch']:override(l,translations['fr_fr'])
override('de_at',translations['de_de']);override('de_ch',translations['de_de'],[('ß','ss')])
override('nl_be',translations['nl_nl'])
override('zh_hk',translations['zh_tw'],[('捲動軸','滾動條'),('捲動','滾動'),('游標','游標'),('滑桿','滑動桿'),('分頁','分頁'),('按鍵提示','按鍵提示')])
override('pt_pt',translations['pt_br'],[
 ('controle deslizante','cursor'),('controles deslizantes','cursores'),('Controle','Controlo'),('controle','controlo'),('controles','controlos'),
 ('tela','ecrã'),('Tela','Ecrã'),('telas','ecrãs'),('abas','separadores'),('aba ','separador '),('Aba ','Separador '),('Próxima aba','Próximo separador'),('Próxima','Próxima'),
 ('rolagem','deslocamento'),('rolar','deslocar'),('usuário','utilizador'),('padrão','predefinido'),('Pressione','Prima'),('exibidos','apresentados'),('exibidas','apresentadas'),('exibida','apresentada'),('Exibe','Apresenta'),('exibe','apresenta'),('Exibir','Apresentar'),('exibir','apresentar'),('Exibidas','Apresentadas'),('em seu navegador','no navegador'),('Confira','Veja'),('sobreposto','sobreposto'),('Apoie','Apoia'),('seu valor','o seu valor'),('suas dicas','respetivas dicas'),('retornadas','devolvidas'),('esmaecimento','desvanecimento'),('desativadas','desativadas'),('clicar com o botão direito','clicar com o botão direito')],{
  6:'Barra de deslocamento vertical',7:'Barra de deslocamento horizontal',8:'Prima Cima ou Baixo para deslocar',9:'Prima Esquerda ou Direita para deslocar',14:'Editar valor do cursor',20:'Separador anterior',21:'Separador seguinte',25:"Substitui o ecrã de opções do Sodium pelo de Reese's Sodium Options. Quando desativada, apresenta o ecrã predefinido do Sodium. Aplicar esta opção reabre o ecrã.",31:'Versões nos cabeçalhos dos separadores',33:'Modo de recolha dos cabeçalhos',39:'Apresenta as linhas de cabeçalho dos mods quando o modo de recolha está definido como Todos expandidos.',44:'Atraso das sugestões',45:'Controla durante quanto tempo o ponteiro deve permanecer sobre uma opção antes de aparecer a respetiva sugestão.',46:'Identificadores de opções nas sugestões',47:'Apresenta os identificadores das opções na parte superior das respetivas sugestões.',49:'Controla se os botões dos separadores, os controlos de opções e os contornos das sugestões utilizam o tema de cores de cada mod.',50:'Cabeçalhos e etiquetas temáticos',51:'Aplica o tema de cores de cada mod aos cabeçalhos dos separadores, ícones dos mods e etiquetas dos grupos de opções.',52:'Contornos temáticos das sugestões',53:'Aplica o tema de cores de cada mod aos contornos das sugestões das respetivas opções.',55:'Desativa o deslocamento animado do texto dos cabeçalhos dos separadores e o desvanecimento do cursor.',58:'Ajustar cursores com Shift e roda do rato',59:'Permite ajustar os valores dos cursores com a roda do rato enquanto Shift está premido.',61:'Controla o número máximo de opções correspondentes devolvidas pela pesquisa.',75:'Indicações de comandos',76:'Apresenta indicações contextuais dos botões ao usar um comando.',78:'Apresenta o botão para restaurar o valor predefinido nas opções cujo valor atual é diferente do predefinido.',84:'Abre a página Ko-fi de FlashyReese no navegador.',86:'Abre https://flashyreese.me/projects no navegador.',90:'Substitui o ecrã de opções do Sodium para melhorar a experiência do utilizador.'})
# Fill the two newly added author-support strings in the three nearly complete upstream locales.
for l,values in {'es_ar':['Mirá mis otros proyectos','Abre https://flashyreese.me/projects en tu navegador.'],'uk_ua':['Переглянути інші мої проєкти','Відкриває https://flashyreese.me/projects у вашому браузері.'],'zh_cn':['查看我的其他项目','在浏览器中打开 https://flashyreese.me/projects。']}.items():
 override(l,official[l],edits={85:values[0],86:values[1]},source='Official upstream dictionary plus two ChatGPT-authored missing strings')
for l in ['es_es','es_mx','es_cl','es_ec','es_uy','es_ve']:
 repl=[('Presioná','Presiona'),('Apoyá','Apoya'),('Mirá','Mira')]
 if l=='es_uy':repl=[]
 if l=='es_es':repl=[('Presioná','Pulsa'),('Apoyá','Apoya'),('Mirá','Consulta'),('Íconos','Iconos'),('íconos','iconos'),('mouse','ratón'),('joystick','mando'),('Reemplaza','Sustituye'),('pantalla por defecto','pantalla predeterminada')]
 override(l,translations['es_ar'],repl,source='MIT upstream Argentine Spanish adapted regionally by ChatGPT; upstream locale-specific keys preserved')
for l in ['en_au','en_ca','en_gb','en_nz']:
 override(l,en,[('Color','Colour'),('color','colour'),('Behavior','Behaviour'),('behavior','behaviour')],source='English regional spelling adaptation; intentional same-language reuse')
exec((P/'regional_batch_18.py').read_text(encoding='utf-8-sig'))
# Explicitly distinguish rare-language draft coverage from linguistic approval.
for locale in ('mt_mt','fy_nl','nds_de','so_so','jv_id','lo_la','tt_ru','la_la','io_en','br_fr','isv','tok'):
 provenance[locale]='ChatGPT-authored full dictionary; experimental rare-language or constructed-language draft, native/expert review pending'
exec((P/'regional_batch_31.py').read_text(encoding='utf-8-sig'))
for locale in ('lzh','bar','cbk_zam','ba_ru','hn_no','li_li','fra_de','sxu','brb'):
 provenance[locale]='ChatGPT-authored full dictionary; experimental historical, minority or regional language draft; native/expert review pending'
for locale in ('haw_us','lmo','ksh','go_fr','esan','qcb_es','be_latn','ry_ua','hal_ua','vro','se_no','rpr'):
 provenance[locale]='ChatGPT-authored full dictionary; experimental rare, regional or historical language draft; vanilla terminology consulted; native/expert review pending'
for locale in ('zlm_arab','kw_gb','sah_sah','cv_cu'):
 provenance[locale]='ChatGPT-authored full dictionary; experimental rare-language or script adaptation; vanilla terminology consulted; native/expert review pending'
for locale in ('jbo_en','tlh_aa'):
 provenance[locale]='ChatGPT-authored full experimental constructed-language draft; descriptive technical paraphrases, not expert-approved; linguistic review required'
provenance['ovd']='ChatGPT-authored full experimental Övdalian draft; Minecraft terminology and Elfdalian dictionary references consulted; Swedish-influenced technical terms require native review'
def fmt(s):return collections.Counter(re.findall(r'%(?:\d+\$)?[sdf]|%%',s))
out=P/'assets/reeses-sodium-options/lang';out.mkdir(parents=True,exist_ok=True)
report={}
for l,full in sorted(translations.items()):
 assert l in locales and l!='en_us'
 assert set(full)==set(en),(l,set(en)-set(full),set(full)-set(en))
 for k,v in full.items():
  assert isinstance(v,str) and v.strip() and '\ufffd' not in v and fmt(v)==fmt(en[k]),(l,k,v)
  for url in re.findall(r'https?://[^\s]+',en[k]):
   assert url in v,(l,k,url)
 baseline=official.get(l,{})
 missing={k:v for k,v in full.items() if k not in baseline}
 assert not set(missing)&set(baseline)
 assert set(missing)| (set(baseline)&set(en))==set(en)
 dump(f'assets/reeses-sodium-options/lang/{l}.json',missing)
 report[l]={'official_keys':len(set(baseline)&set(en)),'addon_keys':len(missing),'merged_keys':len(en),'source':provenance[l],'native_review':False}
all_report={'minecraft':'26.4','rso_version':'2.2.9','target_locale_codes':len(locales),'english_baseline':1,'complete_non_en_us_codes':len(report),'completed_including_english':len(report)+1,'remaining':sorted(locales-set(report)-{'en_us'}),'missing_entries_supplied':sum(r['addon_keys'] for r in report.values()),'validation':'exact key sets, nonempty strings, placeholders, preserved URLs, UTF-8, no upstream override; no in-game or native-speaker review yet','locales':report}
dump('translation-progress.json',all_report)
print('COMPLETE',len(report),'ENGLISH BASELINE',1,'PENDING',len(all_report['remaining']),'ADDON ENTRIES',all_report['missing_entries_supplied'],flush=True)
print('LOCALES',','.join(sorted(report)),flush=True)
