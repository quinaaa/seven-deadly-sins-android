#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Builds The Seven Deadly Sins: Knights of Britannia APK from dmc_android on Nobara, like DMC4 SE's (sds-android-bsrui):
#   1. re4/tr/tde/sds/bsr/kr/dw8/dmc4_android_patch.py   the shared runtime's game work and SDS's (Unity support:
#                                 plugins, Dlsym, Mono GC signals; on-phone linker; run-bionic settings for CUSA08054);
#                                 bsr_recomp_patch.py (B4S-Android's recompiler bridge) when B4S-Android is there
#   2. dmc_android_apk.sh         SDK/NDK/JDK, Bionic deps and runtime (FEX, libgow3gpu, gow3-probe)
#   3. sds_launcher.py            android-launcher-sds: app id com.lxnis.sevendeadlysins, Basara's launcher (violet,
#                                 Load Folder / Load PKG, stats panel, centred menu), the launcher's own art
#   4. gradle :app:assembleDebug  in android-launcher-sds
#   bash sds_android_apk.sh             build -> Seven-Deadly-Sins-debug.apk next to this script
#                                       (with your recomp module: Seven-Deadly-Sins-quina.apk, com.lxnis.sevendeadlysins.quina)
#   bash sds_android_apk.sh install     build and install over adb
#   bash sds_android_apk.sh release     public build: never a recomp module
#   SDS_VERSION=0.3.0 bash sds_android_apk.sh release   -> Seven-Deadly-Sins-v0.3.0.apk
#   SDS_SKIP_RUNTIME=1 bash sds_android_apk.sh   launcher only (runtime from the last build)
#   The personal build carries your own recomp module (sds_recomp/recomp.so or ../PS4/sds_recomp/, made by
#   sds_make_recomp.sh) if any: for your own phones only, never shared (SDS_PERSONAL=0: leave it out).
# The APK contains no game code and no game artwork (sds_assets_violet: the launcher's own art).
# Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android), GPL-2.0-or-later.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
install=0 release=0
for arg in "$@"; do
    case $arg in
        install) install=1 ;;
        release) release=1 ;;
        *) echo "Argumen tidak dikenal: $arg (pakai: install, release)" >&2; exit 1 ;;
    esac
done
assets=$here/sds_assets_violet apk_name=Seven-Deadly-Sins-debug.apk
if [[ $release == 1 ]]; then
    apk_name=Seven-Deadly-Sins-release.apk # sds_assets_violet is the launcher's own art
    [[ -z ${SDS_VERSION:-} ]] || apk_name=Seven-Deadly-Sins-v$SDS_VERSION.apk
fi
# sds-android-recomp (as bsr-android-quina): the debug build puts the recomp module made from your own eboot (sds_recomp/recomp.so) into the
# APK; the launcher installs it into files/quina_b4s (QuinaRecomp.java) and the game runs without FEX for its own
# code. The module is made from the game's code: a release build never holds it.
# Looked for at Project/sds_recomp/recomp.so, then ../PS4/sds_recomp/recomp.so; a file under 1 MB is no module.
personal=0 recomp_so=
for f in "$here/sds_recomp/recomp.so" "$here/../PS4/sds_recomp/recomp.so"; do
    if [[ -f $f && $(stat -c %s "$f") -gt 1048576 ]]; then recomp_so=$(cd "$(dirname "$f")" && pwd)/recomp.so; break; fi
done
if [[ $release == 0 && ${SDS_PERSONAL:-1} != 0 && -n $recomp_so ]]; then personal=1; fi
# sds-android-quina: the personal APK (recomp module) is com.lxnis.sevendeadlysins.quina, named ...-quina.apk; every other
# build (the release too: earlier players update in place, saves kept) stays com.lxnis.sevendeadlysins.debug.
id_suffix=.debug
if [[ $personal == 1 ]]; then
    id_suffix=.quina apk_name=Seven-Deadly-Sins${SDS_VERSION:+-v$SDS_VERSION}-quina.apk
fi
export SDS_ID_SUFFIX=$id_suffix
repo=${SDS_REPO:-$here/dmc_android}
deps=$here/dmc_deps
for f in re4_android_patch.py tr_android_patch.py tde_android_patch.py sds_android_patch.py bsr_android_patch.py kr_android_patch.py \
         dw8_android_patch.py dmc4_android_patch.py bsr_launcher.py sds_launcher.py dmc_android_apk.sh; do
    [[ -f $here/$f ]] || { echo "Tidak ada: $here/$f" >&2; exit 1; }
done

[[ -d $assets ]] || { echo "Tidak ada: $assets (ikon, wallpaper, foto profil)" >&2; exit 1; }
echo "== 1. Patch runtime (RE4, Tomb Raider, SDS, Basara 4, KR, Dynasty Warriors 8 XL, DMC4SE, lalu SDS lagi)"
(cd "$repo" && python3 "$here/re4_android_patch.py" && python3 "$here/tr_android_patch.py" &&
    python3 "$here/tde_android_patch.py" && python3 "$here/sds_android_patch.py" &&
    python3 "$here/bsr_android_patch.py" && python3 "$here/kr_android_patch.py" &&
    python3 "$here/dw8_android_patch.py" && python3 "$here/dmc4_android_patch.py" &&
    python3 "$here/sds_android_patch.py" && # sds-android-mali: SDS's settings after the shared work
    # bsr-android-recomp: B4S-Android's recompiler bridge, when B4S-Android is cloned next to dmc_android
    # (on only with BSR_RECOMP in bsr.env and a module made from the player's own eboot).
    { [[ ! -d $here/B4S-Android ]] || python3 "$here/bsr_recomp_patch.py" . "$here/B4S-Android"; })

if [[ ${SDS_SKIP_RUNTIME:-0} != 1 ]]; then
    echo "== 2. Runtime Android (lewat dmc_android_apk.sh; bagian yang sudah ada dilewati)"
    bash "$here/dmc_android_apk.sh" "$repo"
fi
[[ -x $repo/out/bionic/bin/gow3-probe ]] || { echo "Runtime belum di-build (out/bionic)." >&2; exit 1; }

echo "== 3. Launcher The Seven Deadly Sins: Knights of Britannia"
python3 "$here/sds_launcher.py" "$repo" "$assets"
quina=$repo/android-launcher-sds/app/src/main/assets/quina # sds-android-recomp
rm -rf "$quina"
if [[ $personal == 1 ]]; then
    mkdir -p "$quina"
    cp -f "$recomp_so" "$quina/bsr_recomp.so"
    echo "APK debug: modul recomp ikut dari $recomp_so ($(du -h "$quina/bsr_recomp.so" | cut -f1)), hanya untuk HP sendiri"
fi

echo "== 4. APK"
export ANDROID_HOME=${ANDROID_HOME:-$HOME/Android/Sdk} ANDROID_SDK_ROOT=${ANDROID_HOME:-$HOME/Android/Sdk}
for jdk in /usr/lib/jvm/java-21-openjdk /usr/lib/jvm/java-21 "$deps/jdk-21"; do
    [[ -x $jdk/bin/javac ]] && { export JAVA_HOME=$jdk; break; }
done
[[ -n ${JAVA_HOME:-} ]] || { echo "JDK 21 belum ada: jalankan dmc_android_apk.sh dulu." >&2; exit 1; }
[[ -x $deps/bin/shasum ]] && export PATH=$deps/bin:$PATH
export PATH=$JAVA_HOME/bin:$PATH
cd "$repo/android-launcher-sds"
printf 'sdk.dir=%s\n' "$ANDROID_HOME" > local.properties
./gradlew --no-daemon :app:assembleDebug
apk=$(ls -t app/build/outputs/apk/debug/*.apk | head -1)
# sds-android-recomp: only a personal build may hold the module; any other APK with it is refused.
has_mod=$(python3 -c 'import sys,zipfile; print(int(any(n.startswith("assets/quina/") for n in zipfile.ZipFile(sys.argv[1]).namelist())))' "$apk")
if [[ $personal != 1 && $has_mod == 1 ]]; then
    rm -f "$apk"; echo "STOP: APK rilis berisi modul recomp; APK dihapus." >&2; exit 1
fi
if [[ $personal == 1 && $has_mod != 1 ]]; then
    echo "STOP: modul recomp tidak masuk ke APK debug." >&2; exit 1
fi
cp -f "$apk" "$here/$apk_name"
echo "Selesai: $here/$apk_name ($(du -h "$here/$apk_name" | cut -f1)), paket com.lxnis.sevendeadlysins$id_suffix"
if [[ $install == 1 ]]; then
    adb=$(command -v adb || echo "$ANDROID_HOME/platform-tools/adb")
    "$adb" install -r "$here/$apk_name"
fi
