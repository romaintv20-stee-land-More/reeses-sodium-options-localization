# Reese's Sodium Options Localization

An independent client-side translation add-on for Reese's Sodium Options. It fills missing language entries while keeping existing translations supplied by the original mod. Select your language in Minecraft's language menu; no separate in-game configuration is required.

## Features
- Up to 138 completed non-English locale dictionaries for the Minecraft 26.4 build, alongside the original English baseline.
- 12,246 additional language entries for the 26.4 version of RSO. Older versions receive only the keys relevant to the installed original mod and supported Minecraft languages.
- Separate files for 64 tested Minecraft/loader combinations, including Fabric, NeoForge and Quilt. Not every Minecraft version in the range is supported.
- No intentional replacement of upstream translations and no bundled copies of Sodium or Reese's Sodium Options.
- Lightweight client-side language resources; NeoForge uses a minimal mod entrypoint.

## Installation
1. Install the correct mod loader and Minecraft version.
2. Install the matching Sodium and Reese's Sodium Options versions listed in the individual file changelog or compatibility table.
3. For Minecraft 1.16.5, also install compatible Fabric API (tested with 0.42.0+1.16).
4. Place the matching localization JAR in the mods directory. For ZIP downloads, extract the single JAR first.
5. Launch Minecraft, select your language, and open the Sodium video settings.

## Compatibility and status
Initial public beta candidate: 1.0.0-beta.1. The source and runtime reports are available on GitHub. All 64 listed candidates passed a client language-loading test and a 60-frame settings-screen render in German. The cumulative live test total is 204,903 merged language-value comparisons; this is a technical check, not a measure of translation quality. Older Minecraft versions use different language sets. Some original mod versions provide only one or three translatable strings. NeoForge 1.21 and 1.21.9 are not offered because no matching Sodium dependency was found in the audited version listing. Versions with no upstream language resources are not included. The 1.21.4 NeoForge test logged OpenGL diagnostics; further visual verification is pending. Original minimum Java runtimes have not all been tested.

## Translation transparency
The majority of the new translations were generated using ChatGPT, with deterministic assembly, validation and regional adaptations. Native-speaker review is pending. Six experimental dictionaries (Gothic, Nahuatl, Popoloca, Quenya, Tzotzil and Viossa) are not packaged. Missing entries may fall back to upstream English. Please report mistranslations with the Minecraft version, mod loader, language code and the relevant text. AI-generated content is disclosed rather than presented as professionally reviewed translation.

## Credits and license
Reese's Sodium Options by FlashyReese, copyright (c) 2021 FlashyReese, MIT License. This independent add-on preserves the original license and credits, and distributes its localization source under MIT. The original mod and Sodium remain separate required downloads. This is not an official project or an endorsement by the original authors.

Original mod: https://github.com/FlashyReese/reeses-sodium-options

Original download: https://www.curseforge.com/minecraft/mc-mods/reeses-sodium-options

Sodium: https://www.curseforge.com/minecraft/mc-mods/sodium

Source, compatibility and issue tracker: https://github.com/romaintv20-stee-land-More/reeses-sodium-options-localization/tree/qa-complete-validated

Issues: https://github.com/romaintv20-stee-land-More/reeses-sodium-options-localization/issues
