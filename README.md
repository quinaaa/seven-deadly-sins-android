# The Seven Deadly Sins: Knights of Britannia: Android port

Runs your own PS4 dump of The Seven Deadly Sins: Knights of Britannia (CUSA08054, v01.03, a Unity game) on Android,
on top of the dmc_android runtime (gow3_android with the DmC, DMC4 SE, Sengoku Basara 4, RE4 and Tomb Raider patches).

This repository holds scripts and the launcher's own sources only. It contains **no game code, no game data and no
game artwork**. You need your own legally dumped copy of the game. The port never connects to official servers.

## What the scripts add

**Runtime** (`sds_android_patch.py` → `src/runtime_sds.c`, `run-bionic.sh`)
- Unity support: Mono and the native plugins (Media/Modules, Media/Plugins) are linked into the image;
  `sceKernelLoadStartModule` and `sceKernelDlsym` work by name (P/Invoke); Mono's garbage collector can stop the
  world under the FEX JIT; the "special" pad port, SaveDataMemory2 (PlayerPrefs) and Audio3d ports.
- Settings from the launcher (dmc.ini), as in the DMC4 SE and Sengoku Basara 4 ports; texture budget and texture size
  by the phone's RAM; Mali (PanVK) support.
- Resolution patches 720p / 540p / 480p / 360p (Unity's PS4 screen setup).
- Shadows OFF / LOW / MEDIUM / HIGH through Unity's QualitySettings (`sds_shadow_quality`).
- Cheats (Infinite Health, Infinite Magic, 1 Hit Kill). At start, each method's first instructions (Mono's AOT code of
  Assembly-CSharp, v01.03) jump to a small stub that checks a flag byte; only the flags change while the game runs,
  from `gow3data/cheats.state` (launcher Cheat tab, in-game menu). Nothing is written unless the code is exactly
  v01.03's.

**Launcher** (`sds_launcher.py`, `sds_cheats_*.{kt,java}`, `sds_assets_violet/`)
- App id `com.lxnis.sevendeadlysins`, Sengoku Basara 4's launcher (`bsr_launcher.py`, `bsr_launcher_custom/`) in a
  violet theme with its own icon (`sds_assets_violet/`, made for this port: no game artwork).
- Load Folder / Load PKG, a one-tap resolution row, the performance overlay, the Shadows card, the Cheat tab, the
  in-game Cheat tab and the badge of the cheats that are on.

**Save tool** (`sds_unlock_chars.sh`, `sds_unlock/SdsUnlock.cs`)
- Unlocks every character in your own save over adb with the game's own save code (Mono), and writes a .zip for the
  launcher's Save card. Build the tool with `mcs -out:sds_unlock/SdsUnlock.exe sds_unlock/SdsUnlock.cs` against your
  dump's `Media/Managed` assemblies.

## Building (Nobara / Fedora, fish)

Put these files in one folder next to `dmc_android/` (the gow3_android-based runtime) and, for the recompiler bridge,
`B4S-Android/` (optional, GPL-2.0-or-later):

```fish
cd /path/to/Project
env SDS_VERSION=0.3.0 bash sds_android_apk.sh release   # -> Seven-Deadly-Sins-v0.3.0.apk
adb install -r Seven-Deadly-Sins-v0.3.0.apk
```

`sds_android_apk.sh` runs the runtime patches (`re4/tr/tde/sds/bsr/kr/dw8/dmc4_android_patch.py`,
`bsr_recomp_patch.py`), builds the Android runtime (`dmc_android_apk.sh`), writes the launcher (`sds_launcher.py`)
and builds the APK with Gradle.

## Not included, never to be shared

- Game files and anything made from them: eboot.bin, boot-linked.bin, linked-exports.txt, the out/ folders.
- Shader or pass dumps.
- Recompiled code made from the game (a personal build can carry a module made from your own eboot: it is for your
  own phones only and is never part of a release).
- Saves and logs.

## Credits and licence

Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android), GPL-2.0-or-later. The recompiler
bridge and Mali fixes from B4S-Android (PotatoRecomp / DeZer04, GPL-2.0-or-later), with fixes by krixsan and Razz.
FEX-Emu, shadPS4, Mesa (Turnip, PanVK); PanVK Android builds by faux123 and JimVulkan. Bebas Neue (SIL OFL,
`bsr_bebas_neue_OFL.txt`). Licensed under GPL-2.0-or-later.

The Seven Deadly Sins is a trademark of its owners. This project is not affiliated with them, with Bandai Namco or
with Sony.
