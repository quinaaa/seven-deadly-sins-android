#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Runs The Seven Deadly Sins: Knights of Britannia (CUSA08054, Unity) on the desktop build of
# dmc_android (bash dmc_android_build.sh, after the dmc, wa, dmc4, re4, tr, tde patches and
# sds_android_patch.py). Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android).
#   bash sds_android_run.sh            play
#   bash sds_android_run.sh --check    only list imports the runtime still lacks (--check-imports)
# Log: $out/run.log. SDS_LOG=1 prints each offline answer (PSN, PS VR, save memory) once.
# SDS_TIMEOUT=60 stops after 60 s and writes every thread's stack to the log (for hangs).
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
repo=${SDS_REPO:-$here/dmc_android}
game=${SDS_GAME:-/run/media/anisa/e98f7099-1fcf-4b2d-bf22-10f79ec537d7/PS4/CUSA08054}
out=${SDS_OUT:-/run/media/anisa/201b851b-6d87-4a19-9a80-f5643a1f35a8/PS4/sds_android_out}
user=${SDS_USER:-/run/media/anisa/201b851b-6d87-4a19-9a80-f5643a1f35a8/PS4/sds_android_user}
probe=$repo/out/desktop/dmc-probe
scripts=$repo/scripts
[[ -x $probe ]] || { echo "Belum di-build: cd $repo; bash $here/dmc_android_build.sh ." >&2; exit 1; }
[[ -f $repo/src/runtime_sds.c ]] || { echo "Patch SDS belum dipasang: cd $repo; python3 $here/sds_android_patch.py" >&2; exit 1; }
[[ -f $game/eboot.bin ]] || { echo "Folder game tidak berisi eboot.bin: $game" >&2; exit 1; }
mkdir -p "$out" "$user/gpu" "$user/savedata_memory"

export GOW3_GPU_USER_DIR=$user/gpu
export GOW3_CONFIG=${GOW3_CONFIG:-$user/sds.ini}
export GOW3_VK_RECORD_THREAD=${GOW3_VK_RECORD_THREAD:-0}
export GOW3_DRAW_PIPE=${GOW3_DRAW_PIPE:-0}
export GOW3_UPSCALER=${GOW3_UPSCALER:-off}
export GOW3_OBJECT_MOTION=${GOW3_OBJECT_MOTION:-0}
export GOW3_NAN_GUARD=${GOW3_NAN_GUARD:-0}
export GOW3_TOGGLE_FILE=$out/toggles.txt
# Unity plays through sceAudioOut / Audio3d AudioOut ports (no Ngs2 import).
export GOW3_NGS2=0
# Plugins Unity loads by path and calls by name (src/runtime_sds.c).
export GOW3_LINKED_EXPORTS=$out/linked-exports.txt
# PlayerPrefs (SaveDataMemory2) live here.
export SDS_SAVE_DIR=$user/savedata_memory
gpu_lib=$repo/out/desktop/gpu-clang/libgow3gpu.so
stamp="$(stat -c %Y "$gpu_lib" 2>/dev/null || echo 0)"
if [[ $(cat "$user/gpu/cache.stamp" 2>/dev/null) != "$stamp" ]]; then
    rm -rf "$user/gpu/cache/CUSA08054" "$user/gpu/cache/CUSA08054.zip"
    echo "$stamp" > "$user/gpu/cache.stamp"
fi
echo "${SDS_TOGGLES:-576456354256920576}" > "$GOW3_TOGGLE_FILE"

# libc, Fios2 and NpToolkit2 from sce_module, Mono and the native plugins from Media.
modules=(libc.prx libSceFios2.prx libSceNpToolkit2.prx
         ../Media/Modules/mono-ps4.prx ../Media/Modules/MonoAssembliesPS4.prx)
for plugin in "$game"/Media/Plugins/*.prx; do modules+=("../Media/Plugins/$(basename "$plugin")"); done
if [[ ! -f $out/boot-linked.bin || ! -f $out/linked-exports.txt || $game/eboot.bin -nt $out/boot-linked.bin ||
      $scripts/link_modules.py -nt $out/boot-linked.bin || $probe -nt $out/boot-linked.bin ]]; then
    python3 "$scripts/prepare.py" "$game" --out "$out"
    python3 "$scripts/link_modules.py" "$game" --out "$out" --modules "${modules[@]}"
fi
python3 "$scripts/content_profile.py" "$game" --out "$out" --sku full
args=("$out/boot-linked.bin" --content-profile "$out/content.bin" --app0 "$game" --user "$user" --timeout "${SDS_TIMEOUT:-0}")
[[ ${1:-} == --check ]] && args+=(--check-imports)
cd "$out"
set +e
{
    echo "SDS: ${#modules[@]} modules linked, record thread $GOW3_VK_RECORD_THREAD, draw pipe $GOW3_DRAW_PIPE"
    "$probe" "${args[@]}"
} 2>&1 | tee "$out/run.log"
status=${PIPESTATUS[0]}
echo "Exit: $status (log: $out/run.log)"
exit "$status"
