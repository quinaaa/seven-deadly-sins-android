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
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bsr_launcher as B  # sds-android-bsrui: Sengoku Basara's launcher work (Load PKG, the redesign, About)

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
         720p/540p/480p/360p through Unity's own screen setup (PS4 Screen.SetResolution at 0xe5fef0): its
         cap for the screen width (1920, or 3840 on a 4K display) becomes 1280/960 and the request
         is always clamped to it (480p: 854, 360p: 640), the height following at 16:9 (Unity's own clamp path, without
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
    <Metadata Title="The Seven Deadly Sins: Knights of Britannia" Name="Resolution Patch - 480p" Note="Unity's PS4 screen setup (Screen.SetResolution) clamps the game's 1920x1080 to 854x480, as the 540p patch with a 854 cap (sds-android-reso480): the display buffers and every render target sized from the screen follow. Experimental: light on the GPU, the picture is soft." Author="sds-android-reso" PatchVer="1.0" AppVer="01.03" AppElf="eboot.bin" isEnabled="false" Validation="sds-unity-resolution">
        <PatchList>
            <Line Type="bytes" Address="0xe5ff27" Value="56030000" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x13" />
            <Line Type="bytes" Address="0xe5ff2c" Value="56030000" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x18" />
            <Line Type="bytes" Address="0xe5ff49" Value="eb40" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x35" />
        </PatchList>
    </Metadata>
    <Metadata Title="The Seven Deadly Sins: Knights of Britannia" Name="Resolution Patch - 360p" Note="Unity's PS4 screen setup (Screen.SetResolution) clamps the game's 1920x1080 to 640x360, as the 540p patch with a 640 cap (sds-android-reso480): the display buffers and every render target sized from the screen follow. Super Low Resolution: the lightest on the GPU, the picture is very soft." Author="sds-android-reso" PatchVer="1.0" AppVer="01.03" AppElf="eboot.bin" isEnabled="false" Validation="sds-unity-resolution">
        <PatchList>
            <Line Type="bytes" Address="0xe5ff27" Value="80020000" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x13" />
            <Line Type="bytes" Address="0xe5ff2c" Value="80020000" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x18" />
            <Line Type="bytes" Address="0xe5ff49" Value="eb40" Pattern="84 c9 49 8b 07 48 89 45 d0 74 3a 41 8b 8d 54 02 00 00 b8 00 0f 00 00 bb 80 07 00 00 81 f9 38 04 00 00 0f 47 d8 81 fe 00 05 00 00 0f 8c 19 01 00 00 39 f3 7d 0c 48 8b 05 10 60 47 00 f6 00 02 75" At="0x35" />
        </PatchList>
    </Metadata>
</Patch>
'''
ADAPTIVE = '''<?xml version="1.0" encoding="utf-8"?>
<!-- sds-android-violet: original icon (sds_assets_violet) -->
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
VERGIL_HEX = {'e0463c': 'c4a1ff', 'c6ad76': 'c4a1ff', 'e8b34c': 'c4a1ff', 'a8141a': '8b3dff', '6e0e1a': '3a1f7a', '7a0c10': '5b2bb5', 'e38288': 'c9b4ff', 'f1eeea': 'f3effb', '8f8d96': '9d93b5', '8e9097': '9d93b5', 'bdb2a8': 'c8bfdc', '8a8078': '857b9e', '1c0a0b': '140b26', '29120f': '140b26', '14100e': '0e0820', '09080a': '08050f', '0d0a07': '08050f', '121116': '1a1033', '12100d': '1a1033', '17161b': '221545', '171411': '221545'}  # sds-android-violet: the Basara violet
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
        # sds-android-layout: Basara's Home (resolution row, Edit layout).
        text = re.sub(r'<string name="mobile_preset_title">[^<]*</string>',
                      '<string name="mobile_preset_title">' + ('分辨率' if zh else 'RESOLUTION') + '</string>', text)
        if 'name="param_option_360p"' not in text:
            text = text.replace('</resources>', '    <string name="param_option_360p">640×360</string><!-- sds-android-layout -->\n</resources>', 1)
        return rename(text, serial=True)
    return fn



def sds_mods(t):
    """sds-android-bsrui: the Patch page without the resolution group (resolution is chosen on Home);
    sds-android-shadowq: the Shadows card (SdsShadowCard, ShadowCard_sds.kt) above the patch groups."""
    if 'bsr-android-ui3' not in t:
        t = once(t, '                for (group in PatchGroup.entries) {\n',
                 '                // bsr-android-ui3: resolution is chosen on Home.\n'
                 '                for (group in PatchGroup.entries.filter { it != PatchGroup.RESOLUTION }) {\n',
                 'Patches groups')
    if 'SdsShadowCard()' not in t:
        t = once(t, '                // bsr-android-ui3: resolution is chosen on Home.\n',
                 '                SdsShadowCard() // sds-android-shadowq\n'
                 '                // bsr-android-ui3: resolution is chosen on Home.\n', 'Patches shadow card')
    return t


SHADOW_CARD_KT = r'''package com.gow3.android.feature.mods

// sds-android-shadowq: the Shadows card on the patch page. Generated by sds_launcher.py.
//   Shadows   OFF / LOW / MEDIUM / HIGH (dmc.ini sds_shadow_quality, default off): Unity's shadow settings.
// The cheats have a tab of their own (CheatScreen_sds.kt, sds-android-cheats); saves go through the launcher's own
// Save card (a .zip of savedata/1/CUSA08054/...).

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.gow3.android.core.settings.Gow3Settings
import com.gow3.android.data.Gow3Data
import com.gow3.android.ui.components.ActionButton
import com.gow3.android.ui.components.LauncherColors
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Composable
private fun SdsCard(title: String, description: String, content: @Composable () -> Unit) {
    Surface(color = LauncherColors.surface, shape = RoundedCornerShape(12.dp),
        border = BorderStroke(1.dp, LauncherColors.gold.copy(alpha = 0.35f))) {
        Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(title, color = LauncherColors.textPrimary, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
            Text(description, color = LauncherColors.textMuted, fontSize = 11.sp, lineHeight = 15.sp)
            content()
        }
    }
}

@Composable
internal fun SdsShadowCard() {
    val key = "sds_shadow_quality"
    val levels = listOf("off" to "OFF", "low" to "LOW", "medium" to "MEDIUM", "high" to "HIGH")
    val context = LocalContext.current
    var chosen by remember { mutableStateOf("off") }
    var busy by remember { mutableStateOf(true) }
    var message by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()
    LaunchedEffect(key) {
        chosen = withContext(Dispatchers.IO) {
            Gow3Settings.read(Gow3Data.config(context))[key]?.takeIf { v -> levels.any { it.first == v } } ?: "off"
        }
        busy = false
    }
    SdsCard("Shadows", "OFF: no shadows, the fastest. LOW: short, coarse shadows. MEDIUM: softer, up to 40 m. " +
        "HIGH: the game's own. Takes effect at the next start.") {
        fun choose(value: String) {
            if (busy || value == chosen) return
            busy = true
            scope.launch {
                val ok = withContext(Dispatchers.IO) {
                    runCatching { Gow3Settings.update(Gow3Data.config(context), mapOf(key to value)) }.getOrDefault(false)
                }
                if (ok) { chosen = value; message = null } else message = "Could not save the setting."
                busy = false
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            for ((value, label) in levels) {
                ActionButton(if (chosen == value) "● $label" else label, primary = chosen == value,
                    modifier = Modifier.weight(1f)) { choose(value) }
            }
        }
        message?.let { Text(it, color = LauncherColors.textMuted, fontSize = 12.sp) }
    }
}
'''

SDS_GAME = {
    'tag': 'Seven Deadly Sins launcher',
    'name': 'The Seven Deadly Sins: Knights of Britannia',
    'region': 'PS4',
    'title_id': SERIAL,
    'app_ver': '01.03',
    'update_required': False,
    # read by path: copied out of the .pkg; Unity's Mono and native plugins are linked by the launcher (Gow3Prepare)
    'small': ['eboot.bin', 'sce_module', 'sce_sys', 'Media/Modules', 'Media/Plugins'],
    'dlc': False,
    'widescreen': False,
    'profile': 'ic_profile_sds',
    'mods': sds_mods,
    'credits': [
        'gow3_android by zFitness, the base of this launcher and runtime (GPL-2.0-or-later): https://github.com/zFitness/gow3_android',
        'B4S-Android by PotatoRecomp / DeZer04 (GPL-2.0-or-later): the .pkg reader and the recompiler bridge',
        'shadPS4 (GPL-2.0-or-later), FEX-Emu (MIT), Mesa Turnip and PanVK (MIT)',
        'Bebas Neue font by Dharma Type (SIL Open Font License)',
    ],
}


def drawer_center(t):
    """bsr-android-drawercenter (as Sengoku Basara): the in-game menu as a centred box, fading in and out."""
    if 'bsr-android-drawercenter' in t:
        return t
    t = once(t, '        drawer.setTranslationX(-dp(DRAWER_WIDTH_DP));\n'
                '        drawer.setVisibility(View.VISIBLE);\n'
                '        drawer.animate().translationX(0).setDuration(220).start();\n',
             '        centerPanel(); // bsr-android-drawercenter\n'
             '        drawer.setTranslationX(0);\n'
             '        drawer.setAlpha(0); drawer.setScaleX(0.96f); drawer.setScaleY(0.96f);\n'
             '        drawer.setVisibility(View.VISIBLE);\n'
             '        drawer.animate().alpha(1).scaleX(1).scaleY(1).setDuration(200).start();\n',
             'GameDrawer open (centre)')
    t = once(t, '        drawer.animate().translationX(-dp(DRAWER_WIDTH_DP)).setDuration(200)\n',
             '        drawer.animate().alpha(0).scaleX(0.96f).scaleY(0.96f).setDuration(180) // bsr-android-drawercenter\n',
             'GameDrawer close (centre)')
    return once(t, '    private int dp(float n) {',
                '    /** bsr-android-drawercenter: a box in the middle of the screen: 560 dp wide and 440 dp high at most. */\n'
                '    private void centerPanel() {\n'
                '        android.view.ViewGroup.LayoutParams lp = drawer.getLayoutParams();\n'
                '        if (!(lp instanceof android.widget.FrameLayout.LayoutParams)) return;\n'
                '        android.util.DisplayMetrics m = ctx.getResources().getDisplayMetrics();\n'
                '        android.widget.FrameLayout.LayoutParams f = (android.widget.FrameLayout.LayoutParams) lp;\n'
                '        f.gravity = android.view.Gravity.CENTER;\n'
                '        f.width = Math.min(dp(560), Math.round(m.widthPixels * 0.92f));\n'
                '        f.height = Math.min(dp(440), Math.round(m.heightPixels * 0.8f)); // a box, not the full height\n'
                '        f.leftMargin = 0; f.topMargin = 0; f.rightMargin = 0; f.bottomMargin = 0;\n'
                '        drawer.setLayoutParams(f);\n'
                '        if (drawer.getBackground() instanceof android.graphics.drawable.GradientDrawable)\n'
                '            ((android.graphics.drawable.GradientDrawable) drawer.getBackground().mutate()).setCornerRadius(dp(18));\n'
                '        drawer.setClipToOutline(true);\n'
                '    }\n\n'
                '    private int dp(float n) {', 'GameDrawer centerPanel')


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
    edit(app / 'build.gradle.kts', lambda t: re.sub(r'versionName = "[^"]*"',  # sds-android-version: SDS_VERSION names a build, else the build time
                                                  'versionName = "' + (os.environ.get('SDS_VERSION') or '1.0-sds-' + time.strftime('%Y%m%d.%H%M')) + '"',
         once(t, 'applicationId = "com.lxnis.dmc"', f'applicationId = "{APP_ID}"', 'applicationId')))
    # sds-android-quina: SDS_ID_SUFFIX (sds_android_apk.sh): .quina for the personal APK, else .debug.
    edit(app / 'build.gradle.kts', lambda t: re.sub(r'applicationIdSuffix = "[^"]*"',
         'applicationIdSuffix = "' + os.environ.get('SDS_ID_SUFFIX', '.debug') + '"', t))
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

    # sds-android-bsrui: Load Folder / Load PKG on the first-run page, the game read straight from the .pkg
    # files (Sengoku Basara's apply_pkg), the stats panel, a personal APK's recomp module, the centred menu.
    B.apply_pkg(main_, java, SDS_GAME)
    B.apply_hud(main_, java)
    B.apply_quina(java) # sds-android-recomp: a personal APK's own recomp module (sds_android_apk.sh)
    edit(java / 'game/drawer/GameDrawer.java', drawer_center)

    # sds-android-cheats: the Cheat tab in the launcher (CheatScreen_sds.kt from sds_cheats_tab.kt), in the in-game
    # menu (CheatPane_sds.java from sds_cheats_pane.java) and the badge over the game (CheatBadgeOverlay_sds.java), as
    # Devil May Cry 4 SE's (dmc4_launcher.py); the runtime side is sds_android_patch.py's sds-android-cheats.
    here = Path(__file__).resolve().parent
    for src_name, dst_rel in (('sds_cheats_tab.kt', 'feature/mods/CheatScreen_sds.kt'),
                              ('sds_cheats_pane.java', 'game/drawer/CheatPane_sds.java'),
                              ('sds_cheats_badge.java', 'game/CheatBadgeOverlay_sds.java')):
        if not (here / src_name).is_file():
            sys.exit(f'STOP: missing {here / src_name}')
        shutil.copyfile(here / src_name, java / dst_rel)
    def cheat_tab(t):
        if 'LauncherTab.CHEAT' in t:
            return t
        t = once(t, 'private enum class LauncherTab { HOME, SETTINGS, MODS, ABOUT }',
                 'private enum class LauncherTab { HOME, SETTINGS, MODS, CHEAT, ABOUT } // sds-android-cheats', 'LauncherTab')
        t = once(t, 'import com.gow3.android.feature.mods.ModsScreen\n',
                 'import com.gow3.android.feature.mods.ModsScreen\nimport com.gow3.android.feature.mods.CheatScreen\n',
                 'LauncherScreen import')
        t = once(t, '        LauncherTab.MODS -> ModsScreen()\n',
                 '        LauncherTab.MODS -> ModsScreen()\n        LauncherTab.CHEAT -> CheatScreen() // sds-android-cheats\n',
                 'LauncherScreen tab content')
        t = once(t, '            NavItem(LauncherTab.MODS, selectedTab == LauncherTab.MODS, stringResource(R.string.nav_mods), "☰", onTabSelected)\n',
                 '            NavItem(LauncherTab.MODS, selectedTab == LauncherTab.MODS, stringResource(R.string.nav_mods), "☰", onTabSelected)\n'
                 '            NavItem(LauncherTab.CHEAT, selectedTab == LauncherTab.CHEAT, "Cheat", "⚔", onTabSelected)\n',
                 'LauncherScreen bottom item')
        t = once(t, '        RailItem(LauncherTab.MODS, selectedTab == LauncherTab.MODS, stringResource(R.string.nav_mods), "☰", onTabSelected)\n',
                 '        RailItem(LauncherTab.MODS, selectedTab == LauncherTab.MODS, stringResource(R.string.nav_mods), "☰", onTabSelected)\n'
                 '        Spacer(Modifier.height(10.dp))\n'
                 '        RailItem(LauncherTab.CHEAT, selectedTab == LauncherTab.CHEAT, "Cheat", "⚔", onTabSelected)\n',
                 'LauncherScreen rail item')
        return t
    edit(java / 'ui/LauncherScreen.kt', cheat_tab)
    edit(java / 'game/drawer/DrawerTab.java', lambda t: t if 'CHEAT' in t else once(t,
         '    GRAPHICS,\n    CONTROLS\n', '    GRAPHICS,\n    CONTROLS,\n    CHEAT // sds-android-cheats\n', 'DrawerTab'))
    edit(java / 'game/drawer/DrawerTabSpec.java', lambda t: t if 'case CHEAT' in t else once(t,
         '            case CONTROLS: return new DrawerTabSpec(R.string.drawer_tab_controls, R.drawable.ic_gamepad);\n',
         '            case CONTROLS: return new DrawerTabSpec(R.string.drawer_tab_controls, R.drawable.ic_gamepad);\n'
         '            case CHEAT: return new DrawerTabSpec(R.string.sds_drawer_tab_cheat, R.drawable.ic_cheats); // sds-android-cheats\n',
         'DrawerTabSpec'))
    def cheat_drawer(t):
        if 'CheatPane' in t:
            return t
        t = once(t, '        registerPane(new ControlsPane(ctx, callbacks));\n',
                 '        registerPane(new ControlsPane(ctx, callbacks));\n        registerPane(new CheatPane(ctx)); // sds-android-cheats\n',
                 'GameDrawer pane')
        return once(t, '        if (pane instanceof ControlsPane) return DrawerTab.CONTROLS;\n',
                    '        if (pane instanceof ControlsPane) return DrawerTab.CONTROLS;\n'
                    '        if (pane instanceof CheatPane) return DrawerTab.CHEAT; // sds-android-cheats\n', 'GameDrawer tabOf')
    edit(java / 'game/drawer/GameDrawer.java', cheat_drawer)
    edit(java / 'game/GameActivity.java', lambda t: t if 'CheatBadgeOverlay' in t else once(t,
         '        screen.addView(perfHud,frame(-1,-1,Gravity.CENTER));\n',
         '        screen.addView(perfHud,frame(-1,-1,Gravity.CENTER));\n'
         '        screen.addView(new CheatBadgeOverlay(this),frame(-1,-1,Gravity.CENTER)); // sds-android-cheats\n',
         'GameActivity cheat badge'))
    edit(main_ / 'res/values/strings.xml', lambda t: t if 'sds_drawer_tab_cheat' in t else once(t, '</resources>',
         '    <!-- sds-android-cheats -->\n'
         '    <string name="sds_drawer_tab_cheat">Cheat</string>\n'
         '    <string name="sds_cheat_health">Infinite Health</string>\n'
         '    <string name="sds_cheat_magic">Infinite Magic</string>\n'
         '    <string name="sds_cheat_onehit">1 Hit Kill</string>\n</resources>', 'strings.xml cheats'))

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

    # sds-android-layout: the same Home as Basara (bsr_launcher_custom): a one-tap resolution row and
    # Edit layout (hold a part to move it, hide it, gaps); Download/sds_home_layout.json.
    custom = Path(__file__).resolve().parent / 'bsr_launcher_custom/app/src/main/java/com/gow3/android'
    for rel, fix in (('feature/home/HomeScreen.kt', lambda t: t.replace('R.drawable.ic_profile_bsr', 'R.drawable.ic_profile_sds')
                      .replace('bsr_home_layout.json', 'sds_home_layout.json')
                      .replace('0xFFD81E2A', '0xFF8B3DFF').replace('0xFF23408F', '0xFF5B2BB5').replace('0xFF1C2F6E', '0xFF3A1F7A')),
                     ('data/model/MobilePresets.kt', lambda t: t),
                     ('game/PerfHudOverlay.java', B.hud_race)):  # bsr-android-hud2: temps, battery, top-left; bsr-android-hudrace
        if (custom / rel).is_file():
            (main_ / 'java/com/gow3/android' / rel).write_text(fix((custom / rel).read_text(encoding='utf-8')), encoding='utf-8')
            print(f'Seven Deadly Sins launcher: {rel} from Basara (layout)')

    # mtk-android-drivers: the driver download list with PanVK for Mali (faux123, JimVulkan Mesa 27)
    # next to the Turnip builds: Basara's list (bsr_launcher_custom) when it is there.
    sources = Path(__file__).resolve().parent / 'bsr_launcher_custom/app/src/main/assets/driver_sources.json'
    if sources.is_file():
        shutil.copyfile(sources, main_ / 'assets' / 'driver_sources.json')
        print('Seven Deadly Sins launcher: driver downloads with PanVK (Mali) and Turnip (Adreno)')

    # Seven Deadly Sins theme over every colour in the launcher.
    themed = 0
    for path in [p for p in main_.rglob('*') if p.is_file() and p.suffix in ('.xml', '.kt', '.java')]:
        text = path.read_text(encoding='utf-8')
        new = vergil(text)
        if new != text:
            path.write_text(new, encoding='utf-8')
            themed += 1
    print(f'Seven Deadly Sins launcher: theme in {themed} files')

    # sds-android-bsrui: Sengoku Basara's redesign: Home (resolution, FPS limit, driver, Lossless.dll, support row,
    # LAUNCH), Settings (General with LOAD PKG, Performance, Controls, Driver), About with credits, violet.
    edit(main_ / 'res/values/strings.xml', lambda t: re.sub(r'<string name="settings_subtitle">[^<]*</string>',
         '<string name="settings_subtitle">Game folders, GPU driver, performance and controls.</string>', t))
    (java / 'feature/mods/ShadowCard_sds.kt').write_text(SHADOW_CARD_KT, encoding='utf-8') # sds-android-shadowq
    B.apply_ui(dst, main_, java, SDS_GAME)
    # sds-android-reso360: 360p as a render_resolution option, as Basara (bsr-android-reso3); shown because the
    # catalog has "Resolution Patch - 360p" (480p is gow3_android's own option).
    B.edit(java / 'data/model/LaunchParams.kt', lambda t: t if '"360p"' in t else B.once(t,
           '                LaunchOption("480p", R.string.param_option_480p),\n',
           '                LaunchOption("360p", R.string.param_option_360p), // sds-android-reso360\n'
           '                LaunchOption("480p", R.string.param_option_480p),\n',
           'LaunchParams 360p option'))

    left = [str(p.relative_to(dst)) for p in main_.rglob('*') if p.is_file() and p.suffix in ('.xml', '.kt', '.java')
            and re.search(r'DmC|God of War|战神', p.read_text(encoding='utf-8', errors='replace'))]
    print(f'Seven Deadly Sins launcher: {dst} (app id {APP_ID}, "{APP_NAME}", gow3_android layout, {renamed} code files renamed, '
          f'{len(copies)} images)')
    if left:
        print('  still mentioning DmC/God of War: ' + ', '.join(left))


if __name__ == '__main__':
    main()
