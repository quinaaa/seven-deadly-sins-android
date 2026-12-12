#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# sds-android-unlock: every character unlocked in The Seven Deadly Sins' save on the phone (v01.03), with the game's
# own save code (sds_unlock/SdsUnlock.exe, Mono): savedata.dat is pulled over adb, kept as a backup in
# sds_hp/save_backup/, unlocked, checked the way the game checks it, and put back. Your own save and game files only.
#   bash sds_unlock_chars.sh            (Mono: sudo dnf install mono-core)
#   bash sds_unlock_chars.sh restore    puts the newest backup back
#   bash sds_unlock_chars.sh zip        only makes sds_hp/SDS-Saves-unlocked.zip (nothing is put on the phone)
# Every run also writes sds_hp/SDS-Saves-unlocked.zip: the phone's savedata/ tree with the unlocked savedata.dat, in
# the launcher's save layout (savedata/1/CUSA08054/...), for IMPORT SAVE in the launcher (sds-android-savezip).
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
pkg=${SDS_PKG:-com.lxnis.sevendeadlysins.quina}
managed=${SDS_MANAGED:-/run/media/anisa/e98f7099-1fcf-4b2d-bf22-10f79ec537d7/PS4/CUSA08054/Media/Managed}
backup=$here/sds_hp/save_backup
mkdir -p "$backup"
command -v mono > /dev/null || { echo "Mono belum ada: sudo dnf install mono-core" >&2; exit 1; }
[[ -f $managed/Assembly-CSharp.dll ]] || { echo "Tidak ada: $managed/Assembly-CSharp.dll (SDS_MANAGED=...)" >&2; exit 1; }

save=$(adb shell "run-as $pkg find files -name savedata.dat -path '*data*' 2>/dev/null" | tr -d '\r' | head -1)
[[ -n $save ]] || { echo "Save SDS tidak ditemukan di $pkg (main sekali sampai game menyimpan)" >&2; exit 1; }
echo "Save di HP: $save"
adb shell am force-stop "$pkg"

push() { # $1: file on the PC
    adb push "$1" /data/local/tmp/sds_savedata.dat > /dev/null
    adb shell "run-as $pkg cp /data/local/tmp/sds_savedata.dat '$save'"
    adb shell rm -f /data/local/tmp/sds_savedata.dat
}

if [[ ${1:-} == restore ]]; then
    last=$(ls -t "$backup"/savedata_*.dat 2>/dev/null | head -1)
    [[ -n $last ]] || { echo "Belum ada cadangan di $backup" >&2; exit 1; }
    push "$last"
    echo "Dikembalikan: $last"
    exit 0
fi

makezip() { # $1: the unlocked savedata.dat -> sds_hp/SDS-Saves-unlocked.zip
    local root=${save%%/savedata/*} tmp
    tmp=$(mktemp -d)
    adb exec-out "run-as $pkg tar -C '$root' -cf - savedata" > "$tmp/savedata.tar"
    mkdir -p "$tmp/tree" && tar -C "$tmp/tree" -xf "$tmp/savedata.tar"
    [[ -f $tmp/tree/${save#"$root"/} ]] || { echo "savedata.tar tanpa ${save#"$root"/}" >&2; rm -rf "$tmp"; exit 1; }
    cp "$1" "$tmp/tree/${save#"$root"/}"
    python3 -I - "$tmp/tree" "$here/sds_hp/SDS-Saves-unlocked.zip" <<'PY'
import os, sys, zipfile
tree, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out + '.tmp', 'w', zipfile.ZIP_DEFLATED) as z:
    for d, dirs, files in os.walk(os.path.join(tree, 'savedata')):
        dirs.sort()
        rel = os.path.relpath(d, tree)
        z.writestr(rel + '/', b'')
        for f in sorted(files):
            z.write(os.path.join(d, f), os.path.join(rel, f))
os.replace(out + '.tmp', out)
for n in zipfile.ZipFile(out).namelist(): print('  ' + n)
PY
    rm -rf "$tmp"
    echo "Zip untuk launcher: $here/sds_hp/SDS-Saves-unlocked.zip"
}

if [[ ${1:-} == zip ]]; then
    last=$(ls -t "$backup"/unlocked_*.dat 2>/dev/null | head -1)
    [[ -n $last ]] || { echo "Belum ada save unlock di $backup: jalankan dulu bash sds_unlock_chars.sh" >&2; exit 1; }
    makezip "$last"
    exit 0
fi

stamp=$(date +%Y%m%d-%H%M%S)
adb exec-out "run-as $pkg cat '$save'" > "$backup/savedata_$stamp.dat"
echo "Cadangan: $backup/savedata_$stamp.dat ($(stat -c %s "$backup/savedata_$stamp.dat") byte)"
mono "$here/sds_unlock/SdsUnlock.exe" "$managed" "$backup/savedata_$stamp.dat" "$backup/unlocked_$stamp.dat"
push "$backup/unlocked_$stamp.dat"
makezip "$backup/unlocked_$stamp.dat"
echo "Selesai: semua karakter terbuka. Buka SDS seperti biasa (kembalikan: bash sds_unlock_chars.sh restore)."
