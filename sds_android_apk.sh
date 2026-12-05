#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Builds The Seven Deadly Sins: Knights of Britannia APK (debug) from dmc_android on Nobara:
#   1. re4/tr/tde_android_patch.py + sds_android_patch.py   runtime imports, GPU fixes, Unity support
#                                 (plugins, Dlsym, Mono GC signals, special pad), on-phone linker
#                                 (empty TLS, linked-exports.txt), run-bionic.sh settings for CUSA08054
#   2. dmc_android_apk.sh         SDK/NDK/JDK, Bionic deps and runtime (FEX, libgow3gpu, gow3-probe);
#                                 also refreshes DmC-android-debug.apk with the same runtime
#   3. sds_launcher.py            android-launcher-sds: app id com.lxnis.sevendeadlysins, names,
#                                 theme, icon, wallpaper, Meliodas
#   4. gradle :app:assembleDebug  in android-launcher-sds
#   bash sds_android_apk.sh            build -> Seven-Deadly-Sins-debug.apk next to this script
#   bash sds_android_apk.sh install    build and install over adb (next to the other ports)
#   SDS_SKIP_RUNTIME=1 bash sds_android_apk.sh   launcher only (runtime from the last build)
# The APK contains no game code. Its icon, wallpaper and profile picture come from sds_assets/
# (made from your dump's sce_sys/icon0.png and pic1.png): keep this APK for yourself.
# Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android).
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
install=0
for arg in "$@"; do
    case $arg in
        install) install=1 ;;
        *) echo "Argumen tidak dikenal: $arg (pakai: install)" >&2; exit 1 ;;
    esac
done
assets=$here/sds_assets apk_name=Seven-Deadly-Sins-debug.apk
repo=${SDS_REPO:-$here/dmc_android}
deps=$here/dmc_deps
for f in re4_android_patch.py tr_android_patch.py tde_android_patch.py sds_android_patch.py sds_launcher.py dmc_android_apk.sh; do
    [[ -f $here/$f ]] || { echo "Tidak ada: $here/$f" >&2; exit 1; }
done
[[ -d $assets ]] || { echo "Tidak ada: $assets (ikon, wallpaper, foto profil)" >&2; exit 1; }

echo "== 1. Patch runtime (RE4, Tomb Raider, The Seven Deadly Sins)"
(cd "$repo" && python3 "$here/re4_android_patch.py" && python3 "$here/tr_android_patch.py" &&
    python3 "$here/tde_android_patch.py" && python3 "$here/sds_android_patch.py")

if [[ ${SDS_SKIP_RUNTIME:-0} != 1 ]]; then
    echo "== 2. Runtime Android (lewat dmc_android_apk.sh; bagian yang sudah ada dilewati)"
    bash "$here/dmc_android_apk.sh" "$repo"
fi
[[ -x $repo/out/bionic/bin/gow3-probe ]] || { echo "Runtime belum di-build (out/bionic)." >&2; exit 1; }

echo "== 3. Launcher The Seven Deadly Sins: Knights of Britannia"
python3 "$here/sds_launcher.py" "$repo" "$assets"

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
cp -f "$apk" "$here/$apk_name"
echo "Selesai: $here/$apk_name ($(du -h "$here/$apk_name" | cut -f1))"
if [[ $install == 1 ]]; then
    adb=$(command -v adb || echo "$ANDROID_HOME/platform-tools/adb")
    "$adb" install -r "$here/$apk_name"
fi
