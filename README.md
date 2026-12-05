# The Seven Deadly Sins: Knights of Britannia: Android port

Runs **your own** PS4 dump of *The Seven Deadly Sins: Knights of Britannia* (CUSA08054, v01.03, a Unity game) on Android,
on top of the dmc_android runtime (gow3_android with the DmC, DMC4, RE4 and Tomb Raider patches).

This repository holds **scripts only**. It contains no game code, no game data and no game artwork.
You need your own legally dumped copy of the game.

## What the scripts add

- **Unity support** in the runtime (`sds_android_patch.py` → `src/runtime_sds.c`):
  - Unity's Mono and native plugins (`Media/Modules`, `Media/Plugins`) are linked into the image;
    `sceKernelLoadStartModule` starts them with Unity's own parameters, and `sceKernelDlsym` finds their
    functions by name (P/Invoke).
  - Mono's garbage collector: thread stack bounds, and the stop-the-world signal
    (`sceKernelRaiseException`), which is safe with the FEX JIT.
  - PS4 "special" pad port (Unity opens it next to the normal pad), SaveDataMemory2 (PlayerPrefs),
    Audio3d AudioOut ports.
  - PS VR, camera, Move and PSN answer "not available". **The port never connects to official servers.**
- **Android**: the on-phone linker (`gow3_link.cpp`) handles the Unity plugins, and `run-bionic.sh` gets
  settings for the phone's RAM:
  - texture budget 1024 MiB;
  - half-size textures through Unity's own `QualitySettings.textureQuality`
    (`SDS_TEXTURE_QUALITY`; 0 = full size);
  - scalar FEX TSO.
- **720p / 540p** resolution patches through Unity's PS4 screen setup (launcher → Resolution Patch).
- **Launcher** (`sds_launcher.py`): app id `com.lxnis.sevendeadlysins`, with the Seven Deadly Sins theme.

## Building (Nobara / Fedora, fish)

```fish
cd /path/to/Project        # contains dmc_android/ and these scripts
bash sds_android_apk.sh    # -> Seven-Deadly-Sins-debug.apk
adb install -r Seven-Deadly-Sins-debug.apk
```

On the desktop:

```fish
cd /path/to/Project/dmc_android
python3 ../sds_android_patch.py
bash ../dmc_android_build.sh .
cd ..
bash sds_android_run.sh
```

### Settings on the phone

Put `KEY=value` lines in `files/gow3data/sds.env`:

```fish
printf 'SDS_TEXTURE_QUALITY=1\nGOW3_GC_BUDGET_MB=1024\n' | adb shell "run-as com.lxnis.sevendeadlysins.debug sh -c 'cat > files/gow3data/sds.env'"
```

## Not included, never to be shared

The following are not part of this repository and must never be uploaded here:

- game files and anything made from them: `eboot.bin`, `boot-linked.bin`, `linked-exports.txt`, the `out/` folders;
- shader or pass dumps;
- APKs. An APK built with `sds_assets/` contains the game's own artwork (icon, key art), so keep it for yourself.

## Credits and licence

Based on [gow3_android](https://github.com/zFitness/gow3_android) by zFitness, and uses ideas from
[shadPS4](https://github.com/shadps4-emu/shadPS4). Licensed under **GPL-2.0-or-later**, like gow3_android.

*The Seven Deadly Sins* is a trademark of its owners. This project is not affiliated with them, with Bandai Namco or with Sony.
