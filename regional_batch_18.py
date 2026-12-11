# Loaded by assemble_translations.py before validation.
# Only adapt mutually intelligible standards / alternate writing systems.
# No English fallbacks or unrelated language substitutions.
import re
def script_convert(locale,base,alphabet,special=None):
 def conv(s):
  # Preserve original brand names, URLs and printf tokens. Cyrillic only is converted.
  parts=re.split(r'(https?://\S+|%s|Reese\x27s Sodium Options|Sodium|FlashyReese|Ko-fi|Shift)',s)
  return ''.join(''.join(alphabet.get(ch,ch) for ch in t) if i%2==0 else t for i,t in enumerate(parts))
 translations[locale]={k:conv(v) for k,v in translations[base].items()}
 if special:
  for i,v in special.items(): translations[locale][keys[i]]=v
 provenance[locale]='ChatGPT-authored transliteration of '+base+'; native review pending'
sr=dict(zip('абвгдђежзијклљмнњопрстћуфхцчџш', ['a','b','v','g','d','đ','e','ž','z','i','j','k','l','lj','m','n','nj','o','p','r','s','t','ć','u','f','h','c','č','dž','š']))
sr.update({k.upper():v[0].upper()+v[1:] for k,v in list(sr.items())})
script_convert('sr_cs','sr_sp',sr)
# Serbian Latin and Bosnian adapted from closely related standards, not substituted with unrelated languages.
override('bs_ba',translations['hr_hr'],[
 ('vrijednost','vrijednost'),('trenutač','trenut'),('zaslon','ekran'),('Zaslon','Ekran'),('gumb','dugme'),('Gumb','Dugme'),('gumbi','dugmad'),('Gumbi','Dugmad'),('gumbe','dugmad'),('Gumbe','Dugmad'),('postavki','postavki'),('omogućuje','omogućava'),('Omogućuje','Omogućava'),('određuje','određuje'),('prije','prije'),('kotačić','točkić'),('Kotačić','Točkić'),('točkićem','točkićem'),('pretraži','pretraži')],{
  6:'Uspravna traka za pomjeranje',7:'Vodoravna traka za pomjeranje',8:'Pritisni strelicu gore ili dolje za pomjeranje',9:'Pritisni strelicu lijevo ili desno za pomjeranje',25:"Zamjenjuje ekran postavki Sodiuma ekranom Reese's Sodium Options. Kad je isključeno, prikazuje se zadani ekran Sodiuma. Primjenom ove postavke ekran se ponovo otvara.",49:'Određuje koriste li dugmad kartica, kontrole postavki i okviri opisa temu boja svakog moda.',76:'Prikazuje kontekstualne upute za dugmad pri korištenju kontrolera.',81:'Uvijek prikaži dugmad radnji',82:'Zadržava dugmad za vraćanje zadanog i poništavanje vidljivim kada je njihov preklop omogućen te nedostupne radnje prikazuje kao onemogućene.'})
override('val_es',translations['ca_es'],[('aquesta','esta'),('Aquesta','Esta'),('aquest','este'),('Aquest','Este'),('seves','seues'),('seva','seua'),('aparèixer','aparéixer'),('mostren','mostren')],{
  0:'Busca opcions…',3:'Esta opció no està disponible',25:"Substituïx la pantalla d'opcions de Sodium per la de Reese's Sodium Options. Si es desactiva, es mostra la pantalla predeterminada de Sodium. En aplicar esta opció, la pantalla es torna a obrir.",84:'Obri la pàgina de FlashyReese a Ko-fi al navegador.',86:'Obri https://flashyreese.me/projects al navegador.',89:"Substituïx la pantalla d'opcions de Sodium",90:"Substituïx la pantalla d'opcions de Sodium per a millorar l'experiència d'usuari."})
# Filipino/Tagalog share the same modern interface vocabulary; explicitly track the reuse.
override('tl_ph',translations['fil_ph'],source='ChatGPT-authored Filipino interface dictionary reused for Tagalog; native review pending')

# Explicit grammatical adjustments for the Bosnian variant.
for i,v in {40: 'Sažmi grupe s jednom stranicom', 54: 'Smanjeno kretanje', 55: 'Isključuje animirano pomjeranje teksta zaglavlja kartica i postepeno nestajanje pokazivača.', 58: 'Prilagodba klizača tipkom Shift i točkićem', 59: 'Omogućava podešavanje vrijednosti klizača točkićem miša dok se drži Shift.', 77: 'Preklopno dugme za vraćanje zadanog', 79: 'Preklopno dugme za poništavanje'}.items(): translations['bs_ba'][keys[i]]=v
