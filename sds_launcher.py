#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""The Seven Deadly Sins: Knights of Britannia launcher for Android: a copy of dmc_android's
launcher (android-launcher, as dmc_android_patch.py left it) in android-launcher-sds, with
  - app id com.lxnis.sevendeadlysins (installs next to DmC, DMC4, Tomb Raider and Worms), name
    "The Seven Deadly Sins: Knights of Britannia";
  - CUSA08054 accepted as a game folder (v01.00 / v01.03; 720p/540p resolution patches for v01.03), every DmC / God of
    War text renamed; Unity's Mono and native plugins (Media/Modules, Media/Plugins) are linked
    on the phone, like sds_android_run.sh does on the desktop;
  - the launcher's own layout and settings as zFitness/gow3_android ships them (git HEAD), in a
    Seven Deadly Sins theme (sds-android-theme: Meliodas' gold and the key art's crimson over
    dark ember browns);
  - home screen: "THE SEVEN DEADLY SINS / KNIGHTS OF BRITANNIA", player Meliodas with his
    portrait as the profile picture, the game's key art as the wallpaper;
  - icon, adaptive icon, wallpaper and profile picture from sds_assets/ (made from the game's own
    sce_sys/icon0.png and pic1.png: the APK contains the game's artwork, so it is for your own use).
The DmC launcher is not touched. Every run copies it again and redoes all of this.
Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android), GPL-2.0-or-later.
    python3 sds_launcher.py /path/to/dmc_android /path/to/sds_assets
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

APP_ID = 'com.lxnis.sevendeadlysins'
APP_NAME = 'The Seven Deadly Sins: Knights of Britannia'
SHORT = 'Seven Deadly Sins'
FILE_TAG = 'SDS'
SERIAL = 'CUSA08054'
SKIP = shutil.ignore_patterns('build', '.gradle', '.kotlin', '.cxx', 'local.properties')
PATCH_XML = f'''<?xml version='1.0' encoding='utf-8'?>
<Patch>
    <TitleID>
        <ID>{SERIAL}</ID>
    </TitleID>
    <!-- sds-android: The Seven Deadly Sins: Knights of Britannia (Unity, v01.03). sds-android-reso:
         720p/540p through Unity's own screen setup (PS4 Screen.SetResolution at 0xe5fef0): its
         cap for the screen width (1920, or 3840 on a 4K display) becomes 1280/960 and the request
         is always clamped to it, the height following at 16:9 (Unity's own clamp path, without
         its warning). -->
    <Metadata Title="The Seven Deadly Sins: Knights of Britannia" Name="Resolution Patch - 720p" Note="Unity's PS4 screen setup (Screen.SetResolution) clamps the game's 1920x1080 to 1280x720: the display buffers and every render target sized from the screen follow. Experimental; the whole frame, UI included, renders at 1280x720 and is scaled to the screen." Author="sds-android-reso" PatchVer="1.0" AppVer="01.03" AppElf="eboot.bin" isEnabled="false" Validation="sds-unity-resolution">
        <PatchList>
            <Line Type="bytes" Address="0xe5ff27" Value="00050000" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x13" />
            <Line Type="bytes" Address="0xe5ff2c" Value="00050000" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x18" />
            <Line Type="bytes" Address="0xe5ff49" Value="eb40" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x35" />
        </PatchList>
    </Metadata>
    <Metadata Title="The Seven Deadly Sins: Knights of Britannia" Name="Resolution Patch - 540p" Note="Unity's PS4 screen setup (Screen.SetResolution) clamps the game's 1920x1080 to 960x540: the display buffers and every render target sized from the screen follow. Experimental; the whole frame, UI included, renders at 960x540 and is scaled to the screen." Author="sds-android-reso" PatchVer="1.0" AppVer="01.03" AppElf="eboot.bin" isEnabled="false" Validation="sds-unity-resolution">
        <PatchList>
            <Line Type="bytes" Address="0xe5ff27" Value="c0030000" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x13" />
            <Line Type="bytes" Address="0xe5ff2c" Value="c0030000" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x18" />
            <Line Type="bytes" Address="0xe5ff49" Value="eb40" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x35" />
        </PatchList>
    </Metadata>
</Patch>
'''
ADAPTIVE = '''<?xml version="1.0" encoding="utf-8"?>
<!-- sds-android: the game's icon over a blurred copy of itself (sds_assets) -->
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_sds_background" />
    <foreground android:drawable="@drawable/ic_sds_foreground" />
</adaptive-icon>
'''
AVATAR_OLD = re.compile(r'            Text\("[A-Z]", color = LauncherColors\.textPrimary, fontSize = 16\.sp, fontWeight = FontWeight\.Bold\)\n')
# gow3_android's own files (git HEAD) for the launcher layout and settings the DmC patch changed.
RESTORE = ['feature/home/HomeScreen.kt', 'ui/LauncherScreen.kt', 'ui/components/LauncherComponents.kt',
           'feature/firstrun/FirstRunScreen.kt', 'data/model/LaunchParams.kt', 'game/TouchControllerOverlay.java']
# GoW3's gold and parchment -> the DmC launcher's red and black (same map as dmc_android_patch.py).
THEME_HEX = {'c6ad76': 'e0463c', 'b8172b': 'a8141a', '8c0d1a': '7a0c10', 'e8dfc9': 'f1eeea', '8e9097': '8f8d96',
             '29120f': '1c0a0b', '0d0a07': '09080a', '12100d': '121116', '171411': '17161b'}
# sds-android-theme: The Seven Deadly Sins over the whole launcher (after the red map above):
# Meliodas' gold for accents, the key art's crimson for highlights, dark ember browns for
# surfaces; every colour literal (0xAARRGGBB, #RRGGBB, #AARRGGBB) in the copied launcher's code
# and resources.
VERGIL_HEX = {'e0463c': 'f2a516', 'c6ad76': 'f2a516', 'e8b34c': 'f5c24a', 'a8141a': 'c41e1a', '6e0e1a': '6a0d0d',
              '7a0c10': '8a1010', 'e38288': 'f7cf7a', 'f1eeea': 'f8efe0', '8f8d96': 'a3948a', '8e9097': 'a3948a',
              'bdb2a8': 'c9b8a6', '8a8078': '8f7b6c', '1c0a0b': '1e0b08', '29120f': '1e0b08', '14100e': '140806',
              '09080a': '0b0605', '0d0a07': '0b0605', '121116': '170c09', '12100d': '170c09', '17161b': '1f110c',
              '171411': '1f110c'}
VERGIL_RE = re.compile(r'(0x[0-9A-Fa-f]{2}|#[0-9A-Fa-f]{2}(?=[0-9A-Fa-f]{6}\b)|#)([0-9A-Fa-f]{6})\b')


def vergil(text):
    def sub(m):
        new = VERGIL_HEX.get(m.group(2).lower())
        if not new:
            return m.group(0)
        return m.group(1) + (new.upper() if m.group(2).isupper() else new)
    return VERGIL_RE.sub(sub, text)


AVATAR_NEW = ('            Image( // sds-android: Meliodas\n'
              '                painter = painterResource(R.drawable.ic_profile_sds),\n'
              '                contentDescription = null,\n'
              '                contentScale = ContentScale.Crop,\n'
              '                modifier = Modifier.fillMaxSize().clip(RoundedCornerShape(20.dp)),\n'
              '            )\n')
AVATAR_IMPORTS = ['import androidx.compose.foundation.Image', 'import androidx.compose.ui.res.painterResource',
                  'import androidx.compose.ui.layout.ContentScale']


def edit(path, fn):
    raw = path.read_bytes()
    text = raw.decode('utf-8')
    crlf = '\r\n' in text
    new = fn(text.replace('\r\n', '\n'))
    if crlf:
        new = new.replace('\n', '\r\n')
    if new.encode('utf-8') != raw:
        path.write_bytes(new.encode('utf-8'))


def once(text, old, new, what):
    if text.count(old) != 1:
        sys.exit(f'STOP: {what}: found {text.count(old)}x (expected 1). Launcher changed? Run dmc_android_patch.py first.')
    return text.replace(old, new)


def rename(text, serial=False):
    """Every visible DmC / God of War name -> The Seven Deadly Sins. The code keeps
    CUSA01022 (DmC-only behaviour is keyed on it); texts name CUSA08054 as the example folder."""
    for old in ('DmC Devil May Cry: Definitive Edition', 'DmC Definitive Edition', 'God of War III Remastered',
                'God of War III', '战神 III'):
        text = text.replace(old, APP_NAME if 'Definitive' in old or 'Remastered' in old else SHORT)
    text = text.replace('"DmC-', f'"{FILE_TAG}-')   # file and thread names: no spaces
    text = text.replace('DmC', SHORT)
    return text.replace('CUSA01022', SERIAL) if serial else text.replace('e.g. CUSA01022', f'e.g. {SERIAL}')


def strings(zh):
    def fn(text):
        text, n = re.subn(r'<string name="app_name">[^<]*</string>(<!--[^>]*-->)?',
                          f'<string name="app_name">{APP_NAME}</string><!-- sds-android -->', text)
        if n != 1:
            sys.exit('STOP: app_name not found once in strings.xml')
        text = re.sub(r'<string name="title_god_of_war_iii">[^<]*</string>',
                      '<string name="title_god_of_war_iii">THE SEVEN DEADLY SINS</string>', text)
        text = re.sub(r'<string name="title_remastered">[^<]*</string>',
                      '<string name="title_remastered">' + ('不列颠尼亚骑士' if zh else 'KNIGHTS OF BRITANNIA') + '</string>', text)
        text = re.sub(r'<string name="param_option_native">[^<]*</string>',  # the game's own size
                      '<string name="param_option_native">1080p</string>', text)
        text = re.sub(r'<string name="user_zone_default_name">[^<]*</string>',
                      '<string name="user_zone_default_name">Meliodas</string>', text)
        return rename(text, serial=True)
    return fn


def main():
    repo, assets = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    src, dst = repo / 'android-launcher', repo / 'android-launcher-sds'
    if 'com.lxnis.dmc' not in (src / 'app/build.gradle.kts').read_text(encoding='utf-8'):
        sys.exit('STOP: android-launcher is not the DmC launcher (run dmc_android_patch.py first)')
    needed = ['bg_wallpaper.jpeg', 'icon.webp', 'ic_sds_background.webp', 'ic_sds_foreground.webp',
              'ic_profile_sds.webp'] + \
             [f'ic_launcher{r}-{d}.webp' for r in ('', '_round') for d in ('mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi')]
    missing = [n for n in needed if not (assets / n).is_file()]
    if missing:
        sys.exit(f'STOP: missing in {assets}: {", ".join(missing)}')

    # Fresh copy of the sources (Gradle caches in android-launcher-sds are kept).
    shutil.copytree(src, dst, ignore=SKIP, dirs_exist_ok=True)
    keep = {'build', '.gradle', '.kotlin', '.cxx', 'local.properties'}
    for path in sorted(dst.rglob('*'), reverse=True):
        rel = path.relative_to(dst)
        if keep & set(rel.parts) or '_sds' in path.name:
            continue
        if not (src / rel).exists():
            shutil.rmtree(path) if path.is_dir() else path.unlink()

    app = dst / 'app'
    main_ = app / 'src/main'
    java = main_ / 'java/com/gow3/android'
    edit(app / 'build.gradle.kts', lambda t: re.sub(r'versionName = "[^"]*"', 'versionName = "1.0-sds"',
         once(t, 'applicationId = "com.lxnis.dmc"', f'applicationId = "{APP_ID}"', 'applicationId')))
    edit(main_ / 'res/values/strings.xml', strings(False))
    edit(main_ / 'res/values-zh-rCN/strings.xml', strings(True))
    edit(app / 'src/debug/res/values/strings.xml', strings(False))
    edit(java / 'game/GameActivity.java', lambda t: once(t,
         '"CUSA01022"}; // dmc-android', f'"CUSA01022","{SERIAL}"}}; // dmc-android sds-android', 'GameActivity serials'))
    edit(java / 'data/session/GameFolderManager.kt', lambda t: once(t,
         '"CUSA01022") // dmc-android', f'"CUSA01022", "{SERIAL}") // dmc-android sds-android', 'folder serials'))
    edit(java / 'data/PatchCatalog.kt', lambda t: once(t,
         '            "CUSA01022" to setOf("01.00", "01.03"),',
         f'            "{SERIAL}" to setOf("01.00", "01.03"), // sds-android: The Seven Deadly Sins (no patches)\n'
         '            "CUSA01022" to setOf("01.00", "01.03"),',
         'catalog versions'))
    catalog = repo / f'patches/God_of_War_III_Remastered_{SERIAL}.xml'
    if not catalog.is_file() or catalog.read_text(encoding='utf-8') != PATCH_XML:
        catalog.write_text(PATCH_XML, encoding='utf-8')
    # The shared runtime payload (out/bionic) carries DmC's app id in its manifest: accept it here.
    edit(java / 'game/RuntimeInstaller.java', lambda t: once(t,
         '!text.contains("\\"application_id\\": \\"" + manifestId + "\\"") ||',
         '!(text.contains("\\"application_id\\": \\"" + manifestId + "\\"") || // sds-android: or the shared\n'
         '                  text.contains("\\"application_id\\": \\"com.lxnis.dmc\\"")) ||   // DmC payload',
         'runtime manifest identity'))

    # Unity's Mono and native plugins are linked into the image (as sds_android_run.sh does).
    edit(java / 'data/Gow3Prepare.kt', lambda t: once(t,
         '?: if (catalog.titleId == "CUSA01022") listOf(',
         f'?: if (catalog.titleId == "{SERIAL}") listOf("libc.prx", "libSceFios2.prx", "libSceNpToolkit2.prx", // sds-android\n'
         '                "../Media/Modules/mono-ps4.prx", "../Media/Modules/MonoAssembliesPS4.prx") +\n'
         '                (File(gameDir, "Media/Plugins").listFiles()?.map { it.name }?.filter { it.endsWith(".prx") }\n'
         '                    ?.sorted()?.map { "../Media/Plugins/$it" } ?: emptyList())\n'
         '            else if (catalog.titleId == "CUSA01022") listOf(',
         'Gow3Prepare module list'))

    # Layout and settings back to gow3_android's (git HEAD), in the red theme (themed below).
    pattern = re.compile('|'.join(THEME_HEX), re.IGNORECASE)
    for rel in RESTORE:
        source = subprocess.run(['git', '-C', str(repo), 'show', f'HEAD:android-launcher/app/src/main/java/com/gow3/android/{rel}'],
                                capture_output=True, text=True)
        if source.returncode != 0:
            sys.exit(f'STOP: git show HEAD:{rel} failed: {source.stderr.strip()}')
        text = pattern.sub(lambda m: THEME_HEX[m.group(0).lower()] if m.group(0).islower()
                           else THEME_HEX[m.group(0).lower()].upper(), source.stdout)
        (java / rel).write_text(text, encoding='utf-8')

    # Profile picture: Meliodas' portrait instead of the initial.
    def avatar(t):
        if len(AVATAR_OLD.findall(t)) != 1:
            sys.exit('STOP: profile initial (HomeScreen.kt) not found once')
        t = AVATAR_OLD.sub(lambda m: AVATAR_NEW, t)
        missing_imports = [i for i in AVATAR_IMPORTS if i + '\n' not in t]
        first = t.index('\nimport ') + 1
        return t[:first] + ''.join(i + '\n' for i in missing_imports) + t[first:]
    edit(java / 'feature/home/HomeScreen.kt', avatar)

    # Every visible name in the launcher's code (dialogs, status lines, export file names).
    renamed = 0
    for path in list((main_ / 'java').rglob('*.kt')) + list((main_ / 'java').rglob('*.java')):
        before = path.read_bytes()
        edit(path, rename)
        renamed += path.read_bytes() != before

    # Images.
    res = main_ / 'res'
    (res / 'drawable-nodpi').mkdir(exist_ok=True)
    copies = [('bg_wallpaper.jpeg', 'drawable/bg_wallpaper.jpeg'), ('icon.webp', 'drawable/icon.webp'),
              ('ic_profile_sds.webp', 'drawable-nodpi/ic_profile_sds.webp'),
              ('ic_sds_background.webp', 'drawable-nodpi/ic_sds_background.webp'),
              ('ic_sds_foreground.webp', 'drawable-nodpi/ic_sds_foreground.webp')]
    for d in ('mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi'):
        copies += [(f'ic_launcher-{d}.webp', f'mipmap-{d}/ic_launcher.webp'),
                   (f'ic_launcher_round-{d}.webp', f'mipmap-{d}/ic_launcher_round.webp')]
    for name, target in copies:
        shutil.copyfile(assets / name, res / target)
    for name in ('ic_launcher.xml', 'ic_launcher_round.xml'):
        (res / 'mipmap-anydpi' / name).write_text(ADAPTIVE, encoding='utf-8')

    # Seven Deadly Sins theme over every colour in the launcher.
    themed = 0
    for path in [p for p in main_.rglob('*') if p.is_file() and p.suffix in ('.xml', '.kt', '.java')]:
        text = path.read_text(encoding='utf-8')
        new = vergil(text)
        if new != text:
            path.write_text(new, encoding='utf-8')
            themed += 1
    print(f'Seven Deadly Sins launcher: theme in {themed} files')

    left = [str(p.relative_to(dst)) for p in main_.rglob('*') if p.is_file() and p.suffix in ('.xml', '.kt', '.java')
            and re.search(r'DmC|God of War|战神', p.read_text(encoding='utf-8', errors='replace'))]
    print(f'Seven Deadly Sins launcher: {dst} (app id {APP_ID}, "{APP_NAME}", gow3_android layout, {renamed} code files renamed, '
          f'{len(copies)} images)')
    if left:
        print('  still mentioning DmC/God of War: ' + ', '.join(left))


if __name__ == '__main__':
    main()
