# Pending linguistic review
These six review files are excluded from runtime resources and completion totals. Blank candidates are intentional. Candidate phrases are ChatGPT-authored experimental drafts, not validated translations. Invariants preserve the product name and millisecond format. The existing Minecraft locale files were consulted for terminology only; no full vanilla dictionaries are redistributed here.

Reference resources for further work:
- Gothic: https://airushimmadaga.wordpress.com/dictionary-english-gothic/
- Gothic: https://wim.webzwolle.nl/Wright%27s%20Gothic%20Glossary.html
- Quenya: https://eldamo.org/content/search/search.html
- Elfdalian (completed experimental draft): https://dalsk.ordbok.gratis/

The remaining Popoloca, Tzotzil and Viossa files are review queues only; no generated language substitutions. Nahuatl, Gothic and Quenya candidates require expert review. Distinguish the lexical existence of a word from suitability in a modern technical interface.

## Review pass 44
Nahuatl now has a full 91-key candidate set, including two invariants. It uses the orthographic conventions and interface terminology of the Minecraft nah locale (patiyōtl, alaxiwkētl, tlatlapehpenilistli). Some descriptive compounds and borrowed technical terms are provisional; this is not a native-speaker-approved translation. Quenya has an expanded partial candidate set using the qya_aa interface conventions and Eldamo lexical references. Neither is included in runtime resources. The two TSV files are the editable candidate tables; the JSON files track review status per key.

References consulted:
- https://nahuatl.wired-humanities.org/content/tlapepena
- https://nahuatl.wired-humanities.org/node/172766
- https://nahuatl.wired-humanities.org/content/tzacua-2
- https://eldamo.org/content/words/word-545997331.html
- https://eldamo.org/content/category-indexes/categories-q.html
- https://eldamo.org/content/words/word-3389605587.html
- https://eldamo.org/content/word-indexes/words-nq.html

Review priorities: grammatical agreement and dialect consistency in Nahuatl; the use of modern technical terms, verb inflections and missing long tooltips in Quenya. Lexical references support word choice only, not sentence-level approval.

## Review pass 45
Expanded candidate sets for Gothic, Quenya, Tzotzil, San Marcos Tlacoyalco Ngigua (Popoloca), and Viossa. The source TSVs are working notes and may contain deliberately excluded candidates; JSON is authoritative for the review queue. These remain outside packaged resources. Short interface labels are grounded in the respective 26.4 vanilla locale where applicable; longer descriptive phrases are provisional AI-authored candidates. No specialist endorsement is implied. Gothic script conversion is deterministic and is not a translation engine. Viossa compounds and Neo-Quenya technical vocabulary are tentative.
Reference resources consulted:
- https://www.eldamo.org/content/category-indexes/categories-nq.html
- https://www.eldamo.org/intro-quenya/index.html
- https://mexico.sil.org/resources/archives/1383
- https://mexico.sil.org/es/resources/archives/10949
- https://www.popoloca-tlacoyalco.com/es/diccionario
- https://mexico.sil.org/es/lengua_cultura/popoloca/popoloca-pls
- https://vikoli.org/Viossa
- https://viossa.net/resources

Priority: resolve missing long descriptions and obtain dialect-appropriate review. The Ngigua candidates are especially limited; they must not be used as evidence of full translation coverage.

## Review pass 46
Complete candidate coverage (91/91 keys each, including invariants) for Viossa and Neo-Quenya. These are experimental AI-authored proposals, not verified translations. No runtime assets have been added. Revisions use the verified 26.4 vanilla locale vocabulary for UI terminology. Viossa uses descriptive compounds and requires community review; Neo-Quenya uses reconstructed modern interface expressions and neologisms. Some technical descriptions may still be semantically or grammatically wrong. In particular, focus, scrollbars, overlays and UI grouping must be reviewed before integration.
References:
- https://vikoli.org/Viossa
- https://viossa.net/en/resources
- https://eldamo.org/content/words/word-939421317.html
- https://eldamo.org/content/words/word-1865969637.html
- https://eldamo.org/content/vocabulary-indexes/vocabulary-words-nq.html
- https://www.eldamo.org/content/neologism-indexes/neologisms-nq.html
Only individual lexical meanings were consulted; neither source establishes correctness of the full sentences.

## Review pass 47
Tzotzil and Neo-Gothic now have candidate coverage of all 91 keys, not linguistically verified. The Ngigua/Popoloca candidate set has been expanded using the respective verified Minecraft 26.4 locale for interface vocabulary. Tzotzil contains tentative Spanish technical borrowings and grammatical constructions; Neo-Gothic contains reconstructed technical terminology and potentially incorrect inflections. Neither should be presented as a faithful translation without specialist review. Ngigua remains incomplete, and blank entries are intentional. All six review queues remain separate from the distributable assets.
References for lexical research:
- https://repository.si.edu/items/318b5c11-94f8-46c6-a6ae-767cf580d5a5
- https://repository.si.edu/items/a70be555-6352-4213-8f43-d0587d012c91
- https://airushimmadaga.wordpress.com/dictionary-english-gothic/
The Gothic dictionary marks reconstructed forms, including the modern word for screen. These lexical sources are not sentence-level validation. The Tzotzil dictionary records a specific variety; the Minecraft locale's dialect and terminology must be reviewed separately. No third-party dictionary files are copied into runtime assets.

## Review pass 48
All six review queues now contain candidates for all 91 keys. The final Ngigua candidates are extremely provisional, use Spanish technical borrowings and may contain semantic or grammatical errors. They are NOT approved for runtime distribution. The complete candidate set is not proof of linguistic accuracy. No English filler was used for the missing entries.
References consulted: https://www.popoloca-tlacoyalco.com/es/diccionario and https://www.popoloca-tlacoyalco.com/sites/www.popoloca-tlacoyalco.com/files/uploads/Dicionario%20Popoloca.pdf (partial draft dictionary; lexical reference only). Minecraft 26.4 vanilla Ngigua terminology was inspected locally. A native speaker of the matching variety should revise the full set, not just the final 33 entries.

## Isolated experimental backport QA
The six drafts and their 18 historical variants now have complete candidate coverage across the audited source versions. Local experimental archives are kept in `qa-review-six/experimental-backports/` only, not in `build-preview/` or the prepared publication directory. The earlier statements about exclusion refer to distributable release assets; isolated experimental runtime tests are now permitted for research.

Reproduction on the existing Windows QA workstation (Python 3.12, verified upstream JARs, original build matrix and archives, cached Minecraft/loader libraries, JDK and Gradle installations, and the donor profiles required by the existing QA scripts):
- `python audit_review_six_backports.py` maps exact English source matches and the explicitly recorded historical variants.
- `python package_review_six_backports.py` generates isolated experimental archives and validates their contents; rebuilding resets the generated report, so collect evidence again.
- `python collect_review_six_runtime.py` reconstructs successful results from matching SHA-256 archives and the actual console logs.
- `python run_review_six_batch.py 8` tests up to eight pending combinations sequentially; its per-loader runners use the existing verified QA infrastructure.

The scripts are workstation-dependent, not a standalone CI environment. See `experimental-backports-report.json` for current status and `qa-runtime-experimental-evidence.json` for exact-archive evidence. A successful test means live resource loading, comparison against expected candidate text and successful RSO screen rendering in German; it does not certify the linguistic accuracy or visual typography of all six languages. NeoForge 1.21 and 1.21.9 remain blocked by missing compatible upstream Sodium releases. No public release is authorized by these results.
