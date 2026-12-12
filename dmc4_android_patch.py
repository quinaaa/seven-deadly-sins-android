#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Devil May Cry 4 Special Edition (CUSA01708 v01.00) for the dmc_android runtime (desktop and Android).

Idempotent, marker `dmc4-android`. Run from the dmc_android folder, after dmc_android_patch.py and
wa_android_patch.py:
    python3 ../dmc4_android_patch.py

  1. src/runtime_dmc4.c (new, rewritten every time): the 117 imports the runtime lacks for DMC4SE
     (VoiceQoS, Matching2, TUS, WordFilter, Score, SNS/Facebook, Party, live streaming, video
     recording, Remote Play, screenshots, dialogs, DLC mount, trophy icons, 3 Ngs2 calls, ...):
     network services "signed out", system extras success, dialogs finished, no DLC.
  2. src/runtime.c: runtime_dmc4_resolve, asked after DmC's and Worms' exports.
  3. src/import_names.inc: 3 NIDs whose functions the runtime already has.
  4. gpu/shadps4 shader recompiler (marker `dmc4-android-legacy`, `dmc4-android-nanguard`):
     V_MAC_LEGACY_F32 / V_MAD_LEGACY_F32 with GCN's legacy rule (0 * anything = 0, also for Inf/NaN;
     they were translated as plain IEEE mac/mad, so 0 * Inf became NaN), and GOW3_NAN_GUARD=1 (writes
     0 for NaN colour outputs; 2 also clamps to +-65504) against the full-screen flash when Nero
     shoots. Delete the GPU shader cache after changing either (dmc4_android_run.sh does it).
  5. src/runtime_ngs2.c (new, rewritten every time; marker `dmc4-android-ngs2` in runtime.c): libSceNgs2
     as a host mixer with ATRAC9 (LibAtrac9) and PCM sampler voices, routed through submixer and
     mastering voices into the render buffers. Asked before DmC's silent Ngs2, only with GOW3_NGS2=1.
  6. tools/android/device/run-bionic.sh (marker `dmc4-android-bionic`): DMC4's Android settings,
     the same as dmc4_android_run.sh (Vulkan recording on the calling thread, no draw pipe, no object
     motion, the Ngs2 mixer, the bisected GPU mask); gow3data/dmc4.env (KEY=value lines) overrides.
  7. gpu/shim/gow3_guest_call.h + AvPlayer (marker `dmc4-android-guestcall`): the game's AvPlayer
     callbacks (movie events, memory and file replacements) are called through guest_cpu_call. They
     were called as host functions, which only works on x86-64: on Android FEX the first movie event
     jumped into x86 code as ARM code (SIGILL, "Game stopped 132").
  8. gpu/shim/core/libraries/kernel/threads.h (marker `dmc4-android-detach`): an AvPlayer thread that
     stops itself while another thread joins it got EINVAL from pthread_detach (Bionic), and the
     retried detach threw out of the catch: std::terminate, "Game stopped 134". The handle is now
     let go of instead.
  9. vk_swapchain_ahb.cpp (marker `dmc4-android-ahbswap`): the frame buffers handed to Android are
     R8G8B8A8 in memory; some Turnip builds map them to B8G8R8A8, so the picture came out with red
     and blue swapped (blue/orange). Such a mapping is replaced by R8G8B8A8; GOW3_AHB_FORMAT=
     auto|rgba|bgra|driver (gow3data/dmc4.env) forces a choice. The mapping is logged once.
 10. vk_presenter.cpp (marker `dmc4-android-swizzle`): the game's display buffer (PS4 A8R8G8B8, a
     B8G8R8A8 view) on an R8G8B8A8 image was read through a format-reinterpreting view; Turnip
     v27 swaps red and blue there (blue/orange picture, UI included). The view now keeps the
     image's own channel order and swaps red and blue in its component mapping: the same result,
     without the reinterpretation. GOW3_PRESENT_SWIZZLE=0 goes back to the old view.
 38. vk_scheduler.cpp (marker `dmc4-android-lightbarrier`): GOW3_PASS_BARRIER=2, a lighter pass barrier (shader and copy
     reads wait for the attachment writes, not the next pass's attachment work), to test against the full one (1).
 37. probe.c + run-bionic.sh (marker `dmc4-android-cheats`): cheats (Infinite Health, 1 Hit Kill, Red Orbs, Proud Souls,
     Devil Trigger, Royal Guard) installed at every start, all off; gow3data/cheats.state switches them live.
 36. avplayer_source.cpp (marker `dmc4-android-movieclock`): the movie clock is set for every movie frame, so the
     sprite fix also runs at 480p/360p, where the frames stay 1920x1080.
 35. run-bionic.sh (marker `dmc4-android-moviefix2`): at 480p/360p the sprite keeps its 1920/W coordinate factor.
 34. run-bionic.sh (marker `dmc4-android-moviefix`): with the 480p/360p patches' moviefix (dmc4_launcher.py) the intro
     movie's target keeps 1920x1080 below 540p: the frames stay 1920x1080, the sprite coordinates unchanged.
 33. vk_rasterizer.cpp (marker `dmc4-android-uvmul`): the movie sprite samples the whole 960x540 movie target but
     shows its top-left W/1920: its 16-bit texture coordinates (byte 16 of 32-byte vertices) are multiplied by
     1920/W while movie frames are scaled (DMC4_MOVIE_SPRITE_UVMUL overrides).
 32. texture_cache.cpp (marker `dmc4-android-imagewatch`): GOW3_IMAGE_WATCH=<hex address>[,...] logs the image lookups
     around those addresses (the intro's movie sprite at 540p samples a texture next to the movie's target).
 31. vk_rasterizer.cpp (marker `dmc4-android-spriteuv`): scaling the movie sprite (30) only shrank the cut picture:
     the sprite fills the screen, but its texture coordinates run to W/1920 of the movie target. The sprite
     keeps its size; while movie frames are scaled its coordinates of about W/1920 (H/1080) become 1.
 30. vk_rasterizer.cpp (marker `dmc4-android-moviesprite`): the intro's movie is converted whole into its own
     target, then drawn onto the screen by a 2D sprite (ps 5af574d8) sized for 1920x1080, so at 720p/540p only
     its top-left part showed. While movie frames are scaled, that sprite is scaled by W/1920, H/1080 into the
     back buffer (DMC4_MOVIE_SPRITE=0: off). The movieuv2/movielit experiments are off (DMC4_MOVIE_UV=1: on).
 29. runtime_ngs2.c (marker `dmc4-android-pcmgain`): the movies' sound is in the Ngs2 mix (port 0), as PCM
     sampler voices: DMC4_PCM_GAIN (default 4) for them; port 1's gain back to 2 (that port stays silent).
 28. translate.cpp (marker `dmc4-android-movielit`) + run-bionic.sh (`dmc4-android-cacheres`): the movie draws
     have neither coordinates nor constants, so the pixel shader's literals for 1920x1080 (1/1920, 1/1080,
     ...) are set for the back buffer in DMC4_MOVIE_PS (logged); DMC4's shader cache is cleared when the
     resolution changes. runtime_audio.c (marker `dmc4-android-levels`): GOW3_AUDIO_LEVELS=1 logs each
     port's peak and volumes every 5 s (the quiet movies).
 27. vk_rasterizer.cpp (marker `dmc4-android-movieuv2`) + run-bionic.sh (`dmc4-android-moviegain2`): the movie
     quad has no coordinates in its vertices, so the movie draws' constants made for a 1920x1080 screen
     are set for the WxH frame (and logged); the movies' sound (port 1) at gain 4 (was 2, very quiet).
 26. avplayer_source.cpp + vk_rasterizer.cpp (marker `dmc4-android-movieuv`): at 720p/540p the cutscene movies
     showed only their top-left part (the intro: "CAPCOM PRESENTS" cut): the movie quad's texture
     coordinates run to W/1920 (the game maps a 1920x1080 movie 1:1), the frames are WxH. While movie
     frames are being scaled, those coordinates of the movie draws (DMC4_MOVIE_PS, default c53a4610;
     * = any) become 1. DMC4_MOVIE_UV=0 in dmc4.env turns it off.
 25. run-bionic.sh (marker `dmc4-android-barrier`): a memory barrier after every render pass on every GPU
     (GOW3_PASS_BARRIER=1, before only on Mali): the black flashes in gameplay and cutscenes went away
     (Adreno/Turnip, 2026-12-11). GOW3_PASS_BARRIER=0 in dmc4.env turns it off.
 24. run-bionic.sh (marker `dmc4-android-easy`): shaders compiled before their draws, 2560 MiB on 7-10 GB phones
     (the black flashes; DMC4_ASYNC=1 / GOW3_GC_BUDGET_MB in dmc4.env override).
 23. vk_rasterizer.cpp + run-bionic.sh (marker `dmc4-android-shadowfill`): Shadows OFF leaves out every caster and
     fills the shadow map with a far value once a frame: nothing shadowed, no leftovers, not darker.
 22. run-bionic.sh (marker `dmc4-android-shadows`): Shadows OFF (dmc.ini dmc_shadows=0) skips the shadow-map casters.
 21. run-bionic.sh (marker `dmc4-android-blitoff`): Basara's copy fix (BSR_BLIT_VS) off for DMC4; gckeep off by default.
 20. texture_cache.cpp + run-bionic.sh (marker `dmc4-android-gckeep`): GPU-drawn images that cannot be written
     back are not evicted (they came back black: the black flashes).
 19. run-bionic.sh (marker `dmc4-android-mem2`): the texture budget by RAM as Basara (4096 / 2048 / 1024 MiB).
 18. run-bionic.sh (marker `dmc4-android-recomp`): a personal APK's recomp module (files/quina_b4s), B4S's bridge.
 17. avplayer_source.cpp (marker `dmc4-android-moviefit`) and runtime_audio.c (marker
     `dmc4-android-portgain`): DMC4SE draws its cutscene movies 1:1 in pixels, so at 720p/540p only
     the top-left part of a 1920x1080 movie showed; AvPlayer frames are scaled to DMC4_FIT_SIZE.
     The movies' sound is AvPlayer audio on port 1 (8 ch float, not the 16-bit port of 16):
     GOW3_AUDIO_PORT_GAIN="id=gain,..." (run-bionic: 1=2.0).
 16. runtime_audio.c (marker `dmc4-android-moviegain`): GOW3_AUDIO_S16_GAIN multiplies 16-bit
     stereo ports (the cutscene movies' sound; Ngs2 has its own gains), each port's format and
     gain logged at open. run-bionic sets 2.0 for DMC4SE.
 15. vk_rasterizer.cpp (marker `dmc4-android-fit`): with 720p/540p some passes (the pre-rendered
     cutscenes) still draw with a 1920x1080 viewport into the smaller back buffer, so only their
     top-left part showed. DMC4_FIT_SIZE=WxH (run-bionic: the back-buffer size) scales such
     draws by W/1920, H/1080 into the target, as Worms' WA_RENDER_HEIGHT does upwards.
 14. run-bionic.sh (marker `dmc4-android-mem`): the texture collector's budget for DMC4SE defaults to
     2048 MiB instead of 4096 (Android's low-memory killer closed the game in mission 2 with
     "memavailable critical"); GOW3_GC_BUDGET_MB in dmc4.env still wins.
 13. aliasing.cpp (marker `dmc4-android-onedim-alias`): the own 1D image of (11) starts from guest
     memory, so a 1D lookup texture the GPU wrote through the 2D image read stale (black scene with
     the HUD still drawn). 1D and 2D images at the same address now alias: a write to one is copied
     into the other (height 1) before it is read.
 12. run-bionic.sh (marker `dmc4-android-reso`): with the launcher's 720p/540p "Resolution Patch"
     (dmc4_launcher.py: the back-buffer size in the eboot's device setup) the screen scissor
     follows viewport scissor 0 as in DmC (GOW3_DMC_SCREEN_SCISSOR=1), so 1080p passes are not cut.
 11. texture_cache.cpp (marker `dmc4-android-onedim`): a 1D texture whose memory a 2D image already
     held was given a 1D view of that 2D image (invalid in Vulkan: desktop drivers let it pass,
     Turnip crashed in mission 2). Such a texture now gets its own 1D image (and the reverse).
Not needed for DMC4SE: SSE4a, fibers (none in its eboot). Audio: the game mixes with Ngs2, which the
runtime keeps silent (DmC used Wwise), so the first runs have no sound.
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')
RUNTIME_DMC4_C = r'''/* dmc4-android: Devil May Cry 4 Special Edition (CUSA01708 v01.00) imports.
 * SPDX-License-Identifier: GPL-2.0-or-later
 * Generated by dmc4_android_patch.py; edit the script, not this file.
 * Network services always answer "signed out" (this port never contacts official servers), system
 * features the port has no use for (Remote Play, live streaming, video recording, screenshots,
 * Share Play, dialogs) report success or a finished dialog. DMC4_LOG=1 prints the signed-out calls. */
#include "runtime.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int d4_log_enabled = -1;
static ABI int32_t d4_ok(void) { return 0; }
static ABI int32_t d4_id(void) { return 1; }                 /* context / request / endpoint id */
static ABI int32_t d4_signed_out(void) {
    if (d4_log_enabled < 0) { const char *e = getenv("DMC4_LOG"); d4_log_enabled = e && *e == '1'; }
    if (d4_log_enabled) fputs("dmc4-android: network call -> signed out\n", stderr);
    return (int32_t)0x80550006;                              /* NP_ERROR_SIGNED_OUT */
}
static ABI int32_t d4_finished(void) { return 3; }          /* common dialog status FINISHED */
static ABI int32_t d4_out1_zero(uint32_t *out) { if (out) *out = 0; return 0; }
static ABI int32_t d4_out2_zero(int64_t unused, uint32_t *out) { (void)unused; if (out) *out = 0; return 0; }
static ABI int32_t d4_out2_false(int32_t user, uint8_t *out) { (void)user; if (out) *out = 0; return 0; }
static ABI int32_t d4_lang_mask(int32_t handle, uint64_t *mask) { (void)handle; if (mask) *mask = ~UINT64_C(0); return 0; }
static ABI int32_t d4_space_kb(const void *mount_point, uint64_t *kb) {
    (void)mount_point;
    if (kb) *kb = UINT64_C(1) << 20;                         /* 1 GiB free */
    return 0;
}
static ABI int32_t d4_no_dlc(void) { return (int32_t)0x80D90005; }             /* APP_CONTENT_ERROR_NOT_FOUND */
static ABI int32_t d4_trophy_unsupported(void) { return (int32_t)0x80551622; } /* NP_TROPHY_ERROR_NOT_SUPPORTED */
static ABI int32_t d4_ngs2_bad_waveform(void) { return (int32_t)0x804A0408; }  /* NGS2_ERROR_INVALID_WAVEFORM_DATA */
static ABI int32_t d4_ngs2_voice_state(uint64_t voice, void *state, uint64_t size) {
    (void)voice;
    if (state && size <= 256) memset(state, 0, size);         /* idle voice (Ngs2 is silent here) */
    return 0;
}
static ABI int32_t d4_rtc_invalid(void) { return (int32_t)0x80010602; }        /* RTC_ERROR_INVALID_PARAMETER */
static ABI int32_t d4_http_invalid(void) { return (int32_t)0x804311fe; }       /* HTTP_ERROR_INVALID_VALUE */

static const struct { const char *key; void *fn; } table[] = {
    {"WWiGuh9XfgQ#libSceErrorDialog", d4_finished}, /* sceErrorDialogUpdateStatus */
    {"9+g9iOq+7kg#libSceInvitationDialog", d4_finished}, /* sceInvitationDialogUpdateStatus */
    {"fjV7C8H0Y8k#libSceNpSnsFacebookDialog", d4_finished}, /* sceNpSnsFacebookDialogUpdateStatus */
    {"h1dR-t5ISgg#libSceWebBrowserDialog", d4_finished}, /* sceWebBrowserDialogUpdateStatus */
    {"YuOW3dDAKYc#libSceHttp", d4_http_invalid}, /* sceHttpUriEscape */
    {"OoTjfxl8-wI#libSceNpSns", d4_id}, /* sceNpSnsFacebookCreateRequest */
    {"IEB+vgVoQbw#libSceNpUtility", d4_id}, /* sceNpWordFilterCreateAsyncRequest */
    {"iCq5xW5KQW4#libSceNpUtility", d4_id}, /* sceNpWordFilterCreateRequest */
    {"r9BgI0PfJZg#libSceNpUtility", d4_id}, /* sceNpWordFilterCreateTitleCtx */
    {"lvNClhNHzxI#libSceVoiceQoS", d4_id}, /* sceVoiceQoSCreateLocalEndpoint */
    {"iqQQW2cBmWU#libSceVoiceQoS", d4_id}, /* sceVoiceQoSCreateRemoteEndpoint */
    {"3OMbYZBaa50#libScePlayGo", d4_lang_mask}, /* scePlayGoGetLanguageMask */
    {"3pCNbVM11UA#libSceNgs2", d4_ngs2_bad_waveform}, /* sceNgs2CalcWaveformBlock */
    {"iprCTXPVWMI#libSceNgs2", d4_ngs2_bad_waveform}, /* sceNgs2ParseWaveformFile */
    {"-TOuuAQ-buE#libSceNgs2", d4_ngs2_voice_state}, /* sceNgs2VoiceGetState */
    {"VANhIWcqYak#libSceAppContent", d4_no_dlc}, /* sceAppContentAddcontMount */
    {"3rHWaV-1KC4#libSceAppContent", d4_ok}, /* sceAppContentAddcontUnmount */
    {"I88KChlynSs#libSceErrorDialog", d4_ok}, /* sceErrorDialogInitialize */
    {"M2ZF-ClLhgY#libSceErrorDialog", d4_ok}, /* sceErrorDialogOpen */
    {"9XAxK2PMwk8#libSceErrorDialog", d4_ok}, /* sceErrorDialogTerminate */
    {"dWM80AX39o4#libSceGameLiveStreaming", d4_ok}, /* sceGameLiveStreamingEnableLiveStreaming */
    {"kvYEw2lBndk#libSceGameLiveStreaming", d4_ok}, /* sceGameLiveStreamingInitialize */
    {"-EHnU68gExU#libSceGameLiveStreaming", d4_ok}, /* sceGameLiveStreamingPermitServerSideRecording */
    {"ycodiP2I0xo#libSceGameLiveStreaming", d4_ok}, /* sceGameLiveStreamingSetPresetSocialFeedbackCommands */
    {"x6deXUpQbBo#libSceGameLiveStreaming", d4_ok}, /* sceGameLiveStreamingSetPresetSocialFeedbackCommandsDescription */
    {"9yK6Fk8mKOQ#libSceGameLiveStreaming", d4_ok}, /* sceGameLiveStreamingTerminate */
    {"8XKR6wa64iQ#libSceInvitationDialog", d4_ok}, /* sceInvitationDialogGetResult */
    {"XvA5KS56wcs#libSceInvitationDialog", d4_ok}, /* sceInvitationDialogInitialize */
    {"0zU0G+wiVLA#libSceInvitationDialog", d4_ok}, /* sceInvitationDialogOpen */
    {"B6HVJtDYxEE#libSceInvitationDialog", d4_ok}, /* sceInvitationDialogTerminate */
    {"Gc5k1qcK4fs#libSceMsgDialog", d4_ok}, /* sceMsgDialogProgressBarInc */
    {"gky0+oaNM4k#libSceNetCtl", d4_ok}, /* sceNetCtlInit */
    {"Z4wwCFiBELQ#libSceNetCtl", d4_ok}, /* sceNetCtlTerm */
    {"cE7wIsqXdZ8#libSceNpAuth", d4_ok}, /* sceNpAuthAbortRequest */
    {"uBESzz4CQws#libSceNpMatching2", d4_ok}, /* sceNpMatching2RegisterRoomMessageCallback */
    {"3e4k2mzLkmc#libSceNpParty", d4_ok}, /* sceNpPartyCheckCallback */
    {"lhYCTQmBkds#libSceNpParty", d4_ok}, /* sceNpPartyInitialize */
    {"kA88gbv71ao#libSceNpParty", d4_ok}, /* sceNpPartyRegisterHandler */
    {"oLYkibiHqRA#libSceNpParty", d4_ok}, /* sceNpPartyTerminate */
    {"pTvAKV1iQkE#libSceNpSns", d4_ok}, /* sceNpSnsFacebookDeleteRequest */
    {"AifdcI1aKas#libSceNpSnsFacebookDialog", d4_ok}, /* sceNpSnsFacebookDialogGetResult */
    {"tdQArULbNQk#libSceNpSnsFacebookDialog", d4_ok}, /* sceNpSnsFacebookDialogInitialize */
    {"Hi3onqHSN6M#libSceNpSnsFacebookDialog", d4_ok}, /* sceNpSnsFacebookDialogOpen */
    {"cdqOFyupRS4#libSceNpSnsFacebookDialog", d4_ok}, /* sceNpSnsFacebookDialogTerminate */
    {"2qSZ0DgwTsc#libSceNpWebApi", d4_ok}, /* sceNpWebApiGetErrorCode */
    {"rAOOqDAxBIk#libSceNpUtility", d4_ok}, /* sceNpWordFilterAbortRequest */
    {"PYFS1H70bDs#libSceNpUtility", d4_ok}, /* sceNpWordFilterDeleteRequest */
    {"t0P5z5yuFPA#libSceNpUtility", d4_ok}, /* sceNpWordFilterDeleteTitleCtx */
    {"xQeIryTX7dY#libSceRemoteplay", d4_ok}, /* sceRemoteplayApprove */
    {"k1SwgkMSOM8#libSceRemoteplay", d4_ok}, /* sceRemoteplayInitialize */
    {"mrNh78tBpmg#libSceRemoteplay", d4_ok}, /* sceRemoteplayProhibit */
    {"BOwybKVa3Do#libSceRemoteplay", d4_ok}, /* sceRemoteplayTerminate */
    {"tIYf0W5VTi8#libSceScreenShot", d4_ok}, /* sceScreenShotDisable */
    {"2xxUtuC-RzE#libSceScreenShot", d4_ok}, /* sceScreenShotEnable */
    {"ahHhOf+QNkQ#libSceScreenShot", d4_ok}, /* sceScreenShotSetOverlayImage */
    {"G7KlmIYFIZc#libSceScreenShot", d4_ok}, /* sceScreenShotSetParam */
    {"isruqthpYcw#libSceSharePlay", d4_ok}, /* sceSharePlayInitialize */
    {"UaLjloJinow#libSceSharePlay", d4_ok}, /* sceSharePlayTerminate */
    {"9kPCz7Or+1Y#libSceSystemService", d4_ok}, /* sceSystemServiceReenableMusicPlayer */
    {"KHvkPQJDMLk#libSceVideoRecording", d4_ok}, /* sceVideoRecordingClose */
    {"7QoTYzVuzto#libSceVideoRecording", d4_ok}, /* sceVideoRecordingOpen */
    {"ZvWzS2wTIMc#libSceVideoRecording", d4_ok}, /* sceVideoRecordingQueryMemSize */
    {"Fc8qxlKINYQ#libSceVideoRecording", d4_ok}, /* sceVideoRecordingSetInfo */
    {"tWoe9IlGAhs#libSceVideoRecording", d4_ok}, /* sceVideoRecordingStart */
    {"OOFxrMY+mfI#libSceVideoRecording", d4_ok}, /* sceVideoRecordingStop */
    {"kE0kdvcHTiY#libSceVoiceQoS", d4_ok}, /* sceVoiceQoSDeleteLocalEndpoint */
    {"H4zqFaDhHW4#libSceVoiceQoS", d4_ok}, /* sceVoiceQoSDeleteRemoteEndpoint */
    {"j9Xt85krooc#libSceVoiceQoS", d4_ok}, /* sceVoiceQoSDisconnect */
    {"ATRGkmbolVM#libSceVoiceQoS", d4_ok}, /* sceVoiceQoSEnd */
    {"U8IfNl6-Css#libSceVoiceQoS", d4_ok}, /* sceVoiceQoSInit */
    {"KCGOxg8iX7s#libSceVoiceQoS", d4_ok}, /* sceVoiceQoSSetConnectionAttribute */
    {"F7wS7FbfumQ#libSceVoiceQoS", d4_ok}, /* sceVoiceQoSSetLocalEndpointAttribute */
    {"vCaW0fgVQmc#libSceWebBrowserDialog", d4_ok}, /* sceWebBrowserDialogGetResult */
    {"ocHtyBwHfys#libSceWebBrowserDialog", d4_ok}, /* sceWebBrowserDialogTerminate */
    {"CoPMx369EqM#libSceGameLiveStreaming", d4_out1_zero}, /* sceGameLiveStreamingGetCurrentStatus */
    {"fZJQzFK4Gv4#libSceVideoRecording", d4_out1_zero}, /* sceVideoRecordingGetStatus */
    {"Oad3rvY-NJQ#libSceNpManager", d4_out2_false}, /* sceNpHasSignedUp */
    {"yeQKjHETi40#libSceGameLiveStreaming", d4_out2_zero}, /* sceGameLiveStreamingGetSocialFeedbackMessagesCount */
    {"g3PNjYKWqnQ#libSceRemoteplay", d4_out2_zero}, /* sceRemoteplayGetConnectionStatus */
    {"lUoqwTQu4Go#libSceUserService", d4_out2_zero}, /* sceUserServiceGetUserColor */
    {"NxEI1KByvCI#libSceRtc", d4_rtc_invalid}, /* sceRtcParseDateTime */
    {"99bMGglFW3I#libSceRtc", d4_rtc_invalid}, /* sceRtcParseRFC3339 */
    {"PMx7N4WqNdo#libSceGameLiveStreaming", d4_signed_out}, /* sceGameLiveStreamingGetSocialFeedbackMessages */
    {"26vWrPAWJfM#libSceNpMatching2", d4_signed_out}, /* sceNpMatching2GetRoomDataExternalList */
    {"Jraxifmoet4#libSceNpMatching2", d4_signed_out}, /* sceNpMatching2GetRoomDataInternal */
    {"5lhvOqheFBA#libSceNpMatching2", d4_signed_out}, /* sceNpMatching2GetRoomMemberDataInternal */
    {"qeF-q5KDtAc#libSceNpMatching2", d4_signed_out}, /* sceNpMatching2GetUserInfoList */
    {"opDpl74pi2E#libSceNpMatching2", d4_signed_out}, /* sceNpMatching2SendRoomChatMessage */
    {"Iw2h0Jrrb5U#libSceNpMatching2", d4_signed_out}, /* sceNpMatching2SendRoomMessage */
    {"meEjIdbjAA0#libSceNpMatching2", d4_signed_out}, /* sceNpMatching2SetUserInfo */
    {"DRA3ay-1DFQ#libSceNpParty", d4_signed_out}, /* sceNpPartyGetId */
    {"8kuIzUw6utQ#libSceNpScore", d4_signed_out}, /* sceNpScoreGetFriendsRanking */
    {"7SuMUlN7Q6I#libSceNpScore", d4_signed_out}, /* sceNpScoreGetFriendsRankingAsync */
    {"9mZEgoiEq6Y#libSceNpScore", d4_signed_out}, /* sceNpScoreGetRankingByNpId */
    {"VtyS8XLBqNE#libSceNpSns", d4_signed_out}, /* sceNpSnsFacebookGetAccessToken */
    {"-SUR+UoLS6c#libSceNpTus", d4_signed_out}, /* sceNpTssGetData */
    {"XOzszO4ONWU#libSceNpTus", d4_signed_out}, /* sceNpTusGetData */
    {"GQHCksS7aLs#libSceNpTus", d4_signed_out}, /* sceNpTusGetDataVUser */
    {"F+eQlfcka98#libSceNpTus", d4_signed_out}, /* sceNpTusGetMultiSlotVariable */
    {"uFxVYJEkcmc#libSceNpTus", d4_signed_out}, /* sceNpTusGetMultiSlotVariableVUser */
    {"4NrufkNCkiE#libSceNpTus", d4_signed_out}, /* sceNpTusSetData */
    {"+RhzSuuXwxo#libSceNpTus", d4_signed_out}, /* sceNpTusSetDataVUser */
    {"c6aYoa47YgI#libSceNpTus", d4_signed_out}, /* sceNpTusSetMultiSlotVariable */
    {"1Cz0hTJFyh4#libSceNpTus", d4_signed_out}, /* sceNpTusSetMultiSlotVariableVUser */
    {"1dMndqL-QgE#libSceNpUtility", d4_signed_out}, /* sceNpWordFilterCensorComment */
    {"ur5SShyG0dk#libSceNpUtility", d4_signed_out}, /* sceNpWordFilterPollAsync */
    {"Jj4mkpFO2gE#libSceNpUtility", d4_signed_out}, /* sceNpWordFilterSanitizeComment */
    {"kLU6hhXsa2A#libSceVoiceQoS", d4_signed_out}, /* sceVoiceQoSConnect */
    {"eZu2RP0Ma3w#libSceVoiceQoS", d4_signed_out}, /* sceVoiceQoSGetLocalEndpointAttribute */
    {"PWokFqab5q4#libSceVoiceQoS", d4_signed_out}, /* sceVoiceQoSReadPacket */
    {"SpxLratrO1Q#libSceVoiceQoS", d4_signed_out}, /* sceVoiceQoSWritePacket */
    {"Gl6w5i0JokY#libSceAppContent", d4_space_kb}, /* sceAppContentDownloadDataGetAvailableSpaceKb */
    {"SaKib2Ug0yI#libSceAppContent", d4_space_kb}, /* sceAppContentTemporaryDataGetAvailableSpaceKb */
    {"HLwz1fRIycA#libSceNpTrophy", d4_trophy_unsupported}, /* sceNpTrophyGetGameIcon */
    {"w4uMPmErD4I#libSceNpTrophy", d4_trophy_unsupported}, /* sceNpTrophyGetGroupIcon */
    {"wTUwGfspKic#libSceNpTrophy", d4_trophy_unsupported}, /* sceNpTrophyGetGroupInfo */
    {"eBL+l6HG9xk#libSceNpTrophy", d4_trophy_unsupported}, /* sceNpTrophyGetTrophyIcon */
};

uintptr_t runtime_dmc4_resolve(const char *name) {
    for (size_t i = 0; i < sizeof(table) / sizeof(*table); ++i)
        if (!strcmp(name, table[i].key)) return (uintptr_t)table[i].fn;
    return 0;
}
'''
DECL_OLD = 'uintptr_t runtime_resolve(const char *name, int is_data) {\n'
DECL_NEW = ('/* dmc4-android: DMC4 Special Edition imports (src/runtime_dmc4.c). */\n'
            'uintptr_t runtime_dmc4_resolve(const char *name);\n' + DECL_OLD)
TAIL_OLD = '    return runtime_wa_resolve(name); /* wa-android */\n'
TAIL_NEW = ('    uintptr_t wa = runtime_wa_resolve(name); /* wa-android */\n'
            '    if (wa) return wa;\n'
            '    return runtime_dmc4_resolve(name); /* dmc4-android */\n')
INC_LINES = ['/* dmc4-android: DMC4 Special Edition NIDs for functions the runtime already exports */', '{"uWyW3v98sU4#libkernel","sceKernelCheckReachability"},', '{"PZku4ZrXJqg#libkernel","sceKernelCancelEventFlag"},', '{"CWVW78Qc3fI#libSceMsgDialog","sceMsgDialogGetStatus"},']


RUNTIME_NGS2_C = r'''/* dmc4-android-ngs2: libSceNgs2 as a small host mixer (sampler -> submixer -> mastering).
 * SPDX-License-Identifier: GPL-2.0-or-later
 * Generated by dmc4_android_patch.py; edit the script, not this file.
 *
 * Enabled with GOW3_NGS2=1 (dmc4_android_run.sh sets it); otherwise DmC's silent Ngs2 stays.
 * Sampler voices play ATRAC9 (LibAtrac9, as runtime_ajm.c) and 16-bit / float PCM waveform blocks,
 * resampled by the voice pitch and the waveform's sample rate. Port patches carry the sound to
 * submixer and mastering voices; mastering voices write the render buffers. Effects (envelopes,
 * filters, reverb, compressor, limiter) are not applied: reverb voices output nothing.
 * Structure layouts follow shadPS4's libSceNgs2 headers (GPL-2.0-or-later).
 * DMC4_NGS2_LOG=1 prints racks, the first use of every voice parameter id and waveform parsing. */
#define _GNU_SOURCE /* recursive mutexes */
#include "runtime.h"
#include "guest_cpu.h"
#include "third_party/LibAtrac9/C/src/libatrac9.h"
#include <math.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NGS2_WAVE_I16LE 0x12u
#define NGS2_WAVE_I16BE 0x13u
#define NGS2_WAVE_F32LE 0x18u
#define NGS2_WAVE_F32BE 0x19u
#define NGS2_WAVE_ATRAC9 0x40u
#define NGS2_RACK_SAMPLER 0x1000u
#define NGS2_RACK_SUBMIXER 0x2000u
#define NGS2_RACK_REVERB 0x2001u
#define NGS2_RACK_MASTERING 0x3000u
#define NGS2_FLAG_INUSE 0x1u
#define NGS2_FLAG_PLAYING 0x2u
#define NGS2_FLAG_PAUSED 0x4u
#define NGS2_INFINITE 0xFFFFFFFFu
#define NGS2_MAX_CH 8
#define NGS2_MAX_PORTS 8
#define NGS2_MAX_MATRICES 8
#define NGS2_MAX_BLOCKS 64
#define NGS2_MAX_GRAIN 4096
#define NGS2_ERR_HANDLE ((int32_t)0x804A0230)
#define NGS2_ERR_WAVEFORM ((int32_t)0x804A0408)
#define NGS2_MAGIC_SYSTEM 0x5359534eu
#define NGS2_MAGIC_RACK 0x4b43524eu
#define NGS2_MAGIC_VOICE 0x4349564eu

typedef struct { uint16_t size; int16_t next; uint32_t id; } ParamHeader;
typedef struct { uint32_t waveform_type, channels, sample_rate, config, frame_offset, frame_margin; } WaveFormat;
typedef struct {
    uint32_t data_offset, data_size, repeats, skip, samples, reserved;
    uint64_t user_data;
} WaveBlock;
typedef struct {
    WaveFormat format;
    uint32_t data_offset, data_size, loop_begin, loop_end, samples;
    uint32_t unit_size, unit_samples, units_per_frame, frame_size, frame_samples, delay_samples;
    uint32_t num_blocks;
    WaveBlock block[4];
} WaveInfo;
typedef struct { void *buffer; uint64_t size; uint32_t waveform_type, channels; } RenderBuffer;
typedef struct {
    uint64_t callback_data, voice;
    uint32_t flag, reserved;
    uint64_t user_data;
    const void *data;
    uint32_t data_size, repeated, attributes, reserved2;
} CallbackInfo;

typedef struct {
    const uint8_t *data;
    uint32_t size, repeats, skip, samples, repeated;
    uint64_t user_data;
} Block;
typedef struct { uint64_t dest; uint32_t input; float volume; int32_t matrix; } Port;
typedef struct Rack Rack;
typedef struct {
    uint32_t magic, index;
    Rack *rack;
    uint32_t flags;
    int setup, stopped, paused;
    uint32_t channels;                 /* output channels of this voice */
    /* sampler */
    WaveFormat format;
    float pitch;
    Block blocks[NGS2_MAX_BLOCKS];
    unsigned head, count;
    const uint8_t *cursor;             /* next byte of the current block */
    uint32_t skip_left, samples_left;  /* current block */
    int block_started;
    void *at9;
    Atrac9CodecInfo at9_info;
    int16_t pcm[256 * NGS2_MAX_CH];
    uint32_t pcm_count, pcm_pos, frames_in_superframe;
    const uint8_t *superframe;         /* current ATRAC9 superframe: in the block or in carry */
    uint32_t sf_off;                   /* next frame's byte in it */
    int sf_active, sf_in_carry;
    uint8_t carry[4096];               /* a superframe split between two stream blocks */
    uint32_t carry_len;
    int data_ended;                    /* the last block ended because its bytes ran out */
    uint32_t stall;                    /* renders spent waiting for stream data */
    float cur[NGS2_MAX_CH], nxt[NGS2_MAX_CH];
    double frac;
    int primed, ended;
    uint64_t decoded, produced, consumed;  /* samples out, samples this block, waveform bytes used */
    const void *waveform;
    uint64_t callback_fn, callback_data;
    uint32_t callback_flags;
    /* mixing */
    Port ports[NGS2_MAX_PORTS];
    float matrix[NGS2_MAX_MATRICES][NGS2_MAX_CH * NGS2_MAX_CH];
    uint32_t matrix_levels[NGS2_MAX_MATRICES];
    uint32_t output_id;
    uint64_t fx_handler, fx_data[3];   /* submixer user effect (the game's own DSP callback) */
    float *input;                      /* submixer / mastering / reverb voices */
} Voice;
typedef struct System System;
struct Rack {
    uint32_t magic, id, num_voices, seq;   /* seq: creation order, for the level log */
    System *system;
    Voice *voices;
    Rack *next;
};
struct System {
    uint32_t magic, sample_rate, grain;
    Rack *racks;
    uint64_t renders;
};

static pthread_mutex_t lock;
static pthread_once_t lock_once = PTHREAD_ONCE_INIT;
static int log_on = -1;
static void lock_init(void) {
    pthread_mutexattr_t a;
    pthread_mutexattr_init(&a);
    pthread_mutexattr_settype(&a, PTHREAD_MUTEX_RECURSIVE);
    pthread_mutex_init(&lock, &a);
}
static void enter(void) { pthread_once(&lock_once, lock_init); pthread_mutex_lock(&lock); }
static void leave(void) { pthread_mutex_unlock(&lock); }
static int verbose(void) {
    if (log_on < 0) { const char *e = getenv("DMC4_NGS2_LOG"); log_on = e && *e >= '1' && *e <= '9' ? *e - '0' : 0; }
    return log_on;
}
/* DMC4_NGS2_LOG=2: every voice event (setup, blocks, play, stop, end); stereo voices only with 2 */
#define TRACE(v, ...) do { if (verbose() >= 2 && (verbose() >= 3 || (v)->format.channels >= 2 || (v)->rack->id != NGS2_RACK_SAMPLER)) { \
    printf("Ngs2 trace: voice %#x:%u ", (v)->rack->id, (v)->index); printf(__VA_ARGS__); putchar('\n'); } } while (0)
static int rack_kind(uint32_t id) {
    switch (id) {
    case NGS2_RACK_SAMPLER: case 0x4001: return 0;
    case NGS2_RACK_SUBMIXER: case 0x4002: return 1;
    case NGS2_RACK_REVERB: return 3;
    case NGS2_RACK_MASTERING: case 0x4003: return 2;
    default: return 1;
    }
}
static Voice *voice_of(uint64_t handle) {
    Voice *v = (Voice *)(uintptr_t)handle;
    return v && v->magic == NGS2_MAGIC_VOICE ? v : NULL;
}

/* ---- waveform parsing (RIFF WAVE: PCM or ATRAC9) ---- */
static int at9_geometry(uint32_t config, Atrac9CodecInfo *info) {
    unsigned char bytes[4];
    memcpy(bytes, &config, 4);
    void *h = Atrac9GetHandle();
    int ok = h && Atrac9InitDecoder(h, bytes) == 0 && Atrac9GetCodecInfo(h, info) == 0;
    if (h) Atrac9ReleaseHandle(h);
    return ok && info->superframeSize > 0 && info->frameSamples > 0 && info->framesInSuperframe > 0;
}
static int32_t parse_riff(const uint8_t *riff, uint64_t size, WaveInfo *info) {
    if (!riff || size < 12 || memcmp(riff, "RIFF", 4) || memcmp(riff + 8, "WAVE", 4)) return NGS2_ERR_WAVEFORM;
    memset(info, 0, sizeof(*info));
    uint16_t tag = 0, channels = 0, block_align = 0, bits = 0;
    uint32_t rate = 0, config = 0, total = 0, delay = 0, loop_start = 0, loop_end = 0, data_off = 0, data_size = 0;
    int have_fmt = 0, have_loop = 0, at9 = 0;
    for (uint64_t p = 12; p + 8 <= size;) {
        uint32_t n;
        memcpy(&n, riff + p + 4, 4);
        const uint8_t *c = riff + p + 8;
        uint64_t avail = size - (p + 8);
        if (!memcmp(riff + p, "fmt ", 4) && n >= 16 && avail >= 16) {
            memcpy(&tag, c, 2); memcpy(&channels, c + 2, 2); memcpy(&rate, c + 4, 4);
            memcpy(&block_align, c + 12, 2); memcpy(&bits, c + 14, 2);
            have_fmt = 1;
            /* WAVE_FORMAT_EXTENSIBLE with the ATRAC9 subformat {47E142D2-36BA-4D8D-88FC-61654F8C836C} */
            static const uint8_t guid[16] = {0xd2,0x42,0xe1,0x47,0xba,0x36,0x8d,0x4d,0x88,0xfc,0x61,0x65,0x4f,0x8c,0x83,0x6c};
            if (tag == 0xFFFE && n >= 48 && avail >= 48 && !memcmp(c + 24, guid, 16)) { at9 = 1; memcpy(&config, c + 44, 4); }
        } else if (!memcmp(riff + p, "fact", 4) && n >= 4 && avail >= 4) {
            memcpy(&total, c, 4);
            if (n >= 8 && avail >= 8) memcpy(&delay, c + 4, 4);
        } else if (!memcmp(riff + p, "smpl", 4) && n >= 60 && avail >= 60) {
            uint32_t loops;
            memcpy(&loops, c + 28, 4);
            if (loops) { memcpy(&loop_start, c + 44, 4); memcpy(&loop_end, c + 48, 4); have_loop = 1; }
        } else if (!memcmp(riff + p, "data", 4)) {
            data_off = (uint32_t)(p + 8); data_size = n;
            break;                         /* the waveform may be only partly in memory after this */
        }
        p += 8 + (uint64_t)n + (n & 1);
    }
    if (!have_fmt || !data_off || !channels || channels > NGS2_MAX_CH || !rate) return NGS2_ERR_WAVEFORM;
    WaveFormat *f = &info->format;
    f->channels = channels; f->sample_rate = rate;
    info->data_offset = data_off; info->data_size = data_size;
    uint32_t unit_samples, unit_size;
    if (at9) {
        Atrac9CodecInfo ai;
        if (!at9_geometry(config, &ai)) return NGS2_ERR_WAVEFORM;
        f->waveform_type = NGS2_WAVE_ATRAC9; f->config = config;
        unit_size = (uint32_t)ai.superframeSize;
        unit_samples = (uint32_t)(ai.frameSamples * ai.framesInSuperframe);
        info->units_per_frame = (uint32_t)ai.framesInSuperframe;
        info->frame_size = unit_size; info->frame_samples = unit_samples;
        if (!total) total = data_size / unit_size * unit_samples;
    } else if (tag == 1 && bits == 16) {
        f->waveform_type = NGS2_WAVE_I16LE; unit_size = block_align ? block_align : 2u * channels; unit_samples = 1;
        total = data_size / unit_size; delay = 0;
        info->units_per_frame = 1; info->frame_size = unit_size; info->frame_samples = 1;
    } else if (tag == 3 && bits == 32) {
        f->waveform_type = NGS2_WAVE_F32LE; unit_size = 4u * channels; unit_samples = 1;
        total = data_size / unit_size; delay = 0;
        info->units_per_frame = 1; info->frame_size = unit_size; info->frame_samples = 1;
    } else {
        return NGS2_ERR_WAVEFORM;
    }
    info->unit_size = unit_size; info->unit_samples = unit_samples;
    info->samples = total; info->delay_samples = delay;
    if (have_loop && loop_end >= loop_start && loop_end < total) {
        info->loop_begin = loop_start; info->loop_end = loop_end;
        info->num_blocks = 2;
        WaveBlock *b0 = &info->block[0], *b1 = &info->block[1];
        b0->data_offset = data_off; b0->data_size = data_size; b0->skip = delay; b0->samples = loop_start;
        uint32_t pos = delay + loop_start, unit = pos / unit_samples;
        b1->data_offset = data_off + unit * unit_size;
        b1->data_size = data_size > unit * unit_size ? data_size - unit * unit_size : 0;
        b1->skip = pos % unit_samples; b1->samples = loop_end - loop_start + 1; b1->repeats = NGS2_INFINITE;
        if (!loop_start) { info->block[0] = *b1; info->num_blocks = 1; }
    } else {
        info->loop_begin = 0; info->loop_end = total ? total - 1 : 0;
        info->num_blocks = 1;
        info->block[0].data_offset = data_off; info->block[0].data_size = data_size;
        info->block[0].skip = delay; info->block[0].samples = total;
    }
    if (verbose())
        printf("Ngs2: waveform %s, %u ch, %u Hz, %u samples (delay %u), loop %u..%u%s, data %u bytes at %u\n",
               at9 ? "ATRAC9" : "PCM", channels, rate, total, delay, info->loop_begin, info->loop_end,
               have_loop ? "" : " (none)", data_size, data_off);
    return 0;
}
static ABI int32_t ngs2_parse_data(const void *data, uint64_t size, WaveInfo *info) {
    if (!info) return NGS2_ERR_WAVEFORM;
    enter(); int32_t r = parse_riff((const uint8_t *)data, size, info); leave();
    if (r && verbose()) printf("Ngs2: ParseWaveformData(%llu bytes) -> not a supported RIFF\n", (unsigned long long)size);
    return r;
}
static ABI int32_t ngs2_parse_file(const char *path, uint64_t offset, WaveInfo *info) {
    if (!path || !info) return NGS2_ERR_WAVEFORM;
    char host[1024];
    if (runtime_file_translate(path, host, sizeof(host))) return NGS2_ERR_WAVEFORM;
    FILE *f = fopen(host, "rb");
    if (!f) { if (verbose()) printf("Ngs2: ParseWaveformFile %s: cannot open\n", path); return NGS2_ERR_WAVEFORM; }
    uint8_t head[65536];
    size_t n = 0;
    if (fseek(f, (long)offset, SEEK_SET) == 0) n = fread(head, 1, sizeof(head), f);
    fclose(f);
    enter(); int32_t r = parse_riff(head, n, info); leave();
    if (verbose()) printf("Ngs2: ParseWaveformFile %s @%llu -> %s\n", path, (unsigned long long)offset, r ? "error" : "ok");
    return r;
}
static ABI int32_t ngs2_calc_block(const WaveFormat *format, uint32_t pos, uint32_t samples, WaveBlock *out) {
    if (!format || !out) return NGS2_ERR_WAVEFORM;
    memset(out, 0, sizeof(*out));
    uint32_t unit_samples = 1, unit_size;
    if (format->waveform_type == NGS2_WAVE_ATRAC9) {
        Atrac9CodecInfo ai;
        if (!at9_geometry(format->config, &ai)) return NGS2_ERR_WAVEFORM;
        unit_samples = (uint32_t)(ai.frameSamples * ai.framesInSuperframe); unit_size = (uint32_t)ai.superframeSize;
    } else {
        unit_size = (format->waveform_type == NGS2_WAVE_F32LE || format->waveform_type == NGS2_WAVE_F32BE ? 4u : 2u) * format->channels;
    }
    uint32_t first = pos / unit_samples, skip = pos % unit_samples;
    uint32_t units = (skip + samples + unit_samples - 1) / unit_samples;
    out->data_offset = first * unit_size; out->data_size = units * unit_size; out->skip = skip; out->samples = samples;
    if (verbose()) printf("Ngs2: CalcWaveformBlock(type %#x, pos %u, %u samples) -> offset %u, size %u, skip %u\n",
                          format->waveform_type, pos, samples, out->data_offset, out->data_size, skip);
    return 0;
}

/* ---- system and racks ---- */
static ABI int32_t ngs2_system_create(const uint8_t *option, const void *allocator, uint64_t *handle) {
    (void)allocator;
    if (!handle) return NGS2_ERR_HANDLE;
    System *s = calloc(1, sizeof(*s));
    if (!s) return NGS2_ERR_HANDLE;
    s->magic = NGS2_MAGIC_SYSTEM; s->sample_rate = 48000; s->grain = 256;
    if (option) {
        uint32_t grain, rate;
        memcpy(&grain, option + 32, 4); memcpy(&rate, option + 36, 4);
        if (grain && grain <= NGS2_MAX_GRAIN) s->grain = grain;
        if (rate) s->sample_rate = rate;
    }
    *handle = (uint64_t)(uintptr_t)s;
    printf("Runtime: Ngs2 system (host mixer, ATRAC9 + PCM), %u Hz, grain %u\n", s->sample_rate, s->grain);
    return 0;
}
static ABI int32_t ngs2_system_destroy(uint64_t handle, void *out) {
    (void)handle; (void)out;   /* kept: the guest may still hold voice handles */
    return 0;
}
static ABI int32_t ngs2_rack_create(uint64_t system, uint32_t rack_id, const uint8_t *option, const void *allocator, uint64_t *handle) {
    (void)allocator;
    System *s = (System *)(uintptr_t)system;
    if (!s || s->magic != NGS2_MAGIC_SYSTEM || !handle) return NGS2_ERR_HANDLE;
    uint32_t voices = 1;
    if (option) { memcpy(&voices, option + 32, 4); if (!voices) voices = 1; }
    if (voices > 4096) voices = 4096;
    Rack *r = calloc(1, sizeof(*r));
    Voice *v = r ? calloc(voices, sizeof(Voice)) : NULL;
    if (!v) { free(r); return NGS2_ERR_HANDLE; }
    if (rack_kind(rack_id) != 0)
        for (uint32_t i = 0; i < voices; ++i) {
            v[i].input = calloc(NGS2_MAX_GRAIN * NGS2_MAX_CH, sizeof(float));
            if (!v[i].input) return NGS2_ERR_HANDLE;
        }
    static uint32_t rack_seq;
    r->seq = rack_seq++;
    r->magic = NGS2_MAGIC_RACK; r->id = rack_id; r->num_voices = voices; r->system = s; r->voices = v;
    for (uint32_t i = 0; i < voices; ++i) {
        v[i].magic = NGS2_MAGIC_VOICE; v[i].index = i; v[i].rack = r; v[i].pitch = 1.0f;
        for (int p = 0; p < NGS2_MAX_PORTS; ++p) { v[i].ports[p].volume = 1.0f; v[i].ports[p].matrix = -1; }
    }
    enter();
    Rack **tail = &s->racks;
    while (*tail) tail = &(*tail)->next;
    *tail = r;
    leave();
    *handle = (uint64_t)(uintptr_t)r;
    if (verbose()) printf("Ngs2: rack %#x created, %u voices\n", rack_id, voices);
    return 0;
}
static ABI int32_t ngs2_rack_destroy(uint64_t rack, void *out) {
    (void)out;
    Rack *r = (Rack *)(uintptr_t)rack;
    if (!r || r->magic != NGS2_MAGIC_RACK) return NGS2_ERR_HANDLE;
    enter();
    for (uint32_t i = 0; i < r->num_voices; ++i) { r->voices[i].setup = 0; r->voices[i].flags = 0; r->voices[i].count = 0; }
    r->num_voices = 0;            /* the memory stays: handles may still be in flight */
    leave();
    return 0;
}
static ABI int32_t ngs2_rack_voice(uint64_t rack, uint32_t index, uint64_t *handle) {
    Rack *r = (Rack *)(uintptr_t)rack;
    if (!r || r->magic != NGS2_MAGIC_RACK || !handle || index >= r->num_voices) return NGS2_ERR_HANDLE;
    *handle = (uint64_t)(uintptr_t)&r->voices[index];
    return 0;
}

/* ---- sampler playback ---- */
static void sampler_reset(Voice *v) {
    if (v->at9) { Atrac9ReleaseHandle(v->at9); v->at9 = NULL; }
    v->head = v->count = 0; v->block_started = 0; v->pcm_count = v->pcm_pos = 0;
    v->primed = 0; v->ended = 0; v->frac = 0; v->decoded = 0; v->consumed = 0;
    v->carry_len = 0; v->sf_active = 0; v->data_ended = 0; v->stall = 0; v->samples_left = 0; v->skip_left = 0;
}
static int block_begin(Voice *v) {
    Block *b = &v->blocks[v->head];
    /* A stream: the previous block ran out of bytes before its sample count, so this block carries
     * on the same ATRAC9 stream (no new skip, same sample count, decoder state kept). */
    int cont = v->data_ended && v->samples_left && v->samples_left != NGS2_INFINITE;
    if (!cont) {
        /* LibAtrac9 counts the frames of a superframe itself: a new stream starts afresh */
        if (v->at9) { Atrac9ReleaseHandle(v->at9); v->at9 = NULL; }
        v->skip_left = b->skip; v->samples_left = b->samples ? b->samples : NGS2_INFINITE;
        v->carry_len = 0; v->sf_active = 0; v->frames_in_superframe = 0; v->pcm_count = v->pcm_pos = 0;
    }
    v->data_ended = 0;
    v->produced = 0;
    v->cursor = b->data;
    v->block_started = 1;
    return 1;
}
static void callback(Voice *v, const Block *b, uint32_t flag) {
    if (!v->callback_fn) return;
    CallbackInfo info;
    memset(&info, 0, sizeof(info));
    info.callback_data = v->callback_data; info.voice = (uint64_t)(uintptr_t)v; info.flag = flag;
    info.user_data = b->user_data; info.data = b->data; info.data_size = b->size; info.repeated = b->repeated;
    uint64_t arg = (uint64_t)(uintptr_t)&info;
    guest_cpu_call((uintptr_t)v->callback_fn, 1, &arg);
}
/* The current block ended: repeat it, or move to the next. Returns 0 when nothing is left. */
static int block_next(Voice *v) {
    Block *b = &v->blocks[v->head];
    if (!v->produced || v->data_ended) b->repeats = 0; /* empty, or a stream piece: no repeat */
    if (b->repeats == NGS2_INFINITE || b->repeats > 0) {
        if (b->repeats != NGS2_INFINITE) --b->repeats;
        ++b->repeated;
        return block_begin(v);
    }
    Block done = *b;
    TRACE(v, "block done (%llu samples so far, %u blocks left%s)", (unsigned long long)v->decoded, v->count - 1,
          v->callback_fn ? ", callback" : "");
    v->head = (v->head + 1) % NGS2_MAX_BLOCKS; --v->count;
    v->block_started = 0;
    callback(v, &done, 1);
    if (!v->count) return 0;
    return block_begin(v);
}
/* Fills v->pcm with the next decoded frame of the current block; 0 at the end of the block. */
static int decode_frame(Voice *v) {
    Block *b = &v->blocks[v->head];
    const uint8_t *end = b->data + b->size;
    uint32_t ch = v->format.channels;
    if (v->format.waveform_type == NGS2_WAVE_ATRAC9) {
        if (!v->at9) {
            unsigned char cfg[4];
            memcpy(cfg, &v->format.config, 4);
            v->at9 = Atrac9GetHandle();
            if (!v->at9 || Atrac9InitDecoder(v->at9, cfg) || Atrac9GetCodecInfo(v->at9, &v->at9_info)) return 0;
            if (v->at9_info.frameSamples * v->at9_info.channels > (int)(sizeof(v->pcm) / sizeof(*v->pcm))) return 0;
        }
        uint32_t sf_size = (uint32_t)v->at9_info.superframeSize;
        if (sf_size > sizeof(v->carry)) return 0;
        if (!v->sf_active) {
            uint32_t avail = (uint32_t)(end - v->cursor);
            if (v->carry_len) {                       /* finish the superframe begun in the last block */
                uint32_t need = sf_size - v->carry_len, n = avail < need ? avail : need;
                memcpy(v->carry + v->carry_len, v->cursor, n);
                v->carry_len += n; v->cursor += n;
                if (v->carry_len < sf_size) { v->data_ended = 1; return 0; }
                v->superframe = v->carry; v->sf_in_carry = 1;
            } else if (avail >= sf_size) {
                v->superframe = v->cursor; v->sf_in_carry = 0;
            } else {                                  /* the rest goes on in the next block */
                memcpy(v->carry, v->cursor, avail);
                v->carry_len = avail; v->cursor = end; v->data_ended = 1;
                return 0;
            }
            v->sf_active = 1; v->sf_off = 0; v->frames_in_superframe = 0;
        }
        int used = 0;
        if (Atrac9Decode(v->at9, v->superframe + v->sf_off, v->pcm, &used)) {
            /* Usually stream data the game is still reading: wait and decode this superframe again. */
            if (v->stall == 0)
                TRACE(v, "ATRAC9 decode error at byte %td of the block (%llu samples decoded): waiting",
                      (v->sf_in_carry ? v->cursor : v->superframe) - b->data, (unsigned long long)v->decoded);
            Atrac9ReleaseHandle(v->at9); v->at9 = NULL;
            v->sf_off = 0; v->frames_in_superframe = 0;
            if (++v->stall > 400) {                   /* ~2 s: really broken, skip the superframe */
                TRACE(v, "skipping an undecodable superframe");
                v->stall = 0; v->sf_active = 0; v->carry_len = 0;
                if (!v->sf_in_carry) v->cursor = v->superframe + sf_size;
                return 0;
            }
            return -1;
        }
        v->stall = 0;
        v->sf_off += (uint32_t)used;
        if (++v->frames_in_superframe == (uint32_t)v->at9_info.framesInSuperframe) {
            v->frames_in_superframe = 0; v->sf_active = 0;
            if (v->sf_in_carry) v->carry_len = 0;
            else v->cursor = v->superframe + sf_size;
            v->consumed += sf_size;
        }
        v->pcm_count = (uint32_t)v->at9_info.frameSamples;
    } else {
        int f32 = v->format.waveform_type == NGS2_WAVE_F32LE || v->format.waveform_type == NGS2_WAVE_F32BE;
        int be = v->format.waveform_type == NGS2_WAVE_I16BE || v->format.waveform_type == NGS2_WAVE_F32BE;
        uint32_t frame = (f32 ? 4u : 2u) * ch, n = 0;
        while (n < 256 && v->cursor + frame <= end) {
            for (uint32_t c = 0; c < ch; ++c) {
                const uint8_t *s = v->cursor + c * (f32 ? 4u : 2u);
                int16_t value;
                if (f32) {
                    uint32_t bits; memcpy(&bits, s, 4);
                    if (be) bits = __builtin_bswap32(bits);
                    float x; memcpy(&x, &bits, 4);
                    x = x > 1.f ? 1.f : x < -1.f ? -1.f : x;
                    value = (int16_t)lrintf(x * 32767.f);
                } else {
                    uint16_t bits; memcpy(&bits, s, 2);
                    if (be) bits = __builtin_bswap16(bits);
                    value = (int16_t)bits;
                }
                v->pcm[n * ch + c] = value;
            }
            v->cursor += frame; ++n;
        }
        v->consumed += (uint64_t)n * frame;
        if (!n) { v->data_ended = 1; return 0; }
        v->pcm_count = n;
    }
    v->pcm_pos = 0;
    return 1;
}
/* Next source sample frame into out[]: 1, 0 when the voice has nothing left, -1 while it waits for
 * stream data (the next block, or bytes the game is still reading). */
static int pull(Voice *v, float *out) {
    uint32_t ch = v->format.channels;
    for (;;) {
        if (!v->count) {
            /* A stream ran dry before its sample count: wait for the next block (up to ~2 s). */
            if (v->data_ended && v->samples_left && v->samples_left != NGS2_INFINITE && ++v->stall <= 400) return -1;
            /* Played before its first block arrived (streams do this): wait for it too. */
            if (!v->decoded && ++v->stall <= 400) return -1;
            return 0;
        }
        if (!v->block_started) block_begin(v);
        if (!v->samples_left) { v->data_ended = 0; if (!block_next(v)) return 0; continue; }
        if (v->pcm_pos >= v->pcm_count) {
            int r = decode_frame(v);
            if (r < 0) return -1;
            if (r == 0) {
                if (!v->data_ended) { v->samples_left = 0; continue; }   /* undecodable: end the block */
                block_next(v);
                continue;
            }
        }
        v->stall = 0;
        if (v->skip_left) {
            uint32_t n = v->pcm_count - v->pcm_pos;
            if (n > v->skip_left) n = v->skip_left;
            v->pcm_pos += n; v->skip_left -= n;
            continue;
        }
        const int16_t *s = &v->pcm[v->pcm_pos * ch];
        for (uint32_t c = 0; c < ch; ++c) out[c] = (float)s[c] * (1.0f / 32768.0f);
        ++v->pcm_pos; ++v->decoded; ++v->produced;
        if (v->samples_left != NGS2_INFINITE) --v->samples_left;
        return 1;
    }
}
static void sampler_render(Voice *v, float *out, uint32_t frames, uint32_t system_rate) {
    uint32_t ch = v->format.channels;
    memset(out, 0, sizeof(float) * frames * ch);
    if (!v->primed) {
        int r = pull(v, v->cur);
        if (r < 0) return;                       /* waiting for stream data */
        if (r == 0) { v->ended = 1; goto done; }
        memcpy(v->nxt, v->cur, sizeof(v->cur));
        v->primed = 1; v->frac = 1.0;            /* the next pull fills nxt */
    }
    double step = (double)v->format.sample_rate * (double)v->pitch / (double)(system_rate ? system_rate : 48000);
    if (!(step > 0.0) || step > 16.0) step = 1.0;
    for (uint32_t f = 0; f < frames && !v->ended; ++f) {
        float t = (float)v->frac;
        for (uint32_t c = 0; c < ch; ++c) out[f * ch + c] = v->cur[c] + (v->nxt[c] - v->cur[c]) * t;
        v->frac += step;
        while (v->frac >= 1.0) {
            float next[NGS2_MAX_CH];
            int r = pull(v, next);
            if (r < 0) { v->frac = 1.0; return; }  /* waiting: silence for the rest of this grain */
            if (r == 0) { v->ended = 1; break; }
            v->frac -= 1.0;
            memcpy(v->cur, v->nxt, sizeof(v->cur));
            memcpy(v->nxt, next, sizeof(v->nxt));
        }
    }
done:
    if (v->ended) { TRACE(v, "ended after %llu samples", (unsigned long long)v->decoded); v->flags = 0; v->count = 0; }   /* played out: free again, the setup stays */
}

/* ---- voice control ---- */
static void log_param(const Voice *v, const ParamHeader *h) {
    if (!verbose()) return;
    static uint32_t seen[128];
    static unsigned seen_count;
    uint32_t key = h->id ^ ((uint32_t)v->rack->id << 4);
    for (unsigned i = 0; i < seen_count; ++i) if (seen[i] == key) return;
    if (seen_count < 128) seen[seen_count++] = key;
    printf("Ngs2: rack %#x voice param id %#x size %u (first use)\n", v->rack->id, h->id, h->size);
}
static void apply_event(Voice *v, uint32_t event) {
    TRACE(v, "event %u%s", event, v->setup ? "" : " (not set up)");
    switch (event) {
    case 0: /* play */
        if (!v->setup) break;
        v->stopped = 0; v->paused = 0; v->ended = 0;
        if (rack_kind(v->rack->id) == 0) {
            v->primed = 0; v->frac = 0; v->block_started = 0; v->decoded = 0; v->stall = 0; v->consumed = 0;
            if (!v->count) { v->data_ended = 0; v->carry_len = 0; v->sf_active = 0; v->samples_left = 0; }
        }
        v->flags = NGS2_FLAG_INUSE | NGS2_FLAG_PLAYING;
        break;
    case 1: case 2: case 3: /* stop, stop immediately, kill */
        v->stopped = 1; v->flags = 0;
        /* the waveform blocks go; the setup (format) stays for the next play, except on kill */
        if (rack_kind(v->rack->id) == 0) { sampler_reset(v); if (event == 3) v->setup = 0; }
        if (event == 3) {
            for (int p = 0; p < NGS2_MAX_PORTS; ++p) { v->ports[p].dest = 0; v->ports[p].volume = 1.0f; v->ports[p].matrix = -1; }
        }
        break;
    case 4: v->paused = 1; v->flags |= NGS2_FLAG_PAUSED; break;
    case 5: v->paused = 0; v->flags &= ~NGS2_FLAG_PAUSED; break;
    default: break;
    }
}
static void add_blocks(Voice *v, const uint8_t *data, uint32_t count, const WaveBlock *blocks) {
    if (count)
        TRACE(v, "+%u blocks (queued %u), data %p [%02x %02x %02x %02x], first: offset %u size %u skip %u samples %u repeats %#x",
              count, v->count, (const void *)data, data[0], data[1], data[2], data[3], blocks[0].data_offset,
              blocks[0].data_size, blocks[0].skip, blocks[0].samples, blocks[0].repeats);    v->waveform = data;
    for (uint32_t i = 0; i < count && v->count < NGS2_MAX_BLOCKS; ++i) {
        Block *b = &v->blocks[(v->head + v->count) % NGS2_MAX_BLOCKS];
        b->data = data + blocks[i].data_offset; b->size = blocks[i].data_size;
        b->repeats = blocks[i].repeats; b->skip = blocks[i].skip; b->samples = blocks[i].samples;
        b->repeated = 0; b->user_data = blocks[i].user_data;
        ++v->count;
    }
}
static void apply_param(Voice *v, const ParamHeader *h) {
    const uint8_t *p = (const uint8_t *)h;
    int kind = rack_kind(v->rack->id);
    log_param(v, h);
    switch (h->id) {
    case 1: { /* matrix levels */
        uint32_t id, n; const float *levels;
        memcpy(&id, p + 8, 4); memcpy(&n, p + 12, 4); memcpy(&levels, p + 16, 8);
        if (id < NGS2_MAX_MATRICES && levels && n <= NGS2_MAX_CH * NGS2_MAX_CH) {
            memcpy(v->matrix[id], levels, n * sizeof(float)); v->matrix_levels[id] = n;
            TRACE(v, "matrix %u: %u levels %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.2f / %.2f %.2f %.2f %.2f", id, n,
                  (double)levels[0], (double)(n > 1 ? levels[1] : 0), (double)(n > 2 ? levels[2] : 0),
                  (double)(n > 3 ? levels[3] : 0), (double)(n > 4 ? levels[4] : 0), (double)(n > 5 ? levels[5] : 0),
                  (double)(n > 6 ? levels[6] : 0), (double)(n > 7 ? levels[7] : 0), (double)(n > 8 ? levels[8] : 0),
                  (double)(n > 9 ? levels[9] : 0), (double)(n > 10 ? levels[10] : 0), (double)(n > 11 ? levels[11] : 0));
        }
        break;
    }
    case 2: { /* port volume */
        uint32_t port; float level;
        memcpy(&port, p + 8, 4); memcpy(&level, p + 12, 4);
        if (port < NGS2_MAX_PORTS) v->ports[port].volume = level < 0.f ? 0.f : level > 4.f ? 4.f : level;
        TRACE(v, "port %u volume %.3f", port, (double)level);
        break;
    }
    case 3: { /* port matrix */
        uint32_t port; int32_t id;
        memcpy(&port, p + 8, 4); memcpy(&id, p + 12, 4);
        if (port < NGS2_MAX_PORTS) v->ports[port].matrix = id;
        break;
    }
    case 4: break; /* port delay */
    case 5: { /* patch */
        uint32_t port, input; uint64_t dest;
        memcpy(&port, p + 8, 4); memcpy(&input, p + 12, 4); memcpy(&dest, p + 16, 8);
        if (port < NGS2_MAX_PORTS) { v->ports[port].dest = voice_of(dest) ? dest : 0; v->ports[port].input = input; }
        if (voice_of(dest)) TRACE(v, "port %u -> voice %#x:%u", port, voice_of(dest)->rack->id, voice_of(dest)->index);
        break;
    }
    case 6: { uint32_t e; memcpy(&e, p + 8, 4); apply_event(v, e); break; }
    case 7: { /* callback */
        memcpy(&v->callback_fn, p + 8, 8); memcpy(&v->callback_data, p + 16, 8); memcpy(&v->callback_flags, p + 24, 4);
        TRACE(v, "callback %#llx flags %#x", (unsigned long long)v->callback_fn, v->callback_flags);
        break;
    }
    case 0x10000000: { /* sampler setup */
        if (kind != 0) break;
        sampler_reset(v);
        memcpy(&v->format, p + 8, sizeof(WaveFormat));
        if (!v->format.channels || v->format.channels > NGS2_MAX_CH) { v->setup = 0; break; }
        v->channels = v->format.channels; v->pitch = 1.0f;
        v->setup = 1; v->stopped = 0; v->flags = NGS2_FLAG_INUSE;
        TRACE(v, "setup type %#x, %u Hz, config %08x", v->format.waveform_type, v->format.sample_rate, v->format.config);
        for (int i = 0; i < NGS2_MAX_PORTS; ++i) { v->ports[i].dest = 0; v->ports[i].volume = 1.0f; v->ports[i].matrix = -1; }
        break;
    }
    case 0x10000001: { /* sampler waveform blocks */
        const uint8_t *data; uint32_t count; const WaveBlock *blocks;
        memcpy(&data, p + 8, 8); memcpy(&count, p + 20, 4); memcpy(&blocks, p + 24, 8);
        if (kind == 0 && data && blocks) add_blocks(v, data, count, blocks);
        break;
    }
    case 0x10000002: { /* sampler waveform address: the stream buffer moved */
        const uint8_t *from, *to;
        memcpy(&from, p + 8, 8); memcpy(&to, p + 16, 8);
        for (unsigned i = 0; i < v->count; ++i) {
            Block *b = &v->blocks[(v->head + i) % NGS2_MAX_BLOCKS];
            if (b->data >= from) b->data = to + (b->data - from);
        }
        break;
    }
    case 0x10000004: /* exit loop */
        if (v->count) v->blocks[v->head].repeats = 0;
        break;
    case 0x10000005: { /* pitch */
        float ratio; memcpy(&ratio, p + 8, 4);
        if (ratio > 0.f && ratio < 16.f) v->pitch = ratio;
        break;
    }
    case 0x20000004: { /* submixer user effect: handler + 3 user data words */
        memcpy(&v->fx_handler, p + 8, 8); memcpy(v->fx_data, p + 16, 24);
        break;
    }
    case 0x20000000: { /* submixer setup */
        uint32_t n; memcpy(&n, p + 8, 4);
        v->channels = n && n <= NGS2_MAX_CH ? n : 2; v->setup = 1; v->stopped = 0; v->flags = NGS2_FLAG_INUSE;
        break;
    }
    case 0x30000000: { /* mastering setup */
        uint32_t n; memcpy(&n, p + 8, 4);
        v->channels = n && n <= NGS2_MAX_CH ? n : 2; v->setup = 1; v->stopped = 0; v->flags = NGS2_FLAG_INUSE;
        break;
    }
    case 0x30000005: { uint32_t id; memcpy(&id, p + 8, 4); v->output_id = id; break; } /* mastering output */
    default:
        TRACE(v, "param %#x size %u not handled", h->id, h->size);
        if (kind == 3 && (h->id & 0xF0000000u) && (h->id & 0x0FFFFFFFu) == 0) { /* reverb setup */
            v->channels = 2; v->setup = 1; v->stopped = 0; v->flags = NGS2_FLAG_INUSE;
        }
        break;
    }
}
static ABI int32_t ngs2_voice_control(uint64_t voice, const ParamHeader *list) {
    Voice *v = voice_of(voice);
    if (!v) return NGS2_ERR_HANDLE;
    enter();
    for (const ParamHeader *h = list; h; h = h->next ? (const ParamHeader *)((const uint8_t *)h + h->next) : NULL)
        apply_param(v, h);
    leave();
    return 0;
}
static ABI int32_t ngs2_voice_flags(uint64_t voice, uint32_t *flags) {
    Voice *v = voice_of(voice);
    if (!flags) return NGS2_ERR_HANDLE;
    *flags = v ? v->flags : 0;
    return v ? 0 : NGS2_ERR_HANDLE;
}
static ABI int32_t ngs2_voice_state(uint64_t voice, uint8_t *state, uint64_t size) {
    Voice *v = voice_of(voice);
    if (!v || !state) return NGS2_ERR_HANDLE;
    enter();
    memset(state, 0, size > 64 ? 64 : (size_t)size);
    if (size >= 4) memcpy(state, &v->flags, 4);
    if (size >= 48 && rack_kind(v->rack->id) == 0) {
        float one = 1.0f;
        uint64_t bytes = v->consumed;             /* waveform bytes decoded so far */
        memcpy(state + 4, &one, 4);
        memcpy(state + 16, &v->decoded, 8); memcpy(state + 24, &bytes, 8);
        memcpy(state + 40, &v->waveform, 8);
    }
    leave();
    return 0;
}

/* ---- render ---- */
static void mix_into(Voice *dest, const float *src, uint32_t src_ch, uint32_t frames, float volume,
                     const float *matrix, uint32_t levels) {
    uint32_t dst_ch = dest->channels ? dest->channels : 2;
    if (matrix && levels == src_ch * dst_ch) {
        for (uint32_t f = 0; f < frames; ++f)
            for (uint32_t i = 0; i < src_ch; ++i) {
                float s = src[f * src_ch + i] * volume;
                /* levels are output-major: level[out * inputs + in] (a 2 -> 8 matrix: L R per output) */
                for (uint32_t o = 0; o < dst_ch; ++o) dest->input[f * dst_ch + o] += s * matrix[o * src_ch + i];
            }
        return;
    }
    for (uint32_t f = 0; f < frames; ++f) {
        const float *in = &src[f * src_ch];
        float *out = &dest->input[f * dst_ch];
        if (src_ch == dst_ch) for (uint32_t c = 0; c < dst_ch; ++c) out[c] += in[c] * volume;
        else if (src_ch == 1) { out[0] += in[0] * volume; if (dst_ch > 1) out[1] += in[0] * volume; }
        else if (dst_ch == 1) out[0] += (in[0] + in[1]) * 0.5f * volume;
        else for (uint32_t c = 0; c < src_ch && c < dst_ch; ++c) out[c] += in[c] * volume;
    }
}
static void route(Voice *v, const float *samples, uint32_t channels, uint32_t frames) {
    for (int p = 0; p < NGS2_MAX_PORTS; ++p) {
        Voice *d = voice_of(v->ports[p].dest);
        if (!d || !d->setup || d->stopped || !d->input) continue;
        int32_t m = v->ports[p].matrix;
        const float *matrix = m >= 0 && m < NGS2_MAX_MATRICES ? v->matrix[m] : NULL;
        mix_into(d, samples, channels, frames, v->ports[p].volume, matrix, matrix ? v->matrix_levels[m] : 0);
    }
}
static unsigned depth(const Voice *v) {   /* hops to a mastering voice, for the submixer order */
    unsigned best = 0;
    for (int hop = 0; hop < 16 && v && rack_kind(v->rack->id) == 1; ++hop) {
        const Voice *next = NULL;
        for (int p = 0; p < NGS2_MAX_PORTS && !next; ++p) next = voice_of(v->ports[p].dest);
        v = next; ++best;
    }
    return best;
}
static double rms(const float *x, uint32_t n) {
    double e = 0;
    for (uint32_t i = 0; i < n; ++i) e += (double)x[i] * x[i];
    return n ? sqrt(e / n) : 0;
}
static int meter_now;   /* DMC4_NGS2_LOG=1: one level report every ~4 s */
/* The game's submixer effect: planar channels in, processed in place (its own volumes, ducking). */
static void user_fx(Voice *v, uint32_t frames, uint32_t rate) {
    if (!v->fx_handler) return;
    double before = meter_now ? rms(v->input, frames * (v->channels ? v->channels : 2)) : 0;
    static float planar[NGS2_MAX_CH][NGS2_MAX_GRAIN];
    float *channels[NGS2_MAX_CH];
    uint32_t ch = v->channels ? v->channels : 2;
    for (uint32_t c = 0; c < ch; ++c) {
        channels[c] = planar[c];
        for (uint32_t f = 0; f < frames; ++f) planar[c][f] = v->input[f * ch + c];
    }
    struct { float **data; uint64_t user[3]; uint32_t flags, channels, grain, rate; } ctx = {
        channels, {v->fx_data[0], v->fx_data[1], v->fx_data[2]}, 0, ch, frames, rate};
    uint64_t arg = (uint64_t)(uintptr_t)&ctx;
    guest_cpu_call((uintptr_t)v->fx_handler, 1, &arg);
    for (uint32_t c = 0; c < ch; ++c)
        for (uint32_t f = 0; f < frames; ++f) v->input[f * ch + c] = planar[c][f];
    if (meter_now && before > 1e-5)
        printf("Ngs2 level: submixer r%u:v%u (%u ch) effect %.4f -> %.4f\n", v->rack->seq, v->index, ch, before,
               rms(v->input, frames * ch));
}
static void write_output(const float *src, uint32_t src_ch, uint32_t frames, RenderBuffer *b, float *acc) {
    uint32_t ch = b->channels;
    for (uint32_t f = 0; f < frames; ++f) {
        const float *in = &src[f * src_ch];
        float *out = &acc[f * ch];
        if (src_ch == ch) for (uint32_t c = 0; c < ch; ++c) out[c] += in[c];
        else if (src_ch == 1) { out[0] += in[0]; if (ch > 1) out[1] += in[0]; }
        else if (ch == 1) out[0] += (in[0] + in[1]) * 0.5f;
        else for (uint32_t c = 0; c < src_ch && c < ch; ++c) out[c] += in[c];
    }
}
static ABI int32_t ngs2_render(uint64_t system, RenderBuffer *buffers, uint32_t count) {
    System *s = (System *)(uintptr_t)system;
    if (!s || s->magic != NGS2_MAGIC_SYSTEM) return NGS2_ERR_HANDLE;
    if (!buffers || !count) return 0;
    static float acc[4][NGS2_MAX_GRAIN * NGS2_MAX_CH];
    static float tmp[NGS2_MAX_GRAIN * NGS2_MAX_CH];
    uint32_t frames = 0;
    for (uint32_t i = 0; i < count; ++i) {
        RenderBuffer *b = &buffers[i];
        if (!b->buffer || !b->channels || b->channels > NGS2_MAX_CH) continue;
        uint32_t bytes = b->waveform_type == NGS2_WAVE_F32LE || b->waveform_type == NGS2_WAVE_F32BE ? 4u : 2u;
        uint32_t n = (uint32_t)(b->size / (bytes * b->channels));
        if (n > frames) frames = n;
    }
    if (!frames) return 0;
    if (frames > NGS2_MAX_GRAIN) frames = NGS2_MAX_GRAIN;
    enter();
    ++s->renders;
    meter_now = verbose() && s->renders % 750 == 0;
    for (Rack *r = s->racks; r; r = r->next)
        if (rack_kind(r->id) != 0)
            for (uint32_t i = 0; i < r->num_voices; ++i)
                if (r->voices[i].setup && r->voices[i].input) memset(r->voices[i].input, 0, sizeof(float) * frames * (r->voices[i].channels ? r->voices[i].channels : 2));
    unsigned playing = 0;
    for (Rack *r = s->racks; r; r = r->next) {
        if (rack_kind(r->id) != 0) continue;
        for (uint32_t i = 0; i < r->num_voices; ++i) {
            Voice *v = &r->voices[i];
            if (!v->setup || !(v->flags & NGS2_FLAG_PLAYING) || v->paused) continue;
            ++playing;
            sampler_render(v, tmp, frames, s->sample_rate);
            if (meter_now && v->format.channels >= 2) {
                int dest = -1;
                for (int pp = 0; pp < NGS2_MAX_PORTS && dest < 0; ++pp)
                    if (voice_of(v->ports[pp].dest)) dest = pp;
                Voice *d = dest >= 0 ? voice_of(v->ports[dest].dest) : NULL;
                int32_t m = dest >= 0 ? v->ports[dest].matrix : -1;
                printf("Ngs2 level: stereo voice r%u:v%u rms %.4f, port %d vol %.2f matrix %d -> r%u:v%u (%u ch)\n",
                       r->seq, i, rms(tmp, frames * v->format.channels), dest, dest >= 0 ? (double)v->ports[dest].volume : 0.0,
                       m, d ? d->rack->seq : 0, d ? d->index : 0, d ? d->channels : 0);
            }
            route(v, tmp, v->format.channels, frames);
        }
    }
    for (unsigned d = 16; d >= 1; --d)
        for (Rack *r = s->racks; r; r = r->next) {
            if (rack_kind(r->id) != 1) continue;
            for (uint32_t i = 0; i < r->num_voices; ++i) {
                Voice *v = &r->voices[i];
                if (v->setup && !v->stopped && v->input && depth(v) == d) {
                    user_fx(v, frames, s->sample_rate);
                    route(v, v->input, v->channels, frames);
                }
            }
        }
    uint32_t used = count < 4 ? count : 4;
    for (uint32_t i = 0; i < used; ++i) memset(acc[i], 0, sizeof(float) * frames * NGS2_MAX_CH);
    for (Rack *r = s->racks; r; r = r->next) {
        if (rack_kind(r->id) != 2) continue;
        for (uint32_t i = 0; i < r->num_voices; ++i) {
            Voice *v = &r->voices[i];
            uint32_t out = v->output_id < used ? v->output_id : 0;
            if (v->setup && !v->stopped && v->input && buffers[out].buffer && buffers[out].channels && buffers[out].channels <= NGS2_MAX_CH) {
                write_output(v->input, v->channels, frames, &buffers[out], acc[out]);
                if (meter_now)
                    printf("Ngs2 level: mastering r%u:v%u (%u ch) -> buffer %u (%u ch, type %#x): rms %.4f\n", r->seq, i,
                           v->channels, out, buffers[out].channels, buffers[out].waveform_type, rms(v->input, frames * v->channels));
            }
        }
    }
    for (uint32_t i = 0; i < count; ++i) {
        RenderBuffer *b = &buffers[i];
        if (!b->buffer || !b->size) continue;
        if (i >= used || !b->channels || b->channels > NGS2_MAX_CH) { memset(b->buffer, 0, (size_t)b->size); continue; }
        uint32_t n = frames * b->channels;
        /* DMC4: render buffer 1 feeds the BGM audio port and comes out much quieter than the sound
         * effects of buffer 0; DMC4_BGM_GAIN / DMC4_SFX_GAIN set the balance (defaults 3.0 / 0.8). */
        static float gain[2] = {-1.f, -1.f};
        if (gain[0] < 0.f) {
            const char *e1 = getenv("DMC4_SFX_GAIN"), *e2 = getenv("DMC4_BGM_GAIN");
            gain[0] = e1 && *e1 ? (float)atof(e1) : 0.8f;
            gain[1] = e2 && *e2 ? (float)atof(e2) : 3.0f;
            printf("Runtime: Ngs2 balance: effects x%.2f, music x%.2f\n", (double)gain[0], (double)gain[1]);
        }
        /* A 1-channel buffer is the DualSense speaker port: the runtime plays it through the PC
         * speakers, doubling those sounds, so it stays silent unless DMC4_PAD_GAIN is set. */
        static float pad_gain = -1.f;
        if (pad_gain < 0.f) { const char *e = getenv("DMC4_PAD_GAIN"); pad_gain = e && *e ? (float)atof(e) : 0.f; }
        float g = b->channels == 1 ? pad_gain : i < 2 ? gain[i] : 1.f;
        if (g != 1.f) for (uint32_t k = 0; k < n; ++k) acc[i][k] *= g;
        int f32 = b->waveform_type == NGS2_WAVE_F32LE || b->waveform_type == NGS2_WAVE_F32BE;
        int be = b->waveform_type == NGS2_WAVE_I16BE || b->waveform_type == NGS2_WAVE_F32BE;
        size_t limit = (size_t)b->size / (f32 ? 4u : 2u);
        for (uint32_t k = 0; k < n && k < limit; ++k) {
            float x = acc[i][k];
            x = x > 1.f ? 1.f : x < -1.f ? -1.f : x;
            if (f32) {
                uint32_t bits; memcpy(&bits, &x, 4);
                if (be) bits = __builtin_bswap32(bits);
                memcpy((uint8_t *)b->buffer + 4u * k, &bits, 4);
            } else {
                uint16_t bits = (uint16_t)(int16_t)lrintf(x * 32767.f);
                if (be) bits = __builtin_bswap16(bits);
                memcpy((uint8_t *)b->buffer + 2u * k, &bits, 2);
            }
        }
    }
    leave();
    if (verbose() && s->renders % 2000 == 0) printf("Ngs2: render %llu, %u sampler voices playing\n", (unsigned long long)s->renders, playing);
    return 0;
}

static const RuntimeExport exports[] = {
    {"sceNgs2SystemCreateWithAllocator", ngs2_system_create}, {"sceNgs2SystemDestroy", ngs2_system_destroy},
    {"sceNgs2RackCreateWithAllocator", ngs2_rack_create}, {"sceNgs2RackDestroy", ngs2_rack_destroy},
    {"sceNgs2RackGetVoiceHandle", ngs2_rack_voice}, {"sceNgs2VoiceControl", ngs2_voice_control},
    {"sceNgs2VoiceGetStateFlags", ngs2_voice_flags}, {"sceNgs2VoiceGetState", ngs2_voice_state},
    {"sceNgs2SystemRender", ngs2_render}, {"sceNgs2ParseWaveformData", ngs2_parse_data},
    {"sceNgs2ParseWaveformFile", ngs2_parse_file}, {"sceNgs2CalcWaveformBlock", ngs2_calc_block},
};
uintptr_t runtime_ngs2_resolve(const char *name) {
    static int enabled = -1;
    if (enabled < 0) { const char *e = getenv("GOW3_NGS2"); enabled = e && *e == '1'; }
    return enabled ? RUNTIME_LOOKUP(exports, name) : 0;
}
'''
NGS2_DECL_OLD = 'uintptr_t runtime_resolve(const char *name, int is_data) {\n'
NGS2_DECL_NEW = ('/* dmc4-android-ngs2: libSceNgs2 host mixer (src/runtime_ngs2.c), with GOW3_NGS2=1. */\n'
                 'uintptr_t runtime_ngs2_resolve(const char *name);\n' + NGS2_DECL_OLD)
NGS2_CALL_OLD = '    uintptr_t dmc = runtime_dmc_resolve(name); /* dmc-android */\n'
NGS2_CALL_NEW = ('    uintptr_t ngs2 = runtime_ngs2_resolve(name); /* dmc4-android-ngs2 */\n'
                 '    if (ngs2) return ngs2;\n' + NGS2_CALL_OLD)
NGS2_INC_LINES = ['/* dmc4-android-ngs2: Ngs2 NIDs for src/runtime_ngs2.c */',
                  '{"iprCTXPVWMI#libSceNgs2","sceNgs2ParseWaveformFile"},',
                  '{"3pCNbVM11UA#libSceNgs2","sceNgs2CalcWaveformBlock"},',
                  '{"-TOuuAQ-buE#libSceNgs2","sceNgs2VoiceGetState"},']

BIONIC = 'tools/android/device/run-bionic.sh'
BIONIC_SETTING = 'setting() { sed -n "s/^$1=//p" "$GOW3_CONFIG" 2>/dev/null | tail -n 1; }\n'
BIONIC_BLOCK = r'''# ---- dmc4-android-bionic: Devil May Cry 4 Special Edition (CUSA01708) ----
# The desktop settings (dmc4_android_run.sh): Vulkan recording on the calling thread, no pipelined
# draw stage, no GoW3 object motion, the Ngs2 mixer (sound), DmC's bisected GPU mask at first start.
# gow3data/dmc4.env (KEY=value lines, e.g. DMC4_BGM_GAIN=4) overrides them without a new APK.
if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then
    if [ -f "$data_root/dmc4.env" ]; then
        set -a; . "$data_root/dmc4.env"; set +a
        echo "DMC4SE: dmc4.env: $(tr '\n' ' ' < "$data_root/dmc4.env")"
    fi
    export GOW3_VK_RECORD_THREAD=${GOW3_VK_RECORD_THREAD:-0} GOW3_DRAW_PIPE=${GOW3_DRAW_PIPE:-0}
    export GOW3_OBJECT_MOTION=${GOW3_OBJECT_MOTION:-0} GOW3_NGS2=${GOW3_NGS2:-1}
    case "$(cat "$data_root/gow3.toggles" 2>/dev/null)" in
        ''|576460749083246591) echo 576456354256920576 > "$data_root/gow3.toggles" ;;
    esac
    echo "DMC4SE: record thread $GOW3_VK_RECORD_THREAD, draw pipe $GOW3_DRAW_PIPE, Ngs2 $GOW3_NGS2, toggles $(cat "$data_root/gow3.toggles")"
fi
'''
BIONIC_RES_OLD = 'if [ "${GOW3_GAME_TITLE:-}" = CUSA01022 ]; then unset GOW3_RENDER_RES; fi\n'
BIONIC_RES_NEW = (BIONIC_RES_OLD +
                  '# dmc4-android-bionic: DMC4 presents its own buffer too (the desktop run has no UI layer).\n'
                  'if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then unset GOW3_RENDER_RES; fi\n')

BIONIC_RESO_OLD = 'if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then unset GOW3_RENDER_RES; fi\n'
BIONIC_RESO_NEW = (BIONIC_RESO_OLD +
    '# dmc4-android-reso: 720p/540p come from the launcher\'s "Resolution Patch" (the back-buffer size\n'
    '# in the eboot\'s device setup); the surface follows render_resolution. As in DmC, the screen\n'
    '# scissor follows viewport scissor 0 so passes that still draw 1920x1080 are not cut.\n'
    'if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then\n'
    '    export GOW3_DMC_SCREEN_SCISSOR=${GOW3_DMC_SCREEN_SCISSOR:-1}\n'
    '    echo "DMC4SE: render_resolution $(setting render_resolution), surface $GOW3_WINDOW_SIZE, screen scissor fix $GOW3_DMC_SCREEN_SCISSOR"\n'
    'fi\n')

BIONIC_MEM_NEW = (
    '# dmc4-android-mem: GPU memory is the phone\'s RAM; with the default 4096 MiB texture budget\n'
    '# Android\'s low-memory killer closed DMC4SE in mission 2. GOW3_GC_BUDGET_MB from dmc4.env wins.\n'
    'if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then\n'
    '    export GOW3_GC_BUDGET_MB=${GOW3_GC_BUDGET_MB:-2048}\n'
    '    echo "DMC4SE: texture budget ${GOW3_GC_BUDGET_MB} MiB"\n'
    'fi\n' + BIONIC_RESO_OLD)

BIONIC_FIT_NEW = (
    '# dmc4-android-fit: with the 720p/540p resolution patch, draws that still use a 1920x1080\n'
    '# viewport (pre-rendered cutscenes) are scaled into the back buffer; the movies\' 16-bit stereo\n'
    '# sound is raised to sit with the Ngs2 gains. Both can be overridden in dmc4.env.\n'
    'if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then\n'
    '    [ "$render_res" != 1920x1080 ] && export DMC4_FIT_SIZE=${DMC4_FIT_SIZE:-$render_res}\n'
    '    export GOW3_AUDIO_S16_GAIN=${GOW3_AUDIO_S16_GAIN:-2.0}\n'
    '    echo "DMC4SE: fit ${DMC4_FIT_SIZE:-off}, movie sound gain $GOW3_AUDIO_S16_GAIN"\n'
    'fi\n' + BIONIC_RESO_OLD)

BIONIC_MOVIE_NEW = (
    '# dmc4-android-movie: the cutscene movies\' sound comes out of audio port 1 (AvPlayer audio,\n'
    '# 8 ch float); it is raised to sit with the Ngs2 music gain. GOW3_AUDIO_PORT_GAIN in dmc4.env wins.\n'
    'if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then\n'
    '    export GOW3_AUDIO_PORT_GAIN=${GOW3_AUDIO_PORT_GAIN:-1=2.0}\n'
    '    echo "DMC4SE: audio port gains $GOW3_AUDIO_PORT_GAIN"\n'
    'fi\n' + BIONIC_RESO_OLD)

GUEST_CALL_H = 'gpu/shim/gow3_guest_call.h'
GUEST_CALL_SRC = r'''// SPDX-License-Identifier: GPL-2.0-or-later
// dmc4-android-guestcall: calls into the game's code from the GPU library. A guest function pointer
// is x86-64 code: on x86-64 hosts a plain call works, elsewhere (Android, FEX) it must go through
// guest_cpu_call. Generated by dmc4_android_patch.py.
#pragma once
#include <cstdint>
#include <type_traits>
#include "../../src/guest_cpu.h"

template <typename T>
inline uint64_t Gow3GuestArg(T value) {
    if constexpr (std::is_pointer_v<T>) return static_cast<uint64_t>(reinterpret_cast<uintptr_t>(value));
    else if constexpr (std::is_enum_v<T>) return static_cast<uint64_t>(static_cast<std::underlying_type_t<T>>(value));
    else if constexpr (std::is_signed_v<T>) return static_cast<uint64_t>(static_cast<int64_t>(value));
    else return static_cast<uint64_t>(value);
}

template <typename R = void, typename F, typename... A>
inline R Gow3GuestCall(F function, A... args) {
    const uint64_t values[sizeof...(A) ? sizeof...(A) : 1] = {Gow3GuestArg(args)...};
    const uint64_t result = guest_cpu_call(reinterpret_cast<uintptr_t>(function),
                                           static_cast<unsigned>(sizeof...(A)), values);
    if constexpr (std::is_void_v<R>) {
        (void)result;
    } else if constexpr (std::is_pointer_v<R>) {
        return reinterpret_cast<R>(static_cast<uintptr_t>(result));
    } else {
        return static_cast<R>(result);
    }
}
'''
AVP = 'gpu/shadps4/core/libraries/avplayer/'

SR = 'gpu/shadps4/shader_recompiler'
VALU = SR + '/frontend/translate/vector_alu.cpp'
TRANSLATE_H = SR + '/frontend/translate/translate.h'
GETSET = SR + '/backend/spirv/emit_spirv_context_get_set.cpp'
GPU_EDITS = [
    ('gpu/shadps4/core/libraries/avplayer/avplayer_source.cpp', 'dmc4-android-moviefit', [('namespace Libraries::AvPlayer {\n', '#include <cstdio>\n#include <cstdlib>\n\nnamespace Libraries::AvPlayer {\n\n// dmc4-android-moviefit: DMC4_FIT_SIZE=WxH (the 720p/540p back buffer): DMC4SE draws its\n// cutscene movies 1:1 in pixels, so a 1920x1080 movie showed only its top-left part. Frames\n// are scaled to the back-buffer size instead (DMC4_MOVIE_FIT=0 keeps the original size).\nstatic std::pair<u32, u32> Dmc4MovieSize(u32 width, u32 height) {\n    static const std::pair<u32, u32> fit = [] {\n        const char* env = std::getenv("DMC4_FIT_SIZE");\n        const char* off = std::getenv("DMC4_MOVIE_FIT");\n        unsigned w = 0, h = 0;\n        if (env && !(off && off[0] == \'0\') && std::sscanf(env, "%ux%u", &w, &h) == 2 && w && h) {\n            return std::pair<u32, u32>{w, h};\n        }\n        return std::pair<u32, u32>{0, 0};\n    }();\n    if (fit.first && width > fit.first && height > fit.second) {\n        static bool logged = false;\n        if (!logged) {\n            logged = true;\n            std::printf("DMC4SE: %ux%u movie frames scaled to %ux%u (DMC4_FIT_SIZE)\\n", width,\n                        height, fit.first, fit.second);\n        }\n        return fit;\n    }\n    return {width, height};\n}\n'), ('        const auto width = Common::AlignUp<u32>(p_stream->codecpar->width, 16);\n        const auto height = Common::AlignUp<u32>(p_stream->codecpar->height, 16);\n', '        const auto movie_size = Dmc4MovieSize(u32(p_stream->codecpar->width), // dmc4-android-moviefit\n                                              u32(p_stream->codecpar->height));\n        const auto width = Common::AlignUp<u32>(movie_size.first, 16);\n        const auto height = Common::AlignUp<u32>(movie_size.second, 16);\n'), ('    nv12_frame->width = frame.width;\n    nv12_frame->height = frame.height;\n', '    const auto movie_size = Dmc4MovieSize(u32(frame.width), u32(frame.height)); // dmc4-android-moviefit\n    const bool movie_scaled = movie_size.first != u32(frame.width);\n    nv12_frame->width = int(movie_size.first);\n    nv12_frame->height = int(movie_size.second);\n'), ('    nv12_frame->crop_top = frame.crop_top;\n    nv12_frame->crop_bottom = frame.crop_bottom;\n    nv12_frame->crop_left = frame.crop_left;\n    nv12_frame->crop_right = frame.crop_right;\n', '    nv12_frame->crop_top = movie_scaled ? 0 : frame.crop_top;\n    nv12_frame->crop_bottom = movie_scaled ? 0 : frame.crop_bottom;\n    nv12_frame->crop_left = movie_scaled ? 0 : frame.crop_left;\n    nv12_frame->crop_right = movie_scaled ? 0 : frame.crop_right;\n')]),
    ('gpu/shadps4/video_core/renderer_vulkan/vk_rasterizer.cpp', 'dmc4-android-fit', [
        ('struct WaRenderSize { u32 width = 0, height = 0; float scale = 1.0f; };\n',
         '// dmc4-android-fit: DMC4_FIT_SIZE=WxH (the back-buffer size of the 720p/540p resolution patch):\n// draws into a WxH target with a 1920x1080 viewport (pre-rendered cutscenes) are scaled to fit.\nstatic const std::pair<u32, u32>& Dmc4FitSize() {\n    static const std::pair<u32, u32> size = [] {\n        const char* env = std::getenv("DMC4_FIT_SIZE");\n        unsigned w = 0, h = 0;\n        if (env && std::sscanf(env, "%ux%u", &w, &h) == 2 && w && h && (w < 1920 || h < 1080)) {\n            std::printf("DMC4SE: 1920x1080 draws into %ux%u targets are scaled to fit (DMC4_FIT_SIZE)\\n", w, h);\n            return std::pair<u32, u32>{w, h};\n        }\n        return std::pair<u32, u32>{0, 0};\n    }();\n    return size;\n}\n\n' + 'struct WaRenderSize { u32 width = 0, height = 0; float scale = 1.0f; };\n'),
        ('ALL:' + '    if (const auto& wa_size = WaRender4k(); wa_size.height && state.width == wa_size.width && // wa-android-res\n', '    if (const auto& fit = Dmc4FitSize(); fit.first && state.width == fit.first && // dmc4-android-fit\n        state.height == fit.second && target_scale[0] == 1.0f && target_scale[1] == 1.0f) {\n        const auto& fit_regs = Regs();\n        const auto& fit_vp = fit_regs.viewports[0];\n        const float fit_w = 2.0f * (fit_vp.xscale < 0 ? -fit_vp.xscale : fit_vp.xscale);\n        const float fit_h = 2.0f * (fit_vp.yscale < 0 ? -fit_vp.yscale : fit_vp.yscale);\n        const auto& fit_vs = fit_regs.viewport_scissors[0];\n        const bool fit_big = fit_regs.IsClipDisabled()\n            ? (u32(fit_vs.bottom_right_x) > fit.first + 1 && u32(fit_vs.bottom_right_x) <= 1920 &&\n               u32(fit_vs.bottom_right_y) > fit.second + 1 && u32(fit_vs.bottom_right_y) <= 1080)\n            : (fit_w > float(fit.first) + 0.5f && fit_w <= 1920.5f && fit_h > float(fit.second) + 0.5f &&\n               fit_h <= 1080.5f);\n        if (fit_big) {\n            target_scale = {float(fit.first) / 1920.0f, float(fit.second) / 1080.0f};\n            static bool fit_logged = false;\n            if (!fit_logged) {\n                fit_logged = true;\n                std::printf("DMC4SE: a %gx%g draw into the %ux%u back buffer is scaled to fit\\n",\n                            double(fit_w), double(fit_h), fit.first, fit.second);\n            }\n        }\n    }\n' + '    if (const auto& wa_size = WaRender4k(); wa_size.height && state.width == wa_size.width && // wa-android-res\n'),
    ]),
    ('src/runtime_audio.c', 'dmc4-android-moviegain', [
        ('    int32_t volume[8];\n',
         '    int32_t volume[8];\n'
         '    float extra_gain; /* dmc4-android-moviegain: GOW3_AUDIO_S16_GAIN on 16-bit stereo ports */\n'),
        ('    for (int c=0;c<8;++c) p->volume[c]=VOLUME_0DB;\n',
         '    for (int c=0;c<8;++c) p->volume[c]=VOLUME_0DB;\n'
         '    p->extra_gain=1.0f; /* dmc4-android-moviegain */\n'
         '    if (!p->is_float && p->channels==2) {\n'
         '        const char *g=getenv("GOW3_AUDIO_S16_GAIN");\n'
         '        if (g && *g && atof(g)>0) p->extra_gain=(float)atof(g);\n'
         '    }\n'
         '    fprintf(stderr,"Audio: port %d type %d, %d ch %s, gain %.2f\\n",id,type,p->channels,\n'
         '            p->is_float ? "float" : "s16",(double)p->extra_gain);\n'),
        ('                    v*=(float)p->volume[c]/VOLUME_0DB;\n',
         '                    v*=(float)p->volume[c]/VOLUME_0DB*p->extra_gain;\n'),
        ('                float gain=(float)p->volume[c]/VOLUME_0DB;\n',
         '                float gain=(float)p->volume[c]/VOLUME_0DB*p->extra_gain;\n'),
    ]),
    ('src/runtime_audio.c', 'dmc4-android-portgain', [('    fprintf(stderr,"Audio: port %d type %d, %d ch %s, gain %.2f\\n",id,type,p->channels,\n', '    { /* dmc4-android-portgain: GOW3_AUDIO_PORT_GAIN="id=gain,..." (DMC4SE movies: port 1) */\n        const char *list=getenv("GOW3_AUDIO_PORT_GAIN");\n        while (list && *list) {\n            char *end=NULL; long pid=strtol(list,&end,10);\n            if (!end || *end!=\'=\') break;\n            double g=strtod(end+1,&end);\n            if (pid==id && g>0) p->extra_gain*=(float)g;\n            if (!end || *end!=\',\') break;\n            list=end+1;\n        }\n    }\n    fprintf(stderr,"Audio: port %d type %d, %d ch %s, gain %.2f\\n",id,type,p->channels,\n')]),
    ('gpu/shadps4/video_core/texture_cache/aliasing.cpp', 'dmc4-android-onedim-alias', [
        ('namespace VideoCore {\n',
         '#include "video_core/amdgpu/resource.h" // dmc4-android-onedim-alias\n'
         'namespace VideoCore {\n\n'
         '// dmc4-android-onedim-alias: a 1D image and a 2D image at the same address are the same\n'
         '// memory on the PS4; their first row can be copied either way (height 1).\n'
         'static bool Dmc4OneDimPair(const ImageInfo& a, const ImageInfo& b) {\n'
         '    const auto one = [](const ImageInfo& i) {\n'
         '        return i.type == AmdGpu::ImageType::Color1D && i.size.height == 1 && i.size.depth == 1;\n'
         '    };\n'
         '    const auto two = [](const ImageInfo& i) { return i.type == AmdGpu::ImageType::Color2D; };\n'
         '    return (one(a) && two(b)) || (two(a) && one(b));\n'
         '}\n'),
        ('        src.type == dst.type && src.pitch == dst.pitch && src.tile_mode == dst.tile_mode &&\n',
         '        (src.type == dst.type || Dmc4OneDimPair(src, dst)) && src.pitch == dst.pitch &&\n'
         '        src.tile_mode == dst.tile_mode &&\n'),
    ]),
    ('gpu/shadps4/video_core/texture_cache/texture_cache.cpp', 'dmc4-android-onedim', [
        ('        if (!IsVulkanFormatCompatible(cache_image.info.pixel_format, info.pixel_format) ||\n'
         '            (cache_image.info.type != info.type && info.size != Extent3D{1, 1, 1})) {\n',
         '        // dmc4-android-onedim: a 1D view of a 2D image (or the reverse) is invalid Vulkan.\n'
         '        if (Dmc4OneDim(cache_image.info.type) != Dmc4OneDim(info.type)) {\n'
         '            continue;\n'
         '        }\n'
         '        if (!IsVulkanFormatCompatible(cache_image.info.pixel_format, info.pixel_format) ||\n'
         '            (cache_image.info.type != info.type && info.size != Extent3D{1, 1, 1})) {\n'),
        ('            // Cannot reuse this image as we need the exact requested format.\n'
         '            image_id = {};\n'
         '        }',
         '            // Cannot reuse this image as we need the exact requested format.\n'
         '            image_id = {};\n'
         '        } else if (Dmc4OneDim(image_resolved.info.type) != Dmc4OneDim(info.type)) {\n'
         '            // dmc4-android-onedim: 1D and 2D images cannot view each other: an own image.\n'
         '            static bool logged = false;\n'
         '            if (!logged) {\n'
         '                logged = true;\n'
         '                std::printf("Texture cache: a %s texture at %#llx overlaps a %s image; it gets its own image\\n",\n'
         '                            Dmc4OneDim(info.type) ? "1D" : "2D", (unsigned long long)info.guest_address,\n'
         '                            Dmc4OneDim(image_resolved.info.type) ? "1D" : "2D");\n'
         '            }\n'
         '            image_id = {};\n'
         '        }'),
        ('ImageId TextureCache::FindImage(',
         '// dmc4-android-onedim: 1D image types (1D views need 1D images).\n'
         'static bool Dmc4OneDim(AmdGpu::ImageType type) {\n'
         '    return type == AmdGpu::ImageType::Color1D || type == AmdGpu::ImageType::Color1DArray;\n'
         '}\n\n'
         'ImageId TextureCache::FindImage('),
    ]),
    ('gpu/shadps4/video_core/renderer_vulkan/vk_presenter.cpp', 'dmc4-android-swizzle', [
        ('#include "common/debug.h"\n', '#include "common/debug.h"\n#include <cstdlib> // dmc4-android-swizzle\n'),
        ('        image_view = *image.FindView(view_info).image_view;\n',
         '        // dmc4-android-swizzle: a B8G8R8A8 view of an R8G8B8A8 image (or the reverse) is read in\n'
         '        // the image\'s own order with red and blue swapped in the mapping: the same picture,\n'
         '        // without a channel-order reinterpretation (Turnip v27 swaps red and blue on it).\n'
         '        auto present_view = view_info;\n'
         '        {\n'
         '            static const bool swizzle = [] {\n'
         '                const char* v = std::getenv("GOW3_PRESENT_SWIZZLE");\n'
         '                return !(v && v[0] == \'0\');\n'
         '            }();\n'
         '            using F = vk::Format;\n'
         '            const F native = image.info.pixel_format, wanted = present_view.format;\n'
         '            const bool img_rgba = native == F::eR8G8B8A8Unorm || native == F::eR8G8B8A8Srgb;\n'
         '            const bool img_bgra = native == F::eB8G8R8A8Unorm || native == F::eB8G8R8A8Srgb;\n'
         '            const bool view_rgba = wanted == F::eR8G8B8A8Unorm || wanted == F::eR8G8B8A8Srgb;\n'
         '            const bool view_bgra = wanted == F::eB8G8R8A8Unorm || wanted == F::eB8G8R8A8Srgb;\n'
         '            const bool srgb = wanted == F::eR8G8B8A8Srgb || wanted == F::eB8G8R8A8Srgb;\n'
         '            if (swizzle && ((view_bgra && img_rgba) || (view_rgba && img_bgra))) {\n'
         '                present_view.format = img_rgba ? (srgb ? F::eR8G8B8A8Srgb : F::eR8G8B8A8Unorm)\n'
         '                                               : (srgb ? F::eB8G8R8A8Srgb : F::eB8G8R8A8Unorm);\n'
         '                present_view.mapping.r = vk::ComponentSwizzle::eB;\n'
         '                present_view.mapping.b = vk::ComponentSwizzle::eR;\n'
         '                static bool logged = false;\n'
         '                if (!logged) {\n'
         '                    logged = true;\n'
         '                    std::printf("Present: display %s read as %s with red/blue swapped (was a %s view)\\n",\n'
         '                                vk::to_string(native).c_str(), vk::to_string(present_view.format).c_str(),\n'
         '                                vk::to_string(wanted).c_str());\n'
         '                }\n'
         '            }\n'
         '        }\n'
         '        image_view = *image.FindView(present_view).image_view;\n'),
    ]),
    ('gpu/shadps4/video_core/renderer_vulkan/vk_swapchain_ahb.cpp', 'dmc4-android-ahbswap', [
        ('    surface_format.format = format_props.format;\n',
         '    // dmc4-android-ahbswap: the buffers are R8G8B8A8 in memory (AHARDWAREBUFFER_FORMAT_R8G8B8A8_UNORM).\n'
         '    // Some Turnip builds map them to B8G8R8A8, and the picture came out with red and blue\n'
         '    // swapped. GOW3_AHB_FORMAT=auto (default: B8G8R8A8 -> R8G8B8A8), rgba, bgra or driver.\n'
         '    vk::Format image_format = format_props.format;\n'
         '    {\n'
         '        static const char* mode = std::getenv("GOW3_AHB_FORMAT");\n'
         '        const bool bgra = image_format == vk::Format::eB8G8R8A8Unorm ||\n'
         '                          image_format == vk::Format::eB8G8R8A8Srgb;\n'
         '        if (mode && std::strcmp(mode, "rgba") == 0) {\n'
         '            image_format = vk::Format::eR8G8B8A8Unorm;\n'
         '        } else if (mode && std::strcmp(mode, "bgra") == 0) {\n'
         '            image_format = vk::Format::eB8G8R8A8Unorm;\n'
         '        } else if ((!mode || std::strcmp(mode, "driver") != 0) && bgra) {\n'
         '            image_format = vk::Format::eR8G8B8A8Unorm;\n'
         '        }\n'
         '        static bool logged = false;\n'
         '        if (!logged) {\n'
         '            logged = true;\n'
         '            std::printf("Present: the driver maps the R8G8B8A8 buffers to %s; images use %s "\n'
         '                        "(GOW3_AHB_FORMAT=%s)\\n", vk::to_string(format_props.format).c_str(),\n'
         '                        vk::to_string(image_format).c_str(), mode ? mode : "auto");\n'
         '        }\n'
         '    }\n'
         '    surface_format.format = image_format;\n'),
        ('        .imageType = vk::ImageType::e2D,\n        .format = format_props.format,\n',
         '        .imageType = vk::ImageType::e2D,\n        .format = image_format, // dmc4-android-ahbswap\n'),
        ('        .viewType = vk::ImageViewType::e2D,\n        .format = format_props.format,\n',
         '        .viewType = vk::ImageViewType::e2D,\n        .format = image_format, // dmc4-android-ahbswap\n'),
    ]),
    ('gpu/shim/core/libraries/kernel/threads.h', 'dmc4-android-detach', [
        ('            if (thread.joinable()) thread.detach();\n'
         '        }\n',
         '            // dmc4-android-detach: the detach can fail too (Bionic: EINVAL when another thread\n'
         '            // is joining it at the same time). Then the handle is let go of, never destroyed:\n'
         '            // a joinable std::jthread destroyed here would std::terminate.\n'
         '            if (thread.joinable()) {\n'
         '                try {\n'
         '                    thread.detach();\n'
         '                } catch (const std::system_error&) {\n'
         '                    new std::jthread(std::move(thread));\n'
         '                }\n'
         '            }\n'
         '        }\n'),
    ]),
    (AVP + 'avplayer_impl.cpp', 'dmc4-android-guestcall', [
        ('#include "core/libraries/avplayer/avplayer_impl.h"\n',
         '#include "core/libraries/avplayer/avplayer_impl.h"\n#include "gow3_guest_call.h" // dmc4-android-guestcall\n'),
        ('    const auto allocate = self->m_init_data_original.memory_replacement.allocate;\n'
         '    const auto ptr = self->m_init_data_original.memory_replacement.object_ptr;\n'
         '    return allocate(ptr, alignment, size);\n',
         '    const auto allocate = self->m_init_data_original.memory_replacement.allocate;\n'
         '    const auto ptr = self->m_init_data_original.memory_replacement.object_ptr;\n'
         '    return Gow3GuestCall<void*>(allocate, ptr, alignment, size);\n'),
        ('    const auto deallocate = self->m_init_data_original.memory_replacement.deallocate;\n'
         '    const auto ptr = self->m_init_data_original.memory_replacement.object_ptr;\n'
         '    return deallocate(ptr, memory);\n',
         '    const auto deallocate = self->m_init_data_original.memory_replacement.deallocate;\n'
         '    const auto ptr = self->m_init_data_original.memory_replacement.object_ptr;\n'
         '    return Gow3GuestCall(deallocate, ptr, memory);\n'),
        ('    const auto allocate = self->m_init_data_original.memory_replacement.allocate_texture;\n'
         '    const auto ptr = self->m_init_data_original.memory_replacement.object_ptr;\n'
         '    return allocate(ptr, alignment, size);\n',
         '    const auto allocate = self->m_init_data_original.memory_replacement.allocate_texture;\n'
         '    const auto ptr = self->m_init_data_original.memory_replacement.object_ptr;\n'
         '    return Gow3GuestCall<void*>(allocate, ptr, alignment, size);\n'),
        ('    const auto deallocate = self->m_init_data_original.memory_replacement.deallocate_texture;\n'
         '    const auto ptr = self->m_init_data_original.memory_replacement.object_ptr;\n'
         '    return deallocate(ptr, memory);\n',
         '    const auto deallocate = self->m_init_data_original.memory_replacement.deallocate_texture;\n'
         '    const auto ptr = self->m_init_data_original.memory_replacement.object_ptr;\n'
         '    return Gow3GuestCall(deallocate, ptr, memory);\n'),
        ('    return open(ptr, filename);\n', '    return Gow3GuestCall<int>(open, ptr, filename);\n'),
        ('    return close(ptr);\n', '    return Gow3GuestCall<int>(close, ptr);\n'),
        ('    return read_offset(ptr, buffer, position, length);\n',
         '    return Gow3GuestCall<int>(read_offset, ptr, buffer, position, length);\n'),
        ('    return size(ptr);\n', '    return Gow3GuestCall<u64>(size, ptr);\n'),
    ]),
    (AVP + 'avplayer_state.cpp', 'dmc4-android-guestcall', [
        ('#include "core/libraries/avplayer/avplayer_state.h"\n',
         '#include "core/libraries/avplayer/avplayer_state.h"\n#include "gow3_guest_call.h" // dmc4-android-guestcall\n'),
        ('    const auto callback = self->m_event_replacement.event_callback;\n'
         '    const auto ptr = self->m_event_replacement.object_ptr;\n'
         '    if (callback != nullptr) {\n'
         '        callback(ptr, event_id, 0, event_data);\n',
         '    const auto callback = self->m_event_replacement.event_callback;\n'
         '    const auto ptr = self->m_event_replacement.object_ptr;\n'
         '    if (callback != nullptr) {\n'
         '        Gow3GuestCall(callback, ptr, event_id, 0, event_data); // the game\'s callback\n'),
    ]),
    (VALU, 'dmc4-android-legacy', [
        ('    case Opcode::V_MAC_LEGACY_F32:\n        return V_MAC_F32(inst);\n',
         '    case Opcode::V_MAC_LEGACY_F32: // dmc4-android-legacy\n        return V_MAC_LEGACY_F32(inst);\n'),
        ('    case Opcode::V_MAD_LEGACY_F32:\n        return V_MAD_F32(inst);\n',
         '    case Opcode::V_MAD_LEGACY_F32: // dmc4-android-legacy\n        return V_MAD_LEGACY_F32(inst);\n'),
        ('void Translator::V_MUL_I32_I24(const GcnInst& inst, bool is_signed) {\n',
         '// dmc4-android-legacy: the multiply of V_MAC_LEGACY_F32 / V_MAD_LEGACY_F32 follows the same\n'
         '// rule as V_MUL_LEGACY_F32 (a zero source gives +0.0 even against Inf or NaN).\n'
         'static IR::F32 LegacyMul(IR::IREmitter& ir, const IR::F32& src0, const IR::F32& src1) {\n'
         '    const IR::F32 zero{ir.Imm32(0.0f)};\n'
         '    const IR::U1 either_zero{ir.LogicalOr(ir.FPEqual(src0, zero), ir.FPEqual(src1, zero))};\n'
         '    return IR::F32{ir.Select(either_zero, zero, ir.FPMul(src0, src1))};\n'
         '}\n\n'
         'void Translator::V_MAC_LEGACY_F32(const GcnInst& inst) {\n'
         '    const IR::F32 src0{GetSrc<IR::F32>(inst.src[0])};\n'
         '    const IR::F32 src1{GetSrc<IR::F32>(inst.src[1])};\n'
         '    const IR::F32 dst0{GetSrc<IR::F32>(inst.dst[0])};\n'
         '    SetDst(inst.dst[0], ir.FPAdd(LegacyMul(ir, src0, src1), dst0));\n'
         '}\n\n'
         'void Translator::V_MAD_LEGACY_F32(const GcnInst& inst) {\n'
         '    const IR::F32 src0{GetSrc<IR::F32>(inst.src[0])};\n'
         '    const IR::F32 src1{GetSrc<IR::F32>(inst.src[1])};\n'
         '    const IR::F32 src2{GetSrc<IR::F32>(inst.src[2])};\n'
         '    SetDst(inst.dst[0], ir.FPAdd(LegacyMul(ir, src0, src1), src2));\n'
         '}\n\n'
         'void Translator::V_MUL_I32_I24(const GcnInst& inst, bool is_signed) {\n'),
    ]),
    (TRANSLATE_H, 'dmc4-android-legacy', [
        ('    void V_MUL_LEGACY_F32(const GcnInst& inst);\n',
         '    void V_MUL_LEGACY_F32(const GcnInst& inst);\n'
         '    void V_MAC_LEGACY_F32(const GcnInst& inst); // dmc4-android-legacy\n'
         '    void V_MAD_LEGACY_F32(const GcnInst& inst);\n'),
    ]),
    (GETSET, 'dmc4-android-nanguard', [
        ('#include <magic_enum/magic_enum.hpp>\n',
         '#include <magic_enum/magic_enum.hpp>\n#include <cstdlib> // dmc4-android-nanguard\n'),
        ('    if (IR::IsMrt(attr)) {\n'
         '        const u32 index{u32(attr) - u32(IR::Attribute::RenderTarget0)};\n'
         '        const auto& info{ctx.frag_outputs.at(index)};\n'
         '        if (info.num_components == 1) {\n'
         '            return op_store(info.id);\n',
         '    if (IR::IsMrt(attr)) {\n'
         '        const u32 index{u32(attr) - u32(IR::Attribute::RenderTarget0)};\n'
         '        const auto& info{ctx.frag_outputs.at(index)};\n'
         '        // dmc4-android-nanguard: GOW3_NAN_GUARD=1 writes 0 for a NaN float colour component, so\n'
         '        // one bad pixel cannot spread over the screen through bloom; 2 also clamps to +-65504.\n'
         '        static const int nan_guard = [] {\n'
         '            const char* v = std::getenv("GOW3_NAN_GUARD");\n'
         '            return v ? std::atoi(v) : 0;\n'
         '        }();\n'
         '        if (nan_guard > 0 && !info.is_integer) {\n'
         '            value = ctx.OpSelect(ctx.F32[1], ctx.OpIsNan(ctx.U1[1], value), ctx.ConstF32(0.0f),\n'
         '                                 value);\n'
         '            if (nan_guard > 1) {\n'
         '                value = ctx.OpFClamp(ctx.F32[1], value, ctx.ConstF32(-65504.0f),\n'
         '                                     ctx.ConstF32(65504.0f));\n'
         '            }\n'
         '        }\n'
         '        if (info.num_components == 1) {\n'
         '            return op_store(info.id);\n'),
    ]),
]


# dmc4-android-recomp: a personal APK (dmc4_android_apk.sh without DMC4_VERSION) carries the recomp module made from
# your own eboot (dmc4_make_recomp.sh, B4S-Android's lifter); QuinaRecomp installs it at files/quina_b4s/bsr_recomp.so
# and the game's code runs from it (B4S-Android's bridge, bsr_recomp_patch.py). DMC4_RECOMP=0 in dmc4.env: FEX only.
DMC4_RECOMP_OLD = r'''        echo "DMC4SE: dmc4.env: $(tr '\n' ' ' < "$data_root/dmc4.env")"
    fi
'''
DMC4_RECOMP_NEW = DMC4_RECOMP_OLD + r'''    dmc4_mod=${DMC4_RECOMP:-$files/quina_b4s/bsr_recomp.so} # dmc4-android-recomp
    if [ "$dmc4_mod" != 0 ] && [ -f "$dmc4_mod" ]; then
        export B4S_RECOMP=$dmc4_mod B4S_PRIVATE_DIR=$files B4S_RECOMP_BOOT=$base/data/boot-linked.bin
        echo "DMC4SE: recompiled code from $dmc4_mod"
    fi
'''

# dmc4-android-mem2: the texture budget by RAM, as Sengoku Basara (bsr-android-mem2): 4096 MiB above 10 GB of RAM,
# 2048 MiB above 7 GB, 1024 MiB below. At a fixed 2048 MiB the 12 GB Pad ran at the limit in gameplay: images used a
# frame or two before were evicted and uploaded again (stutter), GPU-made ones came back black (the black flashes).
DMC4_MEM2_OLD = r'''if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then
    export GOW3_GC_BUDGET_MB=${GOW3_GC_BUDGET_MB:-2048}
    echo "DMC4SE: texture budget ${GOW3_GC_BUDGET_MB} MiB"
fi
'''
DMC4_MEM2_NEW = r'''if [ "${GOW3_GAME_TITLE:-}" = CUSA01708 ]; then # dmc4-android-mem2: by RAM, as Basara
    dmc4_ram_kb=0
    while read -r dmc4_key dmc4_value dmc4_unit; do
        [ "$dmc4_key" = "MemTotal:" ] && dmc4_ram_kb=$dmc4_value && break
    done < /proc/meminfo
    if [ -z "${GOW3_GC_BUDGET_MB:-}" ]; then
        if [ "${dmc4_ram_kb:-0}" -gt 10485760 ]; then GOW3_GC_BUDGET_MB=4096
        elif [ "${dmc4_ram_kb:-0}" -gt 7340032 ]; then GOW3_GC_BUDGET_MB=2048
        else GOW3_GC_BUDGET_MB=1024; fi
    fi
    export GOW3_GC_BUDGET_MB
    echo "DMC4SE: $((dmc4_ram_kb / 1024)) MiB RAM, texture budget ${GOW3_GC_BUDGET_MB} MiB"
fi
'''

# dmc4-android-gckeep: under memory pressure the texture collector also evicted images the GPU had drawn into but
# could not write back (GPU-modified and dirty): the next use rebuilt them from guest memory, so the scene, or the
# copy an effect reads, came out black for a frame or more, and some came back as garbage blocks (DMC4SE on an
# 8 GB phone, 2048 MiB budget). With GOW3_GC_KEEP_GPU=1 (DMC4's run-bionic block) such images stay.
GCKEEP_FILE = 'gpu/shadps4/video_core/texture_cache/texture_cache.cpp'
GCKEEP_OLD = '''        const bool download = image.SafeToDownload();
        const bool tiled = image.info.IsTiled();
'''
GCKEEP_NEW = '''        const bool download = image.SafeToDownload();
        const bool tiled = image.info.IsTiled();
        // dmc4-android-gckeep: an image the GPU drew into that cannot be written back is not evicted
        // (rebuilt from guest memory it came back black). GOW3_GC_KEEP_GPU=1 turns this on.
        static const bool keep_gpu = [] {
            const char* env = std::getenv("GOW3_GC_KEEP_GPU");
            return env && env[0] == '1';
        }();
        if (keep_gpu && True(image.flags & ImageFlagBits::GpuModified) && !download) {
            ++num_deletions;
            return false;
        }
'''
GCKEEP_RB_OLD = r'''    echo "DMC4SE: $((dmc4_ram_kb / 1024)) MiB RAM, texture budget ${GOW3_GC_BUDGET_MB} MiB"
'''
GCKEEP_RB_NEW = r'''    export GOW3_GC_KEEP_GPU=${GOW3_GC_KEEP_GPU:-0} # dmc4-android-gckeep: GPU-drawn images stay (1; off: worse)
    echo "DMC4SE: $((dmc4_ram_kb / 1024)) MiB RAM, texture budget ${GOW3_GC_BUDGET_MB} MiB, keep GPU images $GOW3_GC_KEEP_GPU"
'''

# dmc4-android-blitoff: Basara's full-screen copy fix (BsrBlitFix, BSR_BLIT_VS) turns on for any game below 1280
# wide (DMC4_FIT_SIZE), DMC4 at 540p included ("Basara: 4 full-screen copy shaders ..." in its log): off for DMC4.
# And GOW3_GC_KEEP_GPU=1 made DMC4 worse (most frames garbage on the 8 GB Pad): off by default.
BLITOFF_RE = re.compile(r'    export GOW3_GC_KEEP_GPU=\$\{GOW3_GC_KEEP_GPU:-[01]\} # dmc4-android-gckeep[^\n]*\n')
BLITOFF_NEW = ('    export GOW3_GC_KEEP_GPU=${GOW3_GC_KEEP_GPU:-0} # dmc4-android-gckeep: GPU-drawn images stay (1; off: worse)\n'
               '    [ -n "${BSR_BLIT_VS+x}" ] || export BSR_BLIT_VS= # dmc4-android-blitoff: Basara\'s copy fix off\n')

# dmc4-android-shadows: launcher patch page > Shadows OFF (dmc.ini dmc_shadows=0, as Basara). DMC4SE's cascaded shadow map
# is one 2048x6144 colour target (R32Sfloat, three 2048x2048 cascades) with a depth buffer; its caster draws use the
# pixel shaders 3e8e75d8 and 7b7e165a (GPU profile on the Pad, 2026-12-11), which nothing else uses. They are left
# out (GOW3_SKIP_SHADERS): the map keeps its clear value and nothing is shadowed.
SHADOWS_OLD = '''    [ -n "${BSR_BLIT_VS+x}" ] || export BSR_BLIT_VS= # dmc4-android-blitoff: Basara's copy fix off
'''
SHADOWS_NEW = SHADOWS_OLD + r'''    dmc4_shadows=$(sed -n 's/^dmc_shadows=//p' "${GOW3_CONFIG:-/nonexistent}" 2>/dev/null | tail -n 1) # dmc4-android-shadows
    if [ "$dmc4_shadows" = 0 ]; then
        export GOW3_SKIP_SHADERS=${GOW3_SKIP_SHADERS:+$GOW3_SKIP_SHADERS,}3e8e75d8,7b7e165a,68562cc4,5764a1e2 # dmc4-android-shadows2
    fi
    echo "DMC4SE: shadows ${dmc4_shadows:-1} (0 = off), GOW3_SKIP_SHADERS=${GOW3_SKIP_SHADERS:-none}"
'''

# dmc4-android-shadows2: the scenery's shadows are drawn into the same maps once, while an area loads (pixel shaders
# 68562cc4 and 5764a1e2; profile from the start, 2026-12-11): with only the per-frame casters left out the buildings
# kept their shadows over a half-empty map (white patches).
SHADOWS2_OLD = '}3e8e75d8,7b7e165a\n'
SHADOWS2_NEW = '}3e8e75d8,7b7e165a,68562cc4,5764a1e2 # dmc4-android-shadows2\n'

# dmc4-android-shadows3: leaving out the scenery casters (68562cc4, 5764a1e2: drawn once at load into the shadow cache)
# and 7b7e165a (vs 181b9f2e as the scenery: the cache copied into the map each frame) left a never-written cache, read
# as "all in shadow": the whole picture darker (and the half-filled map earlier: white patches). OFF now leaves out
# only the characters' casters (3e8e75d8, vs 15bcc5c9: most of the shadow work); the scenery keeps its shadows.
SHADOWS3_RE = re.compile(r'\}3e8e75d8,7b7e165a(,68562cc4,5764a1e2 # dmc4-android-shadows2)?\n')
SHADOWS3_NEW = '}3e8e75d8 # dmc4-android-shadows3: characters only\n'

# dmc4-android-shadowfill: Shadows OFF without artifacts. DMC4SE keeps characters and scenery in one shadow map (2048x6144
# R32Sfloat, three cascades; the scenery drawn once into a cache at load and copied into the map every frame). Leaving
# out only some casters left old shadows in the map (white and dark patches); leaving out all of them left the map at
# zero, read as "all in shadow" (the whole picture darker). Now every caster and the cache copy is left out and the
# first left-out draw of a frame fills the map's colour target with GOW3_SKIP_FILL_VALUE (default 1e30: farther than
# anything, so nothing is in shadow). GOW3_SKIP_FILL_SHADERS lists the shaders whose skipped draws fill their target.
FILL_FILE = 'gpu/shadps4/video_core/renderer_vulkan/vk_rasterizer.cpp'
FILL_OLD = '''            scheduler.BeginRenderingForDraw(state);
            DebugState.IncDrawCall();
            ResetBindings(false);
            scheduler.KickRecording();
            return;
        }
    }

    if (!inputs_resolved) {
'''
FILL_NEW = '''            scheduler.BeginRenderingForDraw(state);
            {   // dmc4-android-shadowfill: GOW3_SKIP_FILL_SHADERS: the target of such a skipped draw is filled
                // with GOW3_SKIP_FILL_VALUE once a frame (Shadows OFF: an empty shadow map, nothing shadowed).
                static const std::vector<u64> fill_list = [] {
                    std::vector<u64> list;
                    const char* v = std::getenv("GOW3_SKIP_FILL_SHADERS");
                    for (std::string rest = v ? v : ""; !rest.empty();) {
                        const size_t comma = rest.find(',');
                        const std::string item = rest.substr(0, comma);
                        rest = comma == std::string::npos ? std::string{} : rest.substr(comma + 1);
                        if (!item.empty()) list.push_back(std::strtoull(item.c_str(), nullptr, 16));
                    }
                    return list;
                }();
                static const float fill_value = [] {
                    const char* v = std::getenv("GOW3_SKIP_FILL_VALUE");
                    return v ? std::strtof(v, nullptr) : 1.0e30f;
                }();
                bool fill = false;
                for (const u64 h : fill_list) {
                    fill |= h == vs_hash || (ps_hash && h == ps_hash);
                }
                if (fill && state.num_color_attachments > 0 && state.color_attachments[0].image_view) {
                    static std::mutex fill_mutex;
                    static std::vector<std::pair<VkImageView, u64>> filled;
                    static bool fill_logged = false;
                    const u64 frame = Gow3Stats::gpu_frames.load(std::memory_order_relaxed);
                    const VkImageView key = static_cast<VkImageView>(state.color_attachments[0].image_view);
                    bool clear = true;
                    {
                        std::scoped_lock lock{fill_mutex};
                        auto it = std::find_if(filled.begin(), filled.end(),
                                               [&](const auto& e) { return e.first == key; });
                        if (it == filled.end()) {
                            if (filled.size() >= 64) filled.erase(filled.begin());
                            filled.emplace_back(key, frame);
                        } else if (it->second == frame) {
                            clear = false;
                        } else {
                            it->second = frame;
                        }
                        if (clear && !fill_logged) {
                            fill_logged = true;
                            std::printf("Skip shaders: %ux%u target filled with %g once a frame (GOW3_SKIP_FILL_SHADERS)\\n",
                                        unsigned(state.width), unsigned(state.height), double(fill_value));
                        }
                    }
                    if (clear) {
                        const vk::ClearAttachment attachment{
                            vk::ImageAspectFlagBits::eColor, 0,
                            vk::ClearValue{vk::ClearColorValue{std::array<float, 4>{fill_value, fill_value, fill_value, fill_value}}}};
                        const vk::ClearRect rect{vk::Rect2D{{0, 0}, {u32(state.width), u32(state.height)}}, 0, 1};
                        scheduler.CommandBuffer().clearAttachments(attachment, rect);
                    }
                }
            }
            DebugState.IncDrawCall();
            ResetBindings(false);
            scheduler.KickRecording();
            return;
        }
    }

    if (!inputs_resolved) {
'''
# run-bionic: OFF leaves out every caster and the cache copy again, and fills the map (shadows3 had characters only).
FILLRB_RE = re.compile(r'\}3e8e75d8 # dmc4-android-shadows3: characters only\n')
FILLRB_NEW = ('}3e8e75d8,7b7e165a,68562cc4,5764a1e2 # dmc4-android-shadowfill: all casters, the map filled\n'
              '        export GOW3_SKIP_FILL_SHADERS=${GOW3_SKIP_FILL_SHADERS:-3e8e75d8,7b7e165a,68562cc4,5764a1e2}\n')

# dmc4-android-easy: the two fixes for the black flashes as defaults, from the phone tests of 2026-12-11 (8 GB Pad):
#   - shaders compiled before their draws (GOW3_ASYNC_SHADERS=0): with async compiles a new effect or a cutscene
#     object drew its depth but not yet its colour (black silhouettes for a few frames, Devil Trigger);
#     DMC4_ASYNC=1 in dmc4.env goes back to async (launch_env's value is not used for DMC4);
#   - 2560 MiB of textures on 7-10 GB phones (was 2048): at 2048 the lighting textures were evicted in
#     cutscenes (one frame with the scene black but the unlit objects drawn).
EASY_OLD = r'''        elif [ "${dmc4_ram_kb:-0}" -gt 7340032 ]; then GOW3_GC_BUDGET_MB=2048
'''
EASY_NEW = r'''        elif [ "${dmc4_ram_kb:-0}" -gt 7340032 ]; then GOW3_GC_BUDGET_MB=2560 # dmc4-android-easy (was 2048)
'''
EASY2_OLD = r'''    [ -n "${BSR_BLIT_VS+x}" ] || export BSR_BLIT_VS= # dmc4-android-blitoff: Basara's copy fix off
'''
EASY2_NEW = r'''    export GOW3_ASYNC_SHADERS=${DMC4_ASYNC:-0} # dmc4-android-easy: shaders before their draws (async: black flashes)
''' + EASY2_OLD

# dmc4-android-barrier: the black flashes (a frame with the scene black but the unlit objects drawn, in
# gameplay and cutscenes) went away with GOW3_PASS_BARRIER=1 on the Pad (Adreno, Turnip v27, 2026-12-11):
# a pass read the previous pass's targets before they were written. Before only on Mali.
BARRIER_OLD = ('    echo "DMC4SE: record thread $GOW3_VK_RECORD_THREAD, draw pipe $GOW3_DRAW_PIPE, Ngs2 $GOW3_NGS2, '
               'toggles $(cat "$data_root/gow3.toggles")"\n')
BARRIER_NEW = ('    export GOW3_PASS_BARRIER=${GOW3_PASS_BARRIER:-1} # dmc4-android-barrier: every GPU (the black flashes)\n'
               + BARRIER_OLD)

# dmc4-android-movieuv: the movie quad samples its frame with coordinates up to W/1920 (H/1080): the game maps
# a 1920x1080 movie 1:1 onto the back buffer. The frames are scaled to WxH (dmc4-android-moviefit), so
# only the top-left W/1920 of the picture showed, enlarged. While movie frames are being scaled
# (g_dmc4_movie_ms, set by AvPlayer), coordinates of about W/1920 in the movie draws become 1.
MOVIEUV_AV_OLD = 'namespace Libraries::AvPlayer {\n\n// dmc4-android-moviefit'
MOVIEUV_AV_NEW = ('#include <atomic>\n#include <chrono>\n'
                  '// dmc4-android-movieuv: when a movie frame was last scaled (steady clock, ms), read by the rasterizer.\n'
                  'std::atomic<long long> g_dmc4_movie_ms{0};\n\n' + MOVIEUV_AV_OLD)
MOVIEUV_AV2_OLD = '    const bool movie_scaled = movie_size.first != u32(frame.width);\n'
MOVIEUV_AV2_NEW = (MOVIEUV_AV2_OLD +
                   '    if (movie_scaled) { // dmc4-android-movieuv\n'
                   '        g_dmc4_movie_ms.store(std::chrono::duration_cast<std::chrono::milliseconds>(\n'
                   '                                  std::chrono::steady_clock::now().time_since_epoch()).count(),\n'
                   '                              std::memory_order_relaxed);\n'
                   '    }\n')
MOVIEUV_RAST_OLD = '// bsr-android-skipdraw: BSR_SKIP_DRAW_PS=hash[,hash] leaves out the draws with those pixel\n'
MOVIEUV_RAST_NEW = r"""} // namespace Vulkan (dmc4-android-movieuv)
#include <atomic>
#include <chrono>
extern std::atomic<long long> g_dmc4_movie_ms __attribute__((weak));
namespace Vulkan {
// dmc4-android-movieuv: DMC4SE's movie quad (DMC4_MOVIE_PS, default c53a4610; * = every pixel shader)
// samples coordinates up to W/1920 of its frame; the frames are scaled to the back buffer, so those
// coordinates become 1 while movie frames are scaled (the last one under 1 s ago). DMC4_MOVIE_UV=0: off.
static void Dmc4MovieUvFix(const GraphicsPipeline* pipeline, const AmdGpu::Regs& regs) {
    struct List { std::array<u64, 8> ps{}; u32 count = 0; bool any = false; };
    static const List list = [] {
        List l{};
        const auto& fit = Dmc4FitSize();
        const char* off = std::getenv("DMC4_MOVIE_UV");
        if (!fit.first || fit.first >= 1920 || (off && off[0] == '0')) return l;
        if (&g_dmc4_movie_ms == nullptr) {
            std::printf("DMC4SE: movie coordinates fix unavailable (no AvPlayer link)\n");
            return l;
        }
        const char* env = std::getenv("DMC4_MOVIE_PS");
        if (!env) env = "c53a4610";
        if (env[0] == '*') l.any = true;
        for (const char* p = env; !l.any && *p && l.count < l.ps.size();) {
            char* end = nullptr;
            const unsigned long long v = std::strtoull(p, &end, 16);
            if (end == p) break;
            l.ps[l.count++] = v;
            p = *end == ',' ? end + 1 : end;
        }
        std::printf("DMC4SE: movie draws (ps %s) sample their whole frame at %ux%u (DMC4_MOVIE_PS, DMC4_MOVIE_UV)\n",
                    env, fit.first, fit.second);
        return l;
    }();
    if (!list.count && !list.any) return;
    const long long now = std::chrono::duration_cast<std::chrono::milliseconds>(
                              std::chrono::steady_clock::now().time_since_epoch()).count();
    if (now - g_dmc4_movie_ms.load(std::memory_order_relaxed) > 1000) return;
    const u64 ps_hash = pipeline->GetStage(Shader::SwStage::Fragment).pgm_hash;
    bool listed = list.any;
    for (u32 k = 0; k < list.count && !listed; ++k) listed = list.ps[k] == ps_hash;
    if (!listed) return;
    const auto& vs_info = pipeline->GetStage(Shader::SwStage::Vertex);
    const auto& fetch = pipeline->GetFetchShader();
    static u32 seen = 0, fixed = 0;
    if (!fetch) {
        if (seen++ < 4)
            std::printf("DMC4SE: movie draw (ps %08llx) without a fetch shader\n", (unsigned long long)ps_hash);
        return;
    }
    const float rx = float(Dmc4FitSize().first) / 1920.0f, ry = float(Dmc4FitSize().second) / 1080.0f;
    const auto& ud = regs.vs_program.user_data;
    bool changed = false;
    for (const auto& attrib : fetch->attributes) {
        const auto buffer = attrib.GetSharp(vs_info);
        const u32 stride = buffer.GetStride();
        if (stride < 8 || stride > 64) continue;
        u32 first = regs.index_offset;
        if (first == 0 && fetch->vertex_offset_sgpr != -1) first = ud[fetch->vertex_offset_sgpr];
        for (u32 k = 0; k < 6; ++k) {
            const u64 at = u64(buffer.base_address) + u64(first + k) * stride + attrib.inst_offset;
            float v[16];
            if (!BsrRead(at, v, stride)) break;
            if (seen < 3 && k < 4) {
                std::printf("DMC4SE: movie draw ps %08llx vs %08llx stride %u vertex %u:",
                            (unsigned long long)ps_hash, (unsigned long long)vs_info.pgm_hash, stride, k);
                for (u32 c = 0; c < stride / 4; ++c) std::printf(" %g", double(v[c]));
                std::printf("\n");
            }
            // Components 0, 1 are the position; coordinates of about W/1920 (H/1080) become 1.
            for (u32 c = 2; c < stride / 4; ++c) {
                const float r = (c % 2 == 0) ? rx : ry;
                if (v[c] > r - 0.02f && v[c] < r + 0.02f) {
                    reinterpret_cast<float*>(at)[c] = v[c] / r;
                    changed = true;
                }
            }
        }
    }
    ++seen;
    if (changed && (fixed < 4 || (fixed & (fixed - 1)) == 0)) {
        std::printf("DMC4SE: movie draw %u (ps %08llx): coordinates up to %g/%g now reach 1\n", fixed + 1,
                    (unsigned long long)ps_hash, double(rx), double(ry));
    }
    if (changed) ++fixed;
}
""" + MOVIEUV_RAST_OLD
MOVIEUV_CALL_OLD = '    BsrBlitFix(pipeline, Regs()); // bsr-android-blitfix\n'
MOVIEUV_CALL_NEW = MOVIEUV_CALL_OLD + '    Dmc4MovieUvFix(pipeline, Regs()); // dmc4-android-movieuv\n'
AVPLAYER_FILE = 'gpu/shadps4/core/libraries/avplayer/avplayer_source.cpp'


# dmc4-android-movieuv2: the movie quad (ps c53a4610, vs 15bcc5c9) has no texture coordinates in its
# vertices (position + zeros, log of 2026-12-11), so the shader works them out from constants. The
# movie draws' user data (inline words and the first floats of the buffers they point to) are
# logged, and constants that map the frame 1:1 to a 1920x1080 screen are set for the WxH frame:
# (1/1920, 1/1080) -> (1/W, 1/H), (W/1920, H/1080) -> (1, 1), (1920, 1080) -> (W, H).
MOVIEUV2_RE = re.compile(r"// dmc4-android-movieuv: DMC4SE's movie quad.*?\n}\n(?=// bsr-android-skipdraw)", re.S)
MOVIEUV2_NEW = r"""// dmc4-android-movieuv2: DMC4SE's movie quad (DMC4_MOVIE_PS, default c53a4610; * = every pixel shader)
// works its frame coordinates out from constants made for a 1920x1080 screen; the frames are scaled
// to the back buffer (WxH), so while movie frames are scaled (the last one under 1 s ago) those
// constants are set for WxH. The user data of the first movie draws is logged. DMC4_MOVIE_UV=0: off.
static bool Dmc4MovieFixPair(float* f, float rx, float ry, float w, float h) {
    auto near = [](float a, float b, float rel) { return a > b - b * rel && a < b + b * rel; };
    if (near(f[0], 1.0f / 1920.0f, 1e-3f) && near(f[1], 1.0f / 1080.0f, 1e-3f)) {
        f[0] = 1.0f / w; f[1] = 1.0f / h; return true;
    }
    if (rx < 1.0f && near(f[0], rx, 2e-4f) && near(f[1], ry, 2e-4f)) { f[0] = 1.0f; f[1] = 1.0f; return true; }
    if (f[0] == 1920.0f && f[1] == 1080.0f) { f[0] = w; f[1] = h; return true; }
    return false;
}
static void Dmc4MovieUvFix(const GraphicsPipeline* pipeline, const AmdGpu::Regs& regs) {
    struct List { std::array<u64, 8> ps{}; u32 count = 0; bool any = false; };
    static const List list = [] {
        List l{};
        const auto& fit = Dmc4FitSize();
        const char* off = std::getenv("DMC4_MOVIE_UV");
        if (!fit.first || fit.first >= 1920 || (off && off[0] == '0')) return l;
        if (&g_dmc4_movie_ms == nullptr) {
            std::printf("DMC4SE: movie coordinates fix unavailable (no AvPlayer link)\n");
            return l;
        }
        const char* env = std::getenv("DMC4_MOVIE_PS");
        if (!env) env = "c53a4610";
        if (env[0] == '*') l.any = true;
        for (const char* p = env; !l.any && *p && l.count < l.ps.size();) {
            char* end = nullptr;
            const unsigned long long v = std::strtoull(p, &end, 16);
            if (end == p) break;
            l.ps[l.count++] = v;
            p = *end == ',' ? end + 1 : end;
        }
        std::printf("DMC4SE: movie draws (ps %s) sample their whole frame at %ux%u (DMC4_MOVIE_PS, DMC4_MOVIE_UV)\n",
                    env, fit.first, fit.second);
        return l;
    }();
    if (!list.count && !list.any) return;
    const long long now = std::chrono::duration_cast<std::chrono::milliseconds>(
                              std::chrono::steady_clock::now().time_since_epoch()).count();
    if (now - g_dmc4_movie_ms.load(std::memory_order_relaxed) > 1000) return;
    const u64 ps_hash = pipeline->GetStage(Shader::SwStage::Fragment).pgm_hash;
    bool listed = list.any;
    for (u32 k = 0; k < list.count && !listed; ++k) listed = list.ps[k] == ps_hash;
    if (!listed) return;
    const float w = float(Dmc4FitSize().first), h = float(Dmc4FitSize().second);
    const float rx = w / 1920.0f, ry = h / 1080.0f;
    static u32 seen = 0, fixed = 0;
    const bool log = seen < 3;
    u32 changes = 0;
    auto& rw = const_cast<AmdGpu::Regs&>(regs);
    struct Stage { const char* name; u32* ud; };
    const Stage stages[2] = {{"vs", rw.vs_program.user_data.data()}, {"ps", rw.ps_program.user_data.data()}};
    for (const auto& st : stages) {
        if (log) {
            std::printf("DMC4SE: movie draw %u ps %08llx %s user data:", seen, (unsigned long long)ps_hash, st.name);
            for (u32 i = 0; i < 16; ++i) {
                float f; std::memcpy(&f, &st.ud[i], 4);
                std::printf(" %08x(%g)", st.ud[i], double(f));
            }
            std::printf("\n");
        }
        // Inline constants in the user data.
        for (u32 i = 0; i + 1 < 16; ++i) {
            float f[2]; std::memcpy(f, &st.ud[i], 8);
            if (Dmc4MovieFixPair(f, rx, ry, w, h)) { std::memcpy(&st.ud[i], f, 8); ++changes; ++i; }
        }
        // Buffers the user data points to (two words: 48-bit address).
        for (u32 i = 0; i + 1 < 16; ++i) {
            const u64 base = u64(st.ud[i]) | (u64(st.ud[i + 1] & 0xffffu) << 32);
            float v[16];
            if (!BsrRead(base, v, sizeof(v))) continue;
            if (log) {
                std::printf("DMC4SE:   %s ud[%u] -> %#llx:", st.name, i, (unsigned long long)base);
                for (u32 c = 0; c < 16; ++c) std::printf(" %g", double(v[c]));
                std::printf("\n");
            }
            for (u32 c = 0; c + 1 < 16; ++c) {
                if (Dmc4MovieFixPair(&v[c], rx, ry, w, h)) {
                    std::memcpy(reinterpret_cast<float*>(base) + c, &v[c], 8);
                    ++changes;
                    ++c;
                }
            }
        }
    }
    ++seen;
    if (changes && (fixed < 4 || (fixed & (fixed - 1)) == 0)) {
        std::printf("DMC4SE: movie draw %u (ps %08llx): %u constants set for %gx%g\n", fixed + 1,
                    (unsigned long long)ps_hash, changes, double(w), double(h));
    }
    if (changes) ++fixed;
}
"""

# dmc4-android-moviegain2: the cutscene movies were very quiet at port gain 2 (user, 2026-12-11): 4.
MOVIEGAIN2_OLD = '    export GOW3_AUDIO_PORT_GAIN=${GOW3_AUDIO_PORT_GAIN:-1=2.0}\n'
MOVIEGAIN2_NEW = '    export GOW3_AUDIO_PORT_GAIN=${GOW3_AUDIO_PORT_GAIN:-1=4.0} # dmc4-android-moviegain2 (was 2)\n'

# dmc4-android-movielit: the movie draws have no coordinates in their vertices and no constants (log of
# 2026-12-11: vs user data = fetch shader + vertex table, ps user data = the frame's T#/S# only), so
# the pixel shader maps the screen to the frame with literals for 1920x1080 (1/1920, 1/1080, ...).
# In the shaders listed in DMC4_MOVIE_PS (default c53a4610) those literals are set for DMC4_FIT_SIZE
# when the shader is translated; every float literal of those shaders is logged once.
LIT_HELPER_OLD = 'namespace Shader::Gcn {\n'
LIT_HELPER_NEW = r'''#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
namespace Shader::Gcn {

// dmc4-android-movielit: literals for a 1920x1080 screen in the DMC4_MOVIE_PS pixel shaders are set
// for the DMC4_FIT_SIZE back buffer (DMC4_MOVIE_UV=0: off). Each such shader's literals are logged.
static u32 Dmc4MovieLiteral(u64 pgm_hash, u32 code) {
    struct Cfg { std::array<u64, 8> ps{}; u32 count = 0; float w = 0, h = 0; };
    static const Cfg cfg = [] {
        Cfg c{};
        const char* fit = std::getenv("DMC4_FIT_SIZE");
        const char* off = std::getenv("DMC4_MOVIE_UV");
        unsigned w = 0, h = 0;
        if (!fit || (off && off[0] == '0') || std::sscanf(fit, "%ux%u", &w, &h) != 2 || !w || !h ||
            (w >= 1920 && h >= 1080))
            return c;
        c.w = float(w);
        c.h = float(h);
        const char* env = std::getenv("DMC4_MOVIE_PS");
        if (!env) env = "c53a4610";
        for (const char* p = env; *p && c.count < c.ps.size();) {
            char* end = nullptr;
            const unsigned long long v = std::strtoull(p, &end, 16);
            if (end == p) break;
            c.ps[c.count++] = v;
            p = *end == ',' ? end + 1 : end;
        }
        return c;
    }();
    if (!cfg.count) return code;
    bool listed = false;
    for (u32 k = 0; k < cfg.count && !listed; ++k) listed = cfg.ps[k] == (pgm_hash & 0xffffffffull) || cfg.ps[k] == pgm_hash;
    if (!listed) return code;
    float f;
    std::memcpy(&f, &code, 4);
    struct Map { float from, to; };
    const Map maps[] = {
        {1.0f / 1920.0f, 1.0f / cfg.w}, {0.5f / 1920.0f, 0.5f / cfg.w}, {1.0f / 1080.0f, 1.0f / cfg.h},
        {0.5f / 1080.0f, 0.5f / cfg.h}, {1920.0f, cfg.w}, {1080.0f, cfg.h}, {960.0f, cfg.w * 0.5f},
        {540.0f, cfg.h * 0.5f}, {-1.0f / 1080.0f, -1.0f / cfg.h}, {-2.0f / 1080.0f, -2.0f / cfg.h},
        {2.0f / 1920.0f, 2.0f / cfg.w}, {2.0f / 1080.0f, 2.0f / cfg.h},
    };
    u32 out = code;
    for (const auto& m : maps) {
        const float d = m.from > 0 ? m.from : -m.from;
        if (f > m.from - d * 1e-4f && f < m.from + d * 1e-4f) {
            std::memcpy(&out, &m.to, 4);
            break;
        }
    }
    static u32 logged = 0;
    if (logged < 64) {
        ++logged;
        std::printf("DMC4SE: shader %08llx literal %08x (%g)%s\n", (unsigned long long)pgm_hash, code,
                    double(f), out != code ? " set for the back buffer" : "");
    }
    return out;
}
'''
LIT_USE_OLD = '        value = get_imm(operand.code);\n'
LIT_USE_NEW = '        value = get_imm(Dmc4MovieLiteral(info.pgm_hash, operand.code)); // dmc4-android-movielit\n'
TRANSLATE_FILE = 'gpu/shadps4/shader_recompiler/frontend/translate/translate.cpp'

# dmc4-android-cacheres: compiled shaders are kept on disk; the movie literals depend on the resolution,
# so DMC4's shader cache is cleared once after this change and whenever render_resolution changes.
CACHERES_OLD = ('    echo "DMC4SE: render_resolution $(setting render_resolution), surface $GOW3_WINDOW_SIZE, '
                'screen scissor fix $GOW3_DMC_SCREEN_SCISSOR"\n')
CACHERES_NEW = CACHERES_OLD + r'''    dmc4_cache_tag="movielit1 $(setting render_resolution)" # dmc4-android-cacheres
    if [ "$(cat "$data_root/dmc4.cache_tag" 2>/dev/null)" != "$dmc4_cache_tag" ]; then
        rm -rf "$files/home/gow3port/.local/share/shadPS4/cache/CUSA01708"
        echo "$dmc4_cache_tag" > "$data_root/dmc4.cache_tag"
        echo "DMC4SE: shader cache cleared ($dmc4_cache_tag)"
    fi
'''

# dmc4-android-levels: the cutscene movies are still very quiet at port 1's gain 4 (user, 2026-12-11), so
# which port carries them and how loud is not known: GOW3_AUDIO_LEVELS=1 logs every 5 s each port's
# peak (after the gains, before the clip) and the volumes the game set (32768 = 0 dB).
AUDIO_FILE = 'src/runtime_audio.c'
LVL1_OLD = '    float extra_gain; /* dmc4-android-moviegain: GOW3_AUDIO_S16_GAIN on 16-bit stereo ports */\n'
LVL1_NEW = LVL1_OLD + '    float lvl_peak; unsigned lvl_frames; /* dmc4-android-levels */\n'
LVL2_OLD = '                if (left>1) left=1; if (left<-1) left=-1;\n'
LVL2_NEW = ('                { float al=left<0 ? -left : left, ar=right<0 ? -right : right; /* dmc4-android-levels */\n'
            '                  if (al>p->lvl_peak) p->lvl_peak=al; if (ar>p->lvl_peak) p->lvl_peak=ar; }\n' + LVL2_OLD)
LVL3_OLD = '        if (p->dump) fwrite(converted,1,bytes,p->dump);\n'
LVL3_NEW = r'''        { /* dmc4-android-levels: GOW3_AUDIO_LEVELS=1: each port's peak and volumes every 5 s */
            static int levels=-1;
            if (levels<0) { const char *e=getenv("GOW3_AUDIO_LEVELS"); levels=e && e[0]=='1'; }
            if (levels) {
                p->lvl_frames+=(unsigned)p->frames;
                if (p->lvl_frames>=5u*48000u) {
                    printf("Audio levels port %d: peak %.3f (gain %.2f), volumes %d %d %d %d %d %d %d %d\n",
                           (int)(p-ports),(double)p->lvl_peak,(double)p->extra_gain,(int)p->volume[0],(int)p->volume[1],
                           (int)p->volume[2],(int)p->volume[3],(int)p->volume[4],(int)p->volume[5],(int)p->volume[6],
                           (int)p->volume[7]);
                    p->lvl_peak=0; p->lvl_frames=0;
                }
            }
        }
''' + LVL3_OLD
LVLRB_OLD = '    export GOW3_PASS_BARRIER=${GOW3_PASS_BARRIER:-1} # dmc4-android-barrier: every GPU (the black flashes)\n'
LVLRB_NEW = LVLRB_OLD + '    export GOW3_AUDIO_LEVELS=${GOW3_AUDIO_LEVELS:-1} # dmc4-android-levels (the quiet movies)\n'

# dmc4-android-pcmgain: the cutscene movies' sound is not on audio port 1 but in the Ngs2 mix (port 0:
# GOW3_AUDIO_LEVELS, 2026-12-11, peak 0.15 during the intro with port 1 silent). The game plays the
# AvPlayer sound as PCM sampler voices (its own sounds are ATRAC9): DMC4_PCM_GAIN (default 4) for those.
NGS2_FILE = 'src/runtime_ngs2.c'
PCM_OLD = ('static void route(Voice *v, const float *samples, uint32_t channels, uint32_t frames) {\n'
           '    for (int p = 0; p < NGS2_MAX_PORTS; ++p) {\n')
PCM_NEW = ('static void route(Voice *v, const float *samples, uint32_t channels, uint32_t frames) {\n'
           '    float pcm_gain = 1.f; /* dmc4-android-pcmgain: DMC4_PCM_GAIN for PCM sampler voices (the movies) */\n'
           '    if (rack_kind(v->rack->id) == 0 && v->format.waveform_type != NGS2_WAVE_ATRAC9) {\n'
           '        static float g = -1.f;\n'
           '        if (g < 0.f) {\n'
           '            const char *e = getenv("DMC4_PCM_GAIN");\n'
           '            g = e && *e ? (float)atof(e) : 4.f;\n'
           '            printf("Runtime: Ngs2 PCM voices (the movies\' sound) x%.2f (DMC4_PCM_GAIN)\\n", (double)g);\n'
           '        }\n'
           '        pcm_gain = g;\n'
           '    }\n'
           '    for (int p = 0; p < NGS2_MAX_PORTS; ++p) {\n')
PCM2_OLD = '        mix_into(d, samples, channels, frames, v->ports[p].volume, matrix, matrix ? v->matrix_levels[m] : 0);\n    }\n}\n'
PCM2_NEW = ('        mix_into(d, samples, channels, frames, v->ports[p].volume * pcm_gain, matrix, matrix ? v->matrix_levels[m] : 0);\n'
            '    }\n}\n')
# The port 1 gain of dmc4-android-moviegain2 did nothing (port 1 stays silent): back to 2.
MOVIEGAIN3_OLD = '    export GOW3_AUDIO_PORT_GAIN=${GOW3_AUDIO_PORT_GAIN:-1=4.0} # dmc4-android-moviegain2 (was 2)\n'
MOVIEGAIN3_NEW = '    export GOW3_AUDIO_PORT_GAIN=${GOW3_AUDIO_PORT_GAIN:-1=2.0} # dmc4-android-moviegain2: port 1 is silent; dmc4-android-pcmgain\n'

# dmc4-android-moviesprite: the pass dump of the intro at 540p (2026-12-11) shows the movie converted whole
# into its own 960x540 target (vs f90f5dd9 ps a93c8b31: "CAPCOM PRESENTS" complete), then drawn onto the
# screen by a 2D sprite (vs 7c15691a ps 5af574d8) sized for 1920x1080: only its top-left W/1920 showed.
# While movie frames are scaled, such sprite draws (DMC4_MOVIE_SPRITE_PS, default 5af574d8) whose quad
# reaches past the back buffer are scaled by W/1920, H/1080 into it (the fit of dmc4-android-fit).
# The constant and literal experiments (movieuv2, movielit) found nothing: off unless DMC4_MOVIE_UV=1.
SPRITE_HELPER_OLD = '// bsr-android-skipdraw: BSR_SKIP_DRAW_PS=hash[,hash] leaves out the draws with those pixel\n'
SPRITE_HELPER_NEW = r"""// dmc4-android-moviesprite: while movie frames are scaled (the last one under 1 s ago), a sprite draw
// with a DMC4_MOVIE_SPRITE_PS pixel shader (default 5af574d8) whose quad reaches past the WxH back
// buffer (a 1920x1080 movie sprite) is scaled by W/1920, H/1080. DMC4_MOVIE_SPRITE=0: off.
static bool Dmc4MovieSprite(const GraphicsPipeline* pipeline, const AmdGpu::Regs& regs) {
    struct List { std::array<u64, 8> ps{}; u32 count = 0; };
    static const List list = [] {
        List l{};
        const auto& fit = Dmc4FitSize();
        const char* off = std::getenv("DMC4_MOVIE_SPRITE");
        if (!fit.first || fit.first >= 1920 || (off && off[0] == '0') || &g_dmc4_movie_ms == nullptr) return l;
        const char* env = std::getenv("DMC4_MOVIE_SPRITE_PS");
        if (!env) env = "5af574d8";
        for (const char* p = env; *p && l.count < l.ps.size();) {
            char* end = nullptr;
            const unsigned long long v = std::strtoull(p, &end, 16);
            if (end == p) break;
            l.ps[l.count++] = v;
            p = *end == ',' ? end + 1 : end;
        }
        std::printf("DMC4SE: movie sprites (ps %s) drawn at %ux%u (DMC4_MOVIE_SPRITE_PS, DMC4_MOVIE_SPRITE)\n",
                    env, fit.first, fit.second);
        return l;
    }();
    if (!list.count) return false;
    const long long now = std::chrono::duration_cast<std::chrono::milliseconds>(
                              std::chrono::steady_clock::now().time_since_epoch()).count();
    if (now - g_dmc4_movie_ms.load(std::memory_order_relaxed) > 1000) return false;
    const u64 ps_hash = pipeline->GetStage(Shader::SwStage::Fragment).pgm_hash;
    bool listed = false;
    for (u32 k = 0; k < list.count && !listed; ++k) listed = list.ps[k] == ps_hash;
    if (!listed) return false;
    static u32 seen = 0;
    const float W = float(Dmc4FitSize().first), H = float(Dmc4FitSize().second);
    const auto& vs_info = pipeline->GetStage(Shader::SwStage::Vertex);
    const auto& fetch = pipeline->GetFetchShader();
    bool known = false, big = false;
    float max_x = 0.f, max_y = 0.f;
    if (fetch && !fetch->attributes.empty()) {
        const auto& attrib = fetch->attributes[0];
        const auto buffer = attrib.GetSharp(vs_info);
        const u32 stride = buffer.GetStride();
        u32 first = regs.index_offset;
        if (first == 0 && fetch->vertex_offset_sgpr != -1) first = regs.vs_program.user_data[fetch->vertex_offset_sgpr];
        if (stride >= 8 && stride <= 64) {
            for (u32 k = 0; k < 4; ++k) {
                float v[2];
                if (!BsrRead(u64(buffer.base_address) + u64(first + k) * stride + attrib.inst_offset, v, sizeof(v)))
                    break;
                known = true;
                max_x = std::max(max_x, v[0]);
                max_y = std::max(max_y, v[1] < 0 ? -v[1] : v[1]);
            }
        }
        // Pixel positions past the back buffer, or clip positions past its edge.
        if (known) big = max_x > 4.0f ? (max_x > W * 1.25f || max_y > H * 1.25f) : (max_x > 1.5f || max_y > 1.5f);
    }
    if (!known) big = true; // no readable positions: the movie sprite is the only listed draw during a movie
    if (seen < 6) {
        ++seen;
        std::printf("DMC4SE: movie sprite ps %08llx vs %08llx: positions %s (max %g, %g) -> %s\n",
                    (unsigned long long)ps_hash, (unsigned long long)vs_info.pgm_hash, known ? "read" : "unknown",
                    double(max_x), double(max_y), big ? "scaled to fit" : "kept");
    }
    return big;
}
""" + SPRITE_HELPER_OLD
SPRITE_USE_OLD = '    // bsr-android-uifit2 uiproj29: 2D projection fixed in Draw (BsrUiProjFix)\n'
SPRITE_USE_NEW = ('    if (const auto& fit = Dmc4FitSize(); fit.first && state.width == fit.first && // dmc4-android-moviesprite\n'
                  '        state.height == fit.second && target_scale[0] == 1.0f && target_scale[1] == 1.0f &&\n'
                  '        Dmc4MovieSprite(pipeline, Regs())) {\n'
                  '        target_scale = {float(fit.first) / 1920.0f, float(fit.second) / 1080.0f};\n'
                  '    }\n' + SPRITE_USE_OLD)
UVOFF_OLD = "        if (!fit.first || fit.first >= 1920 || (off && off[0] == '0')) return l;\n"
UVOFF_NEW = "        if (!fit.first || fit.first >= 1920 || !(off && off[0] == '1')) return l; // dmc4-android-moviesprite: off by default\n"
LITOFF_OLD = "        if (!fit || (off && off[0] == '0') || std::sscanf(fit, \"%ux%u\", &w, &h) != 2 || !w || !h ||\n"
LITOFF_NEW = "        if (!fit || !(off && off[0] == '1') || std::sscanf(fit, \"%ux%u\", &w, &h) != 2 || !w || !h || // dmc4-android-moviesprite: off\n"

# dmc4-android-spriteuv: scaling the movie sprite (moviesprite) put the same cut picture into the top-left
# quarter (2026-12-11): the sprite already fills the 960x540 screen, but its texture coordinates run to
# W/1920 of the movie target (the game takes the target for 1920x1080). So the sprite keeps its size and,
# before its vertices are read, its coordinates of about W/1920 (H/1080) become 1.
SPRITEUV_SCALE_OLD = '        Dmc4MovieSprite(pipeline, Regs())) {\n'
SPRITEUV_SCALE_NEW = '        (false && Dmc4MovieSprite(pipeline, Regs()))) { // dmc4-android-spriteuv: the sprite keeps its size\n'
SPRITEUV_FN_OLD = '// bsr-android-skipdraw: BSR_SKIP_DRAW_PS=hash[,hash] leaves out the draws with those pixel\n'
SPRITEUV_FN_NEW = r"""// dmc4-android-spriteuv: while movie frames are scaled, the movie sprite's (DMC4_MOVIE_SPRITE_PS, default
// 5af574d8) texture coordinates of about W/1920 (H/1080) become 1: it samples its whole movie target.
static void Dmc4MovieSpriteUv(const GraphicsPipeline* pipeline, const AmdGpu::Regs& regs) {
    struct List { std::array<u64, 8> ps{}; u32 count = 0; };
    static const List list = [] {
        List l{};
        const auto& fit = Dmc4FitSize();
        const char* off = std::getenv("DMC4_MOVIE_SPRITE");
        if (!fit.first || fit.first >= 1920 || (off && off[0] == '0') || &g_dmc4_movie_ms == nullptr) return l;
        const char* env = std::getenv("DMC4_MOVIE_SPRITE_PS");
        if (!env) env = "5af574d8";
        for (const char* p = env; *p && l.count < l.ps.size();) {
            char* end = nullptr;
            const unsigned long long v = std::strtoull(p, &end, 16);
            if (end == p) break;
            l.ps[l.count++] = v;
            p = *end == ',' ? end + 1 : end;
        }
        std::printf("DMC4SE: movie sprites (ps %s) sample their whole target at %ux%u (DMC4_MOVIE_SPRITE)\n", env,
                    fit.first, fit.second);
        return l;
    }();
    if (!list.count) return;
    const long long now = std::chrono::duration_cast<std::chrono::milliseconds>(
                              std::chrono::steady_clock::now().time_since_epoch()).count();
    if (now - g_dmc4_movie_ms.load(std::memory_order_relaxed) > 1000) return;
    const u64 ps_hash = pipeline->GetStage(Shader::SwStage::Fragment).pgm_hash;
    bool listed = false;
    for (u32 k = 0; k < list.count && !listed; ++k) listed = list.ps[k] == ps_hash;
    if (!listed) return;
    const auto& vs_info = pipeline->GetStage(Shader::SwStage::Vertex);
    const auto& fetch = pipeline->GetFetchShader();
    static u32 seen = 0, fixed = 0;
    if (!fetch) {
        if (seen++ < 4) std::printf("DMC4SE: movie sprite (ps %08llx) without a fetch shader\n", (unsigned long long)ps_hash);
        return;
    }
    const float rx = float(Dmc4FitSize().first) / 1920.0f, ry = float(Dmc4FitSize().second) / 1080.0f;
    const auto& ud = regs.vs_program.user_data;
    bool changed = false;
    u32 ai = 0;
    for (const auto& attrib : fetch->attributes) {
        ++ai;
        const auto buffer = attrib.GetSharp(vs_info);
        const u32 stride = buffer.GetStride();
        if (stride < 8 || stride > 64) continue;
        u32 first = regs.index_offset;
        if (first == 0 && fetch->vertex_offset_sgpr != -1) first = ud[fetch->vertex_offset_sgpr];
        for (u32 k = 0; k < 4; ++k) {
            const u64 at = u64(buffer.base_address) + u64(first + k) * stride + attrib.inst_offset;
            float v[16];
            if (!BsrRead(at, v, stride)) break;
            if (seen < 2) {
                std::printf("DMC4SE: movie sprite vs %08llx attrib %u stride %u vertex %u:",
                            (unsigned long long)vs_info.pgm_hash, ai - 1, stride, k);
                for (u32 c = 0; c < stride / 4; ++c) std::printf(" %g", double(v[c]));
                std::printf("\n");
            }
            for (u32 c = 0; c < stride / 4; ++c) {
                const bool nx = v[c] > rx - 0.02f && v[c] < rx + 0.02f;
                const bool ny = v[c] > ry - 0.02f && v[c] < ry + 0.02f;
                if (nx || ny) {
                    reinterpret_cast<float*>(at)[c] = v[c] / (nx ? rx : ry);
                    changed = true;
                }
            }
        }
    }
    ++seen;
    if (changed && (fixed < 4 || (fixed & (fixed - 1)) == 0)) {
        std::printf("DMC4SE: movie sprite %u (ps %08llx): coordinates up to %g/%g now reach 1\n", fixed + 1,
                    (unsigned long long)ps_hash, double(rx), double(ry));
    }
    if (changed) ++fixed;
}
""" + SPRITEUV_FN_OLD
SPRITEUV_CALL_OLD = '    Dmc4MovieUvFix(pipeline, Regs()); // dmc4-android-movieuv\n'
SPRITEUV_CALL_NEW = SPRITEUV_CALL_OLD + '    Dmc4MovieSpriteUv(pipeline, Regs()); // dmc4-android-spriteuv\n'

# dmc4-android-imagewatch: at 540p the intro's movie sprite samples 0x108a428000 while the movie is converted
# into a render target at 0x108a438000 (log of 2026-12-11), and the sprite shows the picture cut. To see how
# the texture cache gives the sprite its texture, GOW3_IMAGE_WATCH=<hex address>[,...] logs every image
# lookup (not served by the lookup cache) whose range or whose overlapping images contain such an address:
# the request, the images found there, and the image and view it gets.
WATCH_NEW_OLD = '    // Create and register a new image\n'
WATCH_NEW_NEW = '    const bool dmc4_watch_new = !image_id; // dmc4-android-imagewatch\n' + WATCH_NEW_OLD
WATCH_LOG_OLD = '    // If the image requested is a subresource of the image from cache record its location.\n'
WATCH_LOG_NEW = r'''    { // dmc4-android-imagewatch: GOW3_IMAGE_WATCH=<hex address>[,...]
        static const std::vector<u64> watch = [] {
            std::vector<u64> list;
            const char* env = std::getenv("GOW3_IMAGE_WATCH");
            for (const char* p = env ? env : ""; *p;) {
                char* end = nullptr;
                const unsigned long long v = std::strtoull(p, &end, 16);
                if (end == p) break;
                list.push_back(v);
                p = *end == ',' ? end + 1 : end;
            }
            if (!list.empty()) std::printf("Texture cache: watching %zu address(es) (GOW3_IMAGE_WATCH)\n", list.size());
            return list;
        }();
        static u32 watch_lines = 0;
        const auto contains = [](const ImageInfo& i, u64 a) {
            return a >= i.guest_address && a < i.guest_address + i.guest_size;
        };
        bool hit = false;
        for (const u64 a : watch) {
            hit = hit || contains(info, a);
            for (const auto& cid : image_ids) hit = hit || contains(slot_images[cid].info, a);
        }
        if (hit && watch_lines < 80) {
            ++watch_lines;
            const auto describe = [](const ImageInfo& i) {
                char text[200];
                std::snprintf(text, sizeof(text), "%#llx+%#x %ux%u pitch %u %s tile %u mips %u layers %u",
                              (unsigned long long)i.guest_address, i.guest_size, i.size.width, i.size.height,
                              i.pitch, vk::to_string(i.pixel_format).c_str(), u32(i.tile_mode),
                              u32(i.resources.levels), u32(i.resources.layers));
                return std::string(text);
            };
            std::printf("Image watch: request %s binding %u\n", describe(info).c_str(), u32(desc.type));
            for (const auto& cid : image_ids)
                std::printf("Image watch:   found %s\n", describe(slot_images[cid].info).c_str());
            std::printf("Image watch:   -> %s %s, view mip %d slice %d\n", dmc4_watch_new ? "new" : "existing",
                        describe(slot_images[image_id].info).c_str(), view_mip, view_slice);
        }
    }
''' + WATCH_LOG_OLD
TEXCACHE_FILE = 'gpu/shadps4/video_core/texture_cache/texture_cache.cpp'

# dmc4-android-uvmul: one run with every log (2026-12-11): the movie is converted whole into the 960x540 target
# 0x108a428000 (pass 002) and the sprite (pass 015) samples that same image, with no constants of its own, yet
# shows its top-left W/1920. The sprite's texture coordinates are 16-bit integers at byte 16 of each 32-byte
# vertex (4 .. 4091: 4096 = the whole texture). While movie frames are scaled they are multiplied by
# DMC4_MOVIE_SPRITE_UVMUL (default 1920/W), once (values past 4200 are left alone).
UVMUL_FN_OLD = '// bsr-android-skipdraw: BSR_SKIP_DRAW_PS=hash[,hash] leaves out the draws with those pixel\n'
UVMUL_FN_NEW = r"""// dmc4-android-uvmul: the movie sprite's 16-bit texture coordinates (byte 16 of its 32-byte vertices) times
// DMC4_MOVIE_SPRITE_UVMUL (default 1920/W) while movie frames are scaled; DMC4_MOVIE_SPRITE=0: off.
static void Dmc4MovieSpriteUvMul(const GraphicsPipeline* pipeline, const AmdGpu::Regs& regs) {
    static const float mul = [] {
        const auto& fit = Dmc4FitSize();
        const char* off = std::getenv("DMC4_MOVIE_SPRITE");
        if (!fit.first || fit.first >= 1920 || (off && off[0] == '0') || &g_dmc4_movie_ms == nullptr) return 0.0f;
        const char* env = std::getenv("DMC4_MOVIE_SPRITE_UVMUL");
        const float m = env && *env ? float(std::atof(env)) : 1920.0f / float(fit.first);
        std::printf("DMC4SE: movie sprite coordinates x%g (DMC4_MOVIE_SPRITE_UVMUL)\n", double(m));
        return m;
    }();
    if (mul <= 0.0f || mul == 1.0f) return;
    const long long now = std::chrono::duration_cast<std::chrono::milliseconds>(
                              std::chrono::steady_clock::now().time_since_epoch()).count();
    if (now - g_dmc4_movie_ms.load(std::memory_order_relaxed) > 1000) return;
    static const u64 sprite_ps = [] {
        const char* env = std::getenv("DMC4_MOVIE_SPRITE_PS");
        return env && *env ? u64(std::strtoull(env, nullptr, 16)) : u64(0x5af574d8);
    }();
    if (pipeline->GetStage(Shader::SwStage::Fragment).pgm_hash != sprite_ps) return;
    const auto& vs_info = pipeline->GetStage(Shader::SwStage::Vertex);
    const auto& fetch = pipeline->GetFetchShader();
    if (!fetch || fetch->attributes.empty()) return;
    const auto& attrib = fetch->attributes[0];
    const auto buffer = attrib.GetSharp(vs_info);
    if (buffer.GetStride() != 32) return;
    u32 first = regs.index_offset;
    if (first == 0 && fetch->vertex_offset_sgpr != -1) first = regs.vs_program.user_data[fetch->vertex_offset_sgpr];
    s16 uv[4][2];
    u64 at[4];
    for (u32 k = 0; k < 4; ++k) {
        at[k] = u64(buffer.base_address) + u64(first + k) * 32 + attrib.inst_offset + 16;
        if (!BsrRead(at[k], uv[k], sizeof(uv[k]))) return;
        for (u32 c = 0; c < 2; ++c)
            if (uv[k][c] > 4200 || uv[k][c] < -200) return; // done already, or not texture coordinates
    }
    for (u32 k = 0; k < 4; ++k) {
        s16 out[2];
        for (u32 c = 0; c < 2; ++c) {
            const float v = float(uv[k][c]) * mul;
            out[c] = s16(v > 32767.f ? 32767.f : v < -32768.f ? -32768.f : v);
        }
        std::memcpy(reinterpret_cast<void*>(at[k]), out, sizeof(out));
    }
    static u32 fixed = 0;
    if (fixed < 4 || (fixed & (fixed - 1)) == 0)
        std::printf("DMC4SE: movie sprite %u: coordinates %d,%d..%d,%d x%g\n", fixed + 1, uv[0][0], uv[0][1],
                    uv[3][0], uv[3][1], double(mul));
    ++fixed;
}
""" + UVMUL_FN_OLD
UVMUL_CALL_OLD = '    Dmc4MovieSpriteUv(pipeline, Regs()); // dmc4-android-spriteuv\n'
UVMUL_CALL_NEW = UVMUL_CALL_OLD + '    Dmc4MovieSpriteUvMul(pipeline, Regs()); // dmc4-android-uvmul\n'

# dmc4-android-moviefix: below 540p the intro movie's render target came out invalid (cb0 off, format 0) and the
# intro stayed black (pass log 2026-12-12, 480p and 360p). The 480p/360p patches now carry Basara's moviefix (the
# render-target size-fitting loop skips targets without the 0x3e flags; the same MT Framework code), so the movie
# target keeps 1920x1080: the frames stay 1920x1080 and the movie sprite needs no coordinate change.
MOVIEFIX_OLD = '    [ "$render_res" != 1920x1080 ] && export DMC4_FIT_SIZE=${DMC4_FIT_SIZE:-$render_res}\n'
MOVIEFIX_NEW = MOVIEFIX_OLD + (
    '    case "$(setting render_resolution)" in 480p|360p) # dmc4-android-moviefix: the movie target stays 1920x1080\n'
    '        export DMC4_MOVIE_SIZE=${DMC4_MOVIE_SIZE:-1920x1080} DMC4_MOVIE_SPRITE_UVMUL=${DMC4_MOVIE_SPRITE_UVMUL:-1} ;;\n'
    '    esac\n')

# dmc4-android-moviefix2: with the movie target at 1920x1080 (moviefix) the intro showed at 480p/360p, but cut to
# its top-left W/1920 like 540p was: the sprite still needs its coordinates times 1920/W (dmc4-android-uvmul).
MOVIEFIX2_OLD = '        export DMC4_MOVIE_SIZE=${DMC4_MOVIE_SIZE:-1920x1080} DMC4_MOVIE_SPRITE_UVMUL=${DMC4_MOVIE_SPRITE_UVMUL:-1} ;;\n'
MOVIEFIX2_NEW = '        export DMC4_MOVIE_SIZE=${DMC4_MOVIE_SIZE:-1920x1080} ;; # dmc4-android-moviefix2: sprite coordinates x1920/W\n'

# dmc4-android-movieclock: at 480p/360p the movie frames stay 1920x1080 (moviefix), so the movie clock that gates
# the sprite fix (set only for scaled frames) never ran and the intro stayed cut: it is set for every movie frame.
MOVIECLOCK_OLD = '    if (movie_scaled) { // dmc4-android-movieuv\n'
MOVIECLOCK_NEW = '    if (movie_size.first) { // dmc4-android-movieuv; dmc4-android-movieclock: every movie frame, scaled or not\n'

# dmc4-android-cheats: Infinite Health, 1 Hit Kill, Red Orbs, Proud Souls, Devil Trigger, Royal Guard (see the C comment);
# the launcher's Cheat tab, the in-game menu and the badge are dmc4_launcher.py's. dmc.ini dmc4_cheats=0 leaves them out.
DMC4CHEATS_FN_OLD = 'static void apply_patches(const char *path, Segment *segments, uint64_t ns, const Reloc *relocs, uint64_t nr) {\n'
DMC4CHEATS_FN_NEW = r'''/* dmc4-android-cheats: Devil May Cry 4 SE (CUSA01708 v01.00) cheats, single player, offline. The sites are those of
 * Weysincha's GoldHEN cheats for this eboot (GoldHEN_Cheat_Repository CUSA01708_01.00: God mode, Inf Red Orbs, Inf Proud
 * Souls, Inf Devil Trigger, Dante Inf Royal Guard), here each a jump to a cave that reads its flag byte first, so with every
 * flag 0 the game runs its own instructions; 1 Hit Kill is ours (the same damage site: enemies' HP to 0). The hooks' bytes
 * are checked against the image before anything is written; the caves sit in the zero tail of the code segment's last page
 * (0xee7228..0xee8000, GoldHEN's cave place), the flags after the data segment's end on its last page (0x1292f00 + 0
 * godmode, 1 onehit, 2 orbs, 3 souls, 4 dt, 5 royal). DMC4_CHEATS (run-bionic.sh) installs them; the flags come from
 * DMC4_CHEATS_FILE ("godmode=1" lines), read again every 300 ms, so the in-game menu changes them while playing. */
static const unsigned char dmc4_cw0[50] = {0xc5,0xfa,0x10,0x43,0x40,0xc5,0xfa,0x5c,0xd9,0x83,0xbb,0x9c,0x00,0x00,0x00,0x03,0x75,0x0e,0x80,0x3d,0xa7,0xbc,0x3a,0x00,0x00,0x74,0x12,0xe9,0x91,0xea,0x3a,0xff,0x80,0x3d,0x9a,0xbc,0x3a,0x00,0x00,0x74,0x04,0xc5,0xe0,0x57,0xdb,0xe9,0x7a,0xea,0x3a,0xff};
static const unsigned char dmc4_cw1[9] = {0xe9,0x58,0x15,0xc5,0x00,0x90,0x90,0x90,0x90};
static const unsigned char dmc4_co1[9] = {0xc5,0xfa,0x10,0x43,0x40,0xc5,0xfa,0x5c,0xd9};
static const unsigned char dmc4_cw2[25] = {0x8b,0x83,0x84,0x01,0x00,0x00,0x80,0x3d,0x75,0xbc,0x3a,0x00,0x00,0x74,0x05,0xb8,0x7f,0x96,0x98,0x00,0xe9,0x51,0xc9,0x31,0xff};
static const unsigned char dmc4_cw3[6] = {0xe9,0x97,0x36,0xce,0x00,0x90};
static const unsigned char dmc4_co3[6] = {0x8b,0x83,0x84,0x01,0x00,0x00};
static const unsigned char dmc4_cw4[24] = {0x80,0x3d,0x5c,0xbc,0x3a,0x00,0x00,0x74,0x05,0xb8,0x3f,0x42,0x0f,0x00,0x3d,0x3f,0x42,0x0f,0x00,0xe9,0x69,0x8d,0x33,0xff};
static const unsigned char dmc4_cw5[5] = {0xe9,0x7f,0x72,0xcc,0x00};
static const unsigned char dmc4_co5[5] = {0x3d,0x3f,0x42,0x0f,0x00};
static const unsigned char dmc4_cw6[24] = {0x80,0x3d,0x3c,0xbc,0x3a,0x00,0x00,0x74,0x05,0xb8,0x3f,0x42,0x0f,0x00,0x3d,0x3f,0x42,0x0f,0x00,0xe9,0x79,0x8d,0x33,0xff};
static const unsigned char dmc4_cw7[5] = {0xe9,0x6f,0x72,0xcc,0x00};
static const unsigned char dmc4_co7[5] = {0x3d,0x3f,0x42,0x0f,0x00};
static const unsigned char dmc4_cw8[24] = {0x80,0x3d,0x1c,0xbc,0x3a,0x00,0x00,0x74,0x05,0xb8,0x3f,0x42,0x0f,0x00,0x3d,0x3f,0x42,0x0f,0x00,0xe9,0x85,0x8d,0x33,0xff};
static const unsigned char dmc4_cw9[5] = {0xe9,0x63,0x72,0xcc,0x00};
static const unsigned char dmc4_co9[5] = {0x3d,0x3f,0x42,0x0f,0x00};
static const unsigned char dmc4_cw10[24] = {0x80,0x3d,0xfc,0xbb,0x3a,0x00,0x00,0x74,0x05,0xb8,0x3f,0x42,0x0f,0x00,0x3d,0x3f,0x42,0x0f,0x00,0xe9,0x8e,0x8d,0x33,0xff};
static const unsigned char dmc4_cw11[5] = {0xe9,0x5a,0x72,0xcc,0x00};
static const unsigned char dmc4_co11[5] = {0x3d,0x3f,0x42,0x0f,0x00};
static const unsigned char dmc4_cw12[24] = {0x80,0x3d,0xdc,0xbb,0x3a,0x00,0x00,0x74,0x05,0xb8,0x3f,0x42,0x0f,0x00,0x3d,0x3f,0x42,0x0f,0x00,0xe9,0x97,0x8d,0x33,0xff};
static const unsigned char dmc4_cw13[5] = {0xe9,0x51,0x72,0xcc,0x00};
static const unsigned char dmc4_co13[5] = {0x3d,0x3f,0x42,0x0f,0x00};
static const unsigned char dmc4_cw14[30] = {0x80,0x3d,0xbd,0xbb,0x3a,0x00,0x00,0x74,0x08,0xc5,0xfa,0x10,0x8b,0x68,0x2a,0x00,0x00,0xc5,0xfa,0x11,0x8b,0x64,0x2a,0x00,0x00,0xe9,0x7e,0x04,0x6b,0xff};
static const unsigned char dmc4_cw15[8] = {0xe9,0x67,0xfb,0x94,0x00,0x90,0x90,0x90};
static const unsigned char dmc4_co15[8] = {0xc5,0xfa,0x11,0x8b,0x64,0x2a,0x00,0x00};
static const unsigned char dmc4_cw16[30] = {0x80,0x3d,0x9d,0xbb,0x3a,0x00,0x00,0x74,0x08,0xc5,0xfa,0x10,0x8b,0x68,0x2a,0x00,0x00,0xc5,0xfa,0x11,0x8b,0x64,0x2a,0x00,0x00,0xe9,0x67,0x03,0x6b,0xff};
static const unsigned char dmc4_cw17[8] = {0xe9,0x7e,0xfc,0x94,0x00,0x90,0x90,0x90};
static const unsigned char dmc4_co17[8] = {0xc5,0xfa,0x11,0x8b,0x64,0x2a,0x00,0x00};
static const unsigned char dmc4_cw18[30] = {0x80,0x3d,0x7d,0xbb,0x3a,0x00,0x00,0x74,0x08,0xc5,0xfa,0x10,0x8b,0x68,0x2a,0x00,0x00,0xc5,0xfa,0x11,0x8b,0x64,0x2a,0x00,0x00,0xe9,0x29,0x11,0x6b,0xff};
static const unsigned char dmc4_cw19[8] = {0xe9,0xbc,0xee,0x94,0x00,0x90,0x90,0x90};
static const unsigned char dmc4_co19[8] = {0xc5,0xfa,0x11,0x8b,0x64,0x2a,0x00,0x00};
static const unsigned char dmc4_cw20[30] = {0x80,0x3d,0x5e,0xbb,0x3a,0x00,0x00,0x74,0x08,0xc5,0xfa,0x11,0x83,0x40,0x99,0x01,0x00,0xc5,0xfa,0x10,0x83,0x40,0x99,0x01,0x00,0xe9,0x08,0x94,0x1d,0xff};
static const unsigned char dmc4_cw21[8] = {0xe9,0xdd,0x6b,0xe2,0x00,0x90,0x90,0x90};
static const unsigned char dmc4_co21[8] = {0xc5,0xfa,0x10,0x83,0x40,0x99,0x01,0x00};
static const struct { uint64_t at; uint32_t len; const unsigned char *now, *was; } dmc4_cheat_writes[] = {
    {0xee7240, 50, dmc4_cw0, 0},
    {0x295ce3, 9, dmc4_cw1, dmc4_co1},
    {0xee7280, 25, dmc4_cw2, 0},
    {0x203be4, 6, dmc4_cw3, dmc4_co3},
    {0xee72a0, 24, dmc4_cw4, 0},
    {0x22001c, 5, dmc4_cw5, dmc4_co5},
    {0xee72c0, 24, dmc4_cw6, 0},
    {0x22004c, 5, dmc4_cw7, dmc4_co7},
    {0xee72e0, 24, dmc4_cw8, 0},
    {0x220078, 5, dmc4_cw9, dmc4_co9},
    {0xee7300, 24, dmc4_cw10, 0},
    {0x2200a1, 5, dmc4_cw11, dmc4_co11},
    {0xee7320, 24, dmc4_cw12, 0},
    {0x2200ca, 5, dmc4_cw13, dmc4_co13},
    {0xee7340, 30, dmc4_cw14, 0},
    {0x5977d4, 8, dmc4_cw15, dmc4_co15},
    {0xee7360, 30, dmc4_cw16, 0},
    {0x5976dd, 8, dmc4_cw17, dmc4_co17},
    {0xee7380, 30, dmc4_cw18, 0},
    {0x5984bf, 8, dmc4_cw19, dmc4_co19},
    {0xee73a0, 30, dmc4_cw20, 0},
    {0xc07be, 8, dmc4_cw21, dmc4_co21},
};
#define DMC4_CHEAT_FLAGS 0x1292f00
static char dmc4_cheat_path[512];
static void dmc4_cheat_apply(const char *spec) {
    static int last[6] = {-1, -1, -1, -1, -1, -1};
    static const char *const names[6] = {"godmode", "onehit", "orbs", "souls", "dt", "royal"};
    volatile unsigned char *f = (volatile unsigned char *)(image + DMC4_CHEAT_FLAGS);
    for (int k = 0; k < 6; ++k) {
        int v = 0;
        const char *p = spec;
        while ((p = strstr(p, names[k])) != NULL) {
            const char *q = p + strlen(names[k]);
            if ((p == spec || strchr(",; \n\r\t", p[-1])) && *q == '=') { v = atoi(q + 1); break; }
            p = q;
        }
        v = v == 1;
        if (v == last[k]) continue;
        f[k] = (unsigned char)v;
        printf("DMC4SE: cheat %s %s\n", names[k], v ? "on" : "off");
        fflush(stdout);
        last[k] = v;
    }
}
#ifndef _WIN32
static void *dmc4_cheat_watch(void *unused) {
    (void)unused;
    char buf[256], seen[256] = "";
    for (;;) {
        FILE *in = fopen(dmc4_cheat_path, "r");
        size_t n = 0;
        if (in) { n = fread(buf, 1, sizeof buf - 1, in); fclose(in); }
        buf[n] = 0;
        if (strcmp(buf, seen)) { dmc4_cheat_apply(buf); strcpy(seen, buf); }
        usleep(300 * 1000);
    }
    return NULL;
}
#endif
static void dmc4_cheats_install(Segment *segments, uint64_t ns) {
    const char *t = getenv("GOW3_GAME_TITLE"), *on = getenv("DMC4_CHEATS"), *file = getenv("DMC4_CHEATS_FILE");
    if (!t || strcmp(t, "CUSA01708") || !on || !on[0] || !strcmp(on, "0")) return;
    const size_t count = sizeof dmc4_cheat_writes / sizeof dmc4_cheat_writes[0];
    /* The code segment ends at 0xee7228 and the data segment starts at 0xee8000: the caves lie between, in the image. */
    if (!mapped(segments, ns, 0xee7227, 1) || !mapped(segments, ns, 0xee8000, 1)) {
        printf("DMC4SE: cheats not installed: not the v01.00 layout\n");
        return;
    }
    for (size_t k = 0; k < count; ++k) {
        const uint64_t at = dmc4_cheat_writes[k].at;
        const uint32_t len = dmc4_cheat_writes[k].len;
        int ok;
        if (dmc4_cheat_writes[k].was) {
            ok = mapped(segments, ns, at, len) && !memcmp(image + at, dmc4_cheat_writes[k].was, len);
        } else {
            ok = at >= 0xee7228 && at + len <= 0xee8000;
            for (uint32_t i = 0; i < len && ok; ++i) ok = image[at + i] == 0;
        }
        if (!ok) { printf("DMC4SE: cheats not installed: unexpected bytes at %#llx\n", (unsigned long long)at); return; }
    }
    if (!mapped(segments, ns, 0x12928df, 1) || ((DMC4_CHEAT_FLAGS + 8 - 1) & ~0xfffull) != (0x12928dfull & ~0xfffull)) {
        printf("DMC4SE: cheats not installed: the flags' page is not the data segment's last\n");
        return;
    }
    for (size_t k = 0; k < count; ++k)
        memcpy(image + dmc4_cheat_writes[k].at, dmc4_cheat_writes[k].now, dmc4_cheat_writes[k].len);
    memset(image + DMC4_CHEAT_FLAGS, 0, 8);
    printf("DMC4SE: cheats installed (%zu writes; God Mode, 1 Hit Kill, Red Orbs, Proud Souls, Devil Trigger, Royal Guard)\n", count);
    dmc4_cheat_apply(on);
#ifndef _WIN32
    if (file && *file && strlen(file) + 4 < sizeof dmc4_cheat_path) {
        char marker[sizeof dmc4_cheat_path];
        snprintf(marker, sizeof marker, "%s.on", file); /* the in-game menu: the cheats are in this run */
        FILE *m = fopen(marker, "w");
        if (m) fclose(m);
        strcpy(dmc4_cheat_path, file);
        pthread_t th;
        if (!pthread_create(&th, NULL, dmc4_cheat_watch, NULL)) pthread_detach(th);
    }
#endif
}
''' + DMC4CHEATS_FN_OLD
DMC4CHEATS_CALL_OLD = '    bsr_cheats_install(segments, ns); /* bsr-android-cheats */\n'
DMC4CHEATS_CALL_NEW = DMC4CHEATS_CALL_OLD + '    dmc4_cheats_install(segments, ns); /* dmc4-android-cheats */\n'
PROBE_FILE = 'src/probe.c'
DMC4CHEATSRB_OLD = '    case "$(setting render_resolution)" in 480p|360p) # dmc4-android-moviefix: the movie target stays 1920x1080\n'
DMC4CHEATSRB_NEW = ('    rm -f "$data_root/cheats.state.on" # dmc4-android-cheats: probe.c writes it when the cheats are in\n'
                    '    if [ "$(setting dmc4_cheats)" != 0 ] && [ -z "${DMC4_CHEATS:-}" ]; then\n'
                    '        export DMC4_CHEATS=1 DMC4_CHEATS_FILE="$data_root/cheats.state"\n'
                    '        echo "DMC4SE: cheats on ($(tr \'\\n\' \' \' < "$DMC4_CHEATS_FILE" 2>/dev/null))"\n'
                    '    fi\n' + DMC4CHEATSRB_OLD)

# dmc4-android-lightbarrier: the barrier after every render pass (the fix of the black flashes) costs a little GPU time
# (a bit steadier without it, 2026-12-12). GOW3_PASS_BARRIER=2 makes it lighter: only a later pass's shader and copy
# reads wait for the attachment writes (the flashes were a pass reading its predecessor's targets too early), not the
# next pass's own attachment work. 1 stays the full barrier (the default).
LIGHTBAR_OLD1 = ("        const bool on = env && env[0] == '1';\n"
                 '        if (on) std::printf("GPU: memory barrier after every render pass (GOW3_PASS_BARRIER=1)\\n");\n'
                 "        return on;\n"
                 "    }();\n")
LIGHTBAR_NEW1 = ("        const bool on = env && (env[0] == '1' || env[0] == '2');\n"
                 '        if (on) std::printf("GPU: memory barrier after every render pass (GOW3_PASS_BARRIER=%c%s)\\n", env[0],\n'
                 '                            env[0] == \'2\' ? ": shader and copy reads only" : ""); // dmc4-android-lightbarrier\n'
                 "        return on;\n"
                 "    }();\n"
                 "    static const bool light_barrier = [] { // dmc4-android-lightbarrier\n"
                 '        const char* env = std::getenv("GOW3_PASS_BARRIER");\n'
                 "        return env && env[0] == '2';\n"
                 "    }();\n")
LIGHTBAR_OLD2 = ("            cmdbuf.pipelineBarrier2(vk::DependencyInfo{.memoryBarrierCount = 1, .pMemoryBarriers = &mb});\n"
                 "        }\n"
                 "    });\n"
                 "}\n")
LIGHTBAR_NEW2 = ("            const vk::MemoryBarrier2 light{ // dmc4-android-lightbarrier\n"
                 "                .srcStageMask = mb.srcStageMask,\n"
                 "                .srcAccessMask = mb.srcAccessMask,\n"
                 "                .dstStageMask = vk::PipelineStageFlagBits2::eFragmentShader |\n"
                 "                                vk::PipelineStageFlagBits2::eComputeShader |\n"
                 "                                vk::PipelineStageFlagBits2::eTransfer,\n"
                 "                .dstAccessMask = vk::AccessFlagBits2::eShaderRead | vk::AccessFlagBits2::eTransferRead,\n"
                 "            };\n"
                 "            cmdbuf.pipelineBarrier2(vk::DependencyInfo{.memoryBarrierCount = 1,\n"
                 "                                                       .pMemoryBarriers = light_barrier ? &light : &mb});\n"
                 "        }\n"
                 "    });\n"
                 "}\n")
SCHED_FILE = 'gpu/shadps4/video_core/renderer_vulkan/vk_scheduler.cpp'


# dmc4-android-pinmtk: on a MediaTek phone (Dimensity 7300, MT6878: cpu0-3 A55 at 228, cpu4-7 A78 at 1024)
# DMC4SE ran 21 FPS (1%L 10) at 360p; with GOW3_THOR_CPUS=4-7 it held the 30 FPS cap (1%L 27, user,
# 2026-12-12): the game thread landed on the small cores. As Basara (bsr-android-pinmtk): on MediaTek the
# game runs on the cores at least half as fast as the fastest. dmc4.env: DMC4_PIN=0 off, DMC4_PIN=1 on
# any phone, GOW3_THOR_CPUS=4-7 a list of its own.
PINMTK_OLD = '    export GOW3_AUDIO_LEVELS=${GOW3_AUDIO_LEVELS:-1} # dmc4-android-levels (the quiet movies)\n'
PINMTK_NEW = PINMTK_OLD + r'''    case "$(getprop ro.soc.manufacturer 2>/dev/null)$(getprop ro.hardware 2>/dev/null)" in # dmc4-android-pinmtk
        *[Mm]edia[Tt]ek*|*mt[0-9]*) dmc4_pin_default=1 ;;
        *) dmc4_pin_default=0 ;;
    esac
    if [ -z "${GOW3_THOR_CPUS:-}" ] && [ "${DMC4_PIN:-$dmc4_pin_default}" = 1 ]; then
        dmc4_speed() { cat "$1/cpu_capacity" 2>/dev/null || cat "$1/cpufreq/cpuinfo_max_freq" 2>/dev/null || echo 0; }
        dmc4_max=0 dmc4_all=0
        for dmc4_c in /sys/devices/system/cpu/cpu[0-9]*; do
            dmc4_v=$(dmc4_speed "$dmc4_c"); dmc4_all=$((dmc4_all + 1))
            [ "${dmc4_v:-0}" -gt "$dmc4_max" ] && dmc4_max=$dmc4_v
        done
        dmc4_list= dmc4_n=0
        for dmc4_c in /sys/devices/system/cpu/cpu[0-9]*; do
            dmc4_v=$(dmc4_speed "$dmc4_c")
            if [ $((${dmc4_v:-0} * 2)) -ge "$dmc4_max" ]; then
                dmc4_list=${dmc4_list:+$dmc4_list,}${dmc4_c##*cpu}; dmc4_n=$((dmc4_n + 1))
            fi
        done
        if [ "$dmc4_max" -gt 0 ] && [ "$dmc4_n" -ge 4 ] && [ "$dmc4_n" -lt "$dmc4_all" ]; then
            export GOW3_THOR_CPUS=$dmc4_list
        fi
    fi
    echo "DMC4SE: fast cores ${GOW3_THOR_CPUS:-not pinned} (DMC4_PIN, GOW3_THOR_CPUS in dmc4.env)"
'''


# dmc4-android-fbmax: RenderState's width/height are u16, and PanVK (Mali) reports a 65536 maximum
# framebuffer: the start value became 0, so every pass had a 0x0 size on Mali (log: "Skip shaders: 0x0
# target filled", the Pad 2048x6144). Shadows OFF filled nothing and left the map dark: the whole scene in
# shadow (user, Dimensity 7300, 2026-12-12). The start value stays within u16.
FBMAX_OLD = ('    state.width = instance.GetMaxFramebufferWidth();\n'
             '    state.height = instance.GetMaxFramebufferHeight();\n')
FBMAX_NEW = ('    state.width = std::min<u32>(instance.GetMaxFramebufferWidth(), 16384); // dmc4-android-fbmax: u16\n'
             '    state.height = std::min<u32>(instance.GetMaxFramebufferHeight(), 16384);\n')


# dmc4-android-cutgain: the in-engine cutscenes (Mission 1's opening, 2026-12-12) play one ATRAC9 6-channel
# (5.1) stream on a sampler voice; it reached the output at peak 0.015-0.15 against 0.3-0.5 in gameplay
# (DMC4_NGS2_LOG=1: voice rms 0.005, buffer 0 rms 0.002). DMC4_CUT_GAIN (default 4) for ATRAC9 sampler voices
# with 6 or more channels, as DMC4_PCM_GAIN for the movies.
CUTGAIN_OLD = ('        pcm_gain = g;\n'
               '    }\n'
               '    for (int p = 0; p < NGS2_MAX_PORTS; ++p) {\n')
CUTGAIN_NEW = ('        pcm_gain = g;\n'
               '    } else if (rack_kind(v->rack->id) == 0 && v->format.channels >= 6) { /* dmc4-android-cutgain */\n'
               '        static float g = -1.f;\n'
               '        if (g < 0.f) {\n'
               '            const char *e = getenv("DMC4_CUT_GAIN");\n'
               '            g = e && *e ? (float)atof(e) : 4.f;\n'
               '            printf("Runtime: Ngs2 5.1 ATRAC9 voices (the cutscenes) x%.2f (DMC4_CUT_GAIN)\\n", (double)g);\n'
               '        }\n'
               '        pcm_gain = g;\n'
               '    }\n'
               '    for (int p = 0; p < NGS2_MAX_PORTS; ++p) {\n')


def read(path):
    raw = path.read_bytes()
    return raw.decode('utf-8'), b'\r\n' in raw


def write(path, text, crlf):
    if crlf:
        text = text.replace('\r\n', '\n').replace('\n', '\r\n')
    path.write_bytes(text.encode('utf-8'))


def replace_once(text, old, new, what):
    norm = text.replace('\r\n', '\n')
    if norm.count(old) != 1:
        sys.exit(f'STOP: {what}: anchor found {norm.count(old)}x (expected 1). Run wa_android_patch.py first?')
    return norm.replace(old, new)


# dmc4-android-mali: DMC4SE on Mali (PanVK): a memory barrier after every render pass
# (GOW3_PASS_BARRIER, the Basara fix for blocks from earlier frames while the camera moves) and
# the draw pipeline (GOW3_DRAW_PIPE, faster on Mali). dmc4.env: GOW3_PASS_BARRIER=0, GOW3_DRAW_PIPE_MALI=0. The
# barrier's code is in vk_scheduler.cpp (bsr_android_patch.py, marker bsr-android-passbarrier).
MALI_RB_OLD = ('    echo "DMC4SE: record thread $GOW3_VK_RECORD_THREAD, draw pipe $GOW3_DRAW_PIPE, Ngs2 $GOW3_NGS2, toggles $(cat "$data_root/gow3.toggles")"\n'
               'fi\n')
MALI_RB_NEW = ('    if [ -e /dev/mali0 ]; then # dmc4-android-mali\n'
               '        export GOW3_PASS_BARRIER=${GOW3_PASS_BARRIER:-1} GOW3_DRAW_PIPE=${GOW3_DRAW_PIPE_MALI:-1}\n'
               '        echo "DMC4SE: Mali: barrier after every render pass ($GOW3_PASS_BARRIER), draw pipe $GOW3_DRAW_PIPE"\n'
               '    fi\n' + MALI_RB_OLD)

def main():
    src = ROOT / 'src'
    if not (src / 'runtime_wa.c').exists():
        sys.exit('STOP: run from dmc_android after wa_android_patch.py (src/runtime_wa.c not found)')
    (src / 'runtime_dmc4.c').write_text(RUNTIME_DMC4_C, encoding='utf-8')
    print('src/runtime_dmc4.c: written')

    path = src / 'runtime.c'
    text, crlf = read(path)
    if 'dmc4-android' in text:
        print('src/runtime.c: already patched')
    else:
        text = replace_once(text, DECL_OLD, DECL_NEW, 'runtime.c declaration')
        text = replace_once(text, TAIL_OLD, TAIL_NEW, 'runtime.c resolver chain')
        write(path, text, crlf)
        print('src/runtime.c: patched')

    path = src / 'import_names.inc'
    text, crlf = read(path)
    norm = text.replace('\r\n', '\n')
    missing = [line for line in INC_LINES if line not in norm]
    if missing:
        write(path, norm.rstrip('\n') + '\n' + '\n'.join(missing) + '\n', crlf)
        print(f'src/import_names.inc: {len(missing)} lines added')
    else:
        print('src/import_names.inc: already patched')

    (src / 'runtime_ngs2.c').write_text(RUNTIME_NGS2_C, encoding='utf-8')
    print('src/runtime_ngs2.c: written')
    path = src / 'runtime.c'
    text, crlf = read(path)
    if 'dmc4-android-ngs2' in text:
        print('src/runtime.c (Ngs2): already patched')
    else:
        text = replace_once(text, NGS2_DECL_OLD, NGS2_DECL_NEW, 'runtime.c Ngs2 declaration')
        text = replace_once(text, NGS2_CALL_OLD, NGS2_CALL_NEW, 'runtime.c Ngs2 resolver')
        write(path, text, crlf)
        print('src/runtime.c (Ngs2): patched')
    path = src / 'import_names.inc'
    text, crlf = read(path)
    norm = text.replace('\r\n', '\n')
    missing = [line for line in NGS2_INC_LINES if line not in norm]
    if missing:
        write(path, norm.rstrip('\n') + '\n' + '\n'.join(missing) + '\n', crlf)
        print(f'src/import_names.inc (Ngs2): {len(missing)} lines added')

    path = ROOT / BIONIC
    if path.exists():
        text, crlf = read(path)
        if 'dmc4-android-bionic' in text:
            print(f'{BIONIC}: already patched')
        else:
            text = replace_once(text, BIONIC_SETTING, BIONIC_BLOCK + BIONIC_SETTING, 'run-bionic.sh settings')
            text = replace_once(text, BIONIC_RES_OLD, BIONIC_RES_NEW, 'run-bionic.sh render res')
            write(path, text, crlf)
            print(f'{BIONIC}: patched')

    path = ROOT / BIONIC
    if path.exists():
        text, crlf = read(path)
        if 'dmc4-android-reso' in text:
            print(f'{BIONIC} (resolution): already patched')
        else:
            write(path, replace_once(text, BIONIC_RESO_OLD, BIONIC_RESO_NEW, 'run-bionic.sh resolution'), crlf)
            print(f'{BIONIC} (resolution): patched')

    path = ROOT / BIONIC
    if path.exists():
        text, crlf = read(path)
        if 'dmc4-android-mem' in text:
            print(f'{BIONIC} (memory): already patched')
        else:
            write(path, replace_once(text, BIONIC_RESO_OLD, BIONIC_MEM_NEW, 'run-bionic.sh memory'), crlf)
            print(f'{BIONIC} (memory): patched')

    path = ROOT / BIONIC
    if path.exists():
        text, crlf = read(path)
        if 'dmc4-android-fit' in text:
            print(f'{BIONIC} (fit): already patched')
        else:
            write(path, replace_once(text, BIONIC_RESO_OLD, BIONIC_FIT_NEW, 'run-bionic.sh fit'), crlf)
            print(f'{BIONIC} (fit): patched')

    path = ROOT / BIONIC
    if path.exists():
        text, crlf = read(path)
        if 'dmc4-android-movie:' in text:
            print(f'{BIONIC} (movie): already patched')
        else:
            write(path, replace_once(text, BIONIC_RESO_OLD, BIONIC_MOVIE_NEW, 'run-bionic.sh movie'), crlf)
            print(f'{BIONIC} (movie): patched')

    path = ROOT / GUEST_CALL_H
    if not path.exists() or path.read_text(encoding='utf-8') != GUEST_CALL_SRC:
        path.write_text(GUEST_CALL_SRC, encoding='utf-8')
        print(f'{GUEST_CALL_H}: written')

    for rel, marker, edits in GPU_EDITS:
        path = ROOT / rel
        if not path.exists():
            sys.exit(f'STOP: {rel} not found (run from the dmc_android folder)')
        text, crlf = read(path)
        if marker in text:
            print(f'{rel}: already patched')
            continue
        for old, new in edits:
            norm = text.replace('\r\n', '\n')
            if old.startswith('ALL:'):  # every occurrence (at least one)
                old = old[4:]
                if norm.count(old) < 1:
                    sys.exit(f'STOP: {rel}: anchor not found')
            elif norm.count(old) != 1:
                sys.exit(f'STOP: {rel}: anchor found {norm.count(old)}x (expected 1)')
            text = norm.replace(old, new)
        write(path, text, crlf)
        print(f'{rel}: patched')

    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-mali' in text:
        print(f'{BIONIC} (Mali): already patched')
    else:
        write(path, replace_once(text, MALI_RB_OLD, MALI_RB_NEW, 'run-bionic.sh DMC4 Mali'), crlf)
        print(f'{BIONIC}: patched (DMC4SE on Mali: barrier after every render pass)')

    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-recomp' in text:
        print(f'{BIONIC} (recomp module): already patched')
    else:
        write(path, replace_once(text, DMC4_RECOMP_OLD, DMC4_RECOMP_NEW, 'run-bionic.sh DMC4 recomp'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: the personal APK recomp module)')

    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-mem2' in text:
        print(f'{BIONIC} (texture budget by RAM): already patched')
    else:
        write(path, replace_once(text, DMC4_MEM2_OLD, DMC4_MEM2_NEW, 'run-bionic.sh DMC4 budget by RAM'), crlf)
        print(f'{BIONIC}: patched (DMC4SE texture budget by RAM, as Basara)')

    path = ROOT / GCKEEP_FILE
    text, crlf = read(path)
    if 'dmc4-android-gckeep' in text:
        print(f'{GCKEEP_FILE}: GPU-drawn images kept: already patched')
    else:
        write(path, replace_once(text, GCKEEP_OLD, GCKEEP_NEW, 'texture_cache.cpp gc keep'), crlf)
        print(f'{GCKEEP_FILE}: patched (GOW3_GC_KEEP_GPU: GPU-drawn images not evicted)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-gckeep' in text:
        print(f'{BIONIC} (keep GPU images): already patched')
    else:
        write(path, replace_once(text, GCKEEP_RB_OLD, GCKEEP_RB_NEW, 'run-bionic.sh DMC4 gc keep'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: GOW3_GC_KEEP_GPU=1)')

    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-blitoff' in text:
        print(f'{BIONIC} (Basara copy fix off for DMC4): already patched')
    else:
        found = BLITOFF_RE.findall(text)
        if len(found) != 1:
            sys.exit(f'STOP: {BIONIC}: GOW3_GC_KEEP_GPU line found {len(found)}x')
        write(path, BLITOFF_RE.sub(lambda m: BLITOFF_NEW, text), crlf)
        print(f'{BIONIC}: patched (DMC4SE: Basara copy fix off, keep GPU images off by default)')

    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-shadows' in text:
        print(f'{BIONIC} (Shadows switch): already patched')
    else:
        write(path, replace_once(text, SHADOWS_OLD, SHADOWS_NEW, 'run-bionic.sh DMC4 shadows'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: Shadows OFF leaves out the shadow-map casters)')

    path = ROOT / BIONIC
    text, crlf = read(path)
    if any(m in text for m in ('dmc4-android-shadows2', 'dmc4-android-shadows3', 'dmc4-android-shadowfill')):
        print(f'{BIONIC} (Shadows OFF: scenery too): already patched (or replaced)')
    else:
        write(path, replace_once(text, SHADOWS2_OLD, SHADOWS2_NEW, 'run-bionic.sh DMC4 shadows2'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: Shadows OFF leaves out the scenery casters too)')

    path = ROOT / BIONIC
    text, crlf = read(path)
    if any(m in text for m in ('dmc4-android-shadows3', 'dmc4-android-shadowfill')):
        print(f'{BIONIC} (Shadows OFF: characters only): already patched (or replaced)')
    else:
        if len(SHADOWS3_RE.findall(text)) != 1:
            sys.exit(f'STOP: {BIONIC}: DMC4 shadow shader list not found once')
        write(path, SHADOWS3_RE.sub(lambda m: SHADOWS3_NEW, text), crlf)
        print(f'{BIONIC}: patched (DMC4SE: Shadows OFF leaves out the characters\' shadows only)')

    path = ROOT / FILL_FILE
    text, crlf = read(path)
    if 'dmc4-android-shadowfill' in text:
        print(f'{FILL_FILE}: skipped draws fill their target: already patched')
    else:
        write(path, replace_once(text, FILL_OLD, FILL_NEW, 'vk_rasterizer.cpp shadow fill'), crlf)
        print(f'{FILL_FILE}: patched (GOW3_SKIP_FILL_SHADERS: skipped draws fill their target once a frame)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-shadowfill' in text:
        print(f'{BIONIC} (Shadows OFF: map filled): already patched')
    else:
        if len(FILLRB_RE.findall(text)) != 1:
            sys.exit(f'STOP: {BIONIC}: DMC4 shadows3 line not found once')
        write(path, FILLRB_RE.sub(lambda m: FILLRB_NEW, text), crlf)
        print(f'{BIONIC}: patched (DMC4SE: Shadows OFF leaves out every caster and fills the map)')

    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-easy' in text:
        print(f'{BIONIC} (DMC4 sync shaders, 2560 MiB): already patched')
    else:
        text = replace_once(text, EASY_OLD, EASY_NEW, 'run-bionic.sh DMC4 2560 MiB')
        write(path, replace_once(text, EASY2_OLD, EASY2_NEW, 'run-bionic.sh DMC4 sync shaders'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: shaders before their draws, 2560 MiB on 7-10 GB phones)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-barrier' in text:
        print(f'{BIONIC} (DMC4 barrier after every render pass): already patched')
    else:
        write(path, replace_once(text, BARRIER_OLD, BARRIER_NEW, 'run-bionic.sh DMC4 barrier'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: memory barrier after every render pass on every GPU)')
    path = ROOT / AVPLAYER_FILE
    text, crlf = read(path)
    if 'dmc4-android-movieuv' in text:
        print(f'{AVPLAYER_FILE} (movie clock): already patched')
    else:
        text = replace_once(text, MOVIEUV_AV_OLD, MOVIEUV_AV_NEW, 'avplayer_source.cpp movie clock')
        write(path, replace_once(text, MOVIEUV_AV2_OLD, MOVIEUV_AV2_NEW, 'avplayer_source.cpp movie clock 2'), crlf)
        print(f'{AVPLAYER_FILE}: patched (when movie frames are scaled)')
    path = ROOT / FILL_FILE
    text, crlf = read(path)
    if 'dmc4-android-movieuv' in text:
        print(f'{FILL_FILE} (movie coordinates): already patched')
    else:
        text = replace_once(text, MOVIEUV_RAST_OLD, MOVIEUV_RAST_NEW, 'vk_rasterizer.cpp movie coordinates')
        write(path, replace_once(text, MOVIEUV_CALL_OLD, MOVIEUV_CALL_NEW, 'vk_rasterizer.cpp movie call'), crlf)
        print(f'{FILL_FILE}: patched (DMC4SE: movie draws sample their whole frame)')
    path = ROOT / FILL_FILE
    text, crlf = read(path)
    if 'dmc4-android-movieuv2' in text:
        print(f'{FILL_FILE} (movie constants): already patched')
    else:
        if len(MOVIEUV2_RE.findall(text)) != 1:
            sys.exit(f'STOP: {FILL_FILE}: DMC4 movie coordinates function not found once')
        write(path, MOVIEUV2_RE.sub(lambda m: MOVIEUV2_NEW, text), crlf)
        print(f'{FILL_FILE}: patched (DMC4SE: movie constants set for the back buffer)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-moviegain2' in text:
        print(f'{BIONIC} (DMC4 movie sound gain 4): already patched')
    else:
        write(path, replace_once(text, MOVIEGAIN2_OLD, MOVIEGAIN2_NEW, 'run-bionic.sh DMC4 movie gain'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: movie sound gain 4)')
    path = ROOT / TRANSLATE_FILE
    text, crlf = read(path)
    if 'dmc4-android-movielit' in text:
        print(f'{TRANSLATE_FILE} (movie literals): already patched')
    else:
        text = replace_once(text, LIT_HELPER_OLD, LIT_HELPER_NEW, 'translate.cpp movie literal helper')
        n = text.count(LIT_USE_OLD)
        if n < 3:
            sys.exit(f'STOP: {TRANSLATE_FILE}: literal operands found {n}x (expected 4)')
        write(path, text.replace(LIT_USE_OLD, LIT_USE_NEW), crlf)
        print(f'{TRANSLATE_FILE}: patched (DMC4SE: movie literals for the back buffer, {n} places)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-cacheres' in text:
        print(f'{BIONIC} (DMC4 shader cache by resolution): already patched')
    else:
        text = replace_once(text, CACHERES_OLD, CACHERES_NEW, 'run-bionic.sh DMC4 cache by resolution')
        write(path, replace_once(text, LVLRB_OLD, LVLRB_NEW, 'run-bionic.sh DMC4 audio levels'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: shader cache cleared on resolution change, audio levels)')
    path = ROOT / AUDIO_FILE
    text, crlf = read(path)
    if 'dmc4-android-levels' in text:
        print(f'{AUDIO_FILE} (levels): already patched')
    else:
        text = replace_once(text, LVL1_OLD, LVL1_NEW, 'runtime_audio.c levels 1')
        text = replace_once(text, LVL2_OLD, LVL2_NEW, 'runtime_audio.c levels 2')
        write(path, replace_once(text, LVL3_OLD, LVL3_NEW, 'runtime_audio.c levels 3'), crlf)
        print(f'{AUDIO_FILE}: patched (GOW3_AUDIO_LEVELS: port peaks and volumes)')
    path = ROOT / NGS2_FILE
    text, crlf = read(path)
    if 'dmc4-android-pcmgain' in text:
        print(f'{NGS2_FILE} (PCM voice gain): already patched')
    else:
        text = replace_once(text, PCM_OLD, PCM_NEW, 'runtime_ngs2.c PCM gain')
        write(path, replace_once(text, PCM2_OLD, PCM2_NEW, 'runtime_ngs2.c PCM gain 2'), crlf)
        print(f'{NGS2_FILE}: patched (DMC4SE: movies\' sound x DMC4_PCM_GAIN)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-pcmgain' in text:
        print(f'{BIONIC} (DMC4 port 1 gain 2): already patched')
    else:
        write(path, replace_once(text, MOVIEGAIN3_OLD, MOVIEGAIN3_NEW, 'run-bionic.sh DMC4 port 1 gain'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: port 1 gain back to 2)')
    path = ROOT / FILL_FILE
    text, crlf = read(path)
    if 'dmc4-android-moviesprite' in text:
        print(f'{FILL_FILE} (movie sprite): already patched')
    else:
        text = replace_once(text, UVOFF_OLD, UVOFF_NEW, 'vk_rasterizer.cpp movie constants off')
        text = replace_once(text, SPRITE_HELPER_OLD, SPRITE_HELPER_NEW, 'vk_rasterizer.cpp movie sprite')
        n = text.count(SPRITE_USE_OLD)
        if n != 2:
            sys.exit(f'STOP: {FILL_FILE}: 2D projection line found {n}x (expected 2)')
        write(path, text.replace(SPRITE_USE_OLD, SPRITE_USE_NEW), crlf)
        print(f'{FILL_FILE}: patched (DMC4SE: the movie sprite scaled into the back buffer)')
    path = ROOT / TRANSLATE_FILE
    text, crlf = read(path)
    if 'dmc4-android-moviesprite' in text:
        print(f'{TRANSLATE_FILE} (movie literals off): already patched')
    else:
        write(path, replace_once(text, LITOFF_OLD, LITOFF_NEW, 'translate.cpp movie literals off'), crlf)
        print(f'{TRANSLATE_FILE}: patched (movie literals off by default)')
    path = ROOT / FILL_FILE
    text, crlf = read(path)
    if 'dmc4-android-spriteuv' in text:
        print(f'{FILL_FILE} (movie sprite coordinates): already patched')
    else:
        n = text.count(SPRITEUV_SCALE_OLD)
        if n != 2:
            sys.exit(f'STOP: {FILL_FILE}: movie sprite scale found {n}x (expected 2)')
        text = text.replace(SPRITEUV_SCALE_OLD, SPRITEUV_SCALE_NEW)
        text = replace_once(text, SPRITEUV_FN_OLD, SPRITEUV_FN_NEW, 'vk_rasterizer.cpp movie sprite coordinates')
        write(path, replace_once(text, SPRITEUV_CALL_OLD, SPRITEUV_CALL_NEW, 'vk_rasterizer.cpp movie sprite call'), crlf)
        print(f'{FILL_FILE}: patched (DMC4SE: the movie sprite samples its whole target)')
    path = ROOT / TEXCACHE_FILE
    text, crlf = read(path)
    if 'dmc4-android-imagewatch' in text:
        print(f'{TEXCACHE_FILE} (image watch): already patched')
    else:
        text = replace_once(text, WATCH_NEW_OLD, WATCH_NEW_NEW, 'texture_cache.cpp image watch 1')
        write(path, replace_once(text, WATCH_LOG_OLD, WATCH_LOG_NEW, 'texture_cache.cpp image watch 2'), crlf)
        print(f'{TEXCACHE_FILE}: patched (GOW3_IMAGE_WATCH: image lookups logged)')
    path = ROOT / FILL_FILE
    text, crlf = read(path)
    if 'dmc4-android-uvmul' in text:
        print(f'{FILL_FILE} (movie sprite coordinates x1920/W): already patched')
    else:
        text = replace_once(text, UVMUL_FN_OLD, UVMUL_FN_NEW, 'vk_rasterizer.cpp movie sprite uv mul')
        write(path, replace_once(text, UVMUL_CALL_OLD, UVMUL_CALL_NEW, 'vk_rasterizer.cpp movie sprite uv mul call'), crlf)
        print(f'{FILL_FILE}: patched (DMC4SE: movie sprite coordinates x1920/W)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-moviefix' in text:
        print(f'{BIONIC} (DMC4 movie target below 540p): already patched')
    else:
        write(path, replace_once(text, MOVIEFIX_OLD, MOVIEFIX_NEW, 'run-bionic.sh DMC4 moviefix'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: 480p/360p movie frames 1920x1080)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-moviefix2' in text:
        print(f'{BIONIC} (DMC4 480p/360p sprite factor): already patched')
    else:
        write(path, replace_once(text, MOVIEFIX2_OLD, MOVIEFIX2_NEW, 'run-bionic.sh DMC4 moviefix2'), crlf)
        print(f'{BIONIC}: patched (DMC4SE: 480p/360p sprite coordinates x1920/W)')
    path = ROOT / AVPLAYER_FILE
    text, crlf = read(path)
    if 'dmc4-android-movieclock' in text:
        print(f'{AVPLAYER_FILE} (movie clock every frame): already patched')
    else:
        write(path, replace_once(text, MOVIECLOCK_OLD, MOVIECLOCK_NEW, 'avplayer_source.cpp movie clock every frame'), crlf)
        print(f'{AVPLAYER_FILE}: patched (movie clock on every frame)')
    path = ROOT / PROBE_FILE
    text, crlf = read(path)
    if 'dmc4-android-cheats' in text:
        print(f'{PROBE_FILE} (DMC4 cheats): already patched')
    else:
        text = replace_once(text, DMC4CHEATS_FN_OLD, DMC4CHEATS_FN_NEW, 'probe.c DMC4 cheats')
        write(path, replace_once(text, DMC4CHEATS_CALL_OLD, DMC4CHEATS_CALL_NEW, 'probe.c DMC4 cheats call'), crlf)
        print(f'{PROBE_FILE}: patched (DMC4SE cheats)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-cheats' in text:
        print(f'{BIONIC} (DMC4 cheats): already patched')
    else:
        write(path, replace_once(text, DMC4CHEATSRB_OLD, DMC4CHEATSRB_NEW, 'run-bionic.sh DMC4 cheats'), crlf)
        print(f'{BIONIC}: patched (DMC4SE cheats on by dmc.ini dmc4_cheats)')
    path = ROOT / SCHED_FILE
    text, crlf = read(path)
    if 'dmc4-android-lightbarrier' in text:
        print(f'{SCHED_FILE} (light pass barrier): already patched')
    else:
        text = replace_once(text, LIGHTBAR_OLD1, LIGHTBAR_NEW1, 'vk_scheduler.cpp light barrier 1')
        write(path, replace_once(text, LIGHTBAR_OLD2, LIGHTBAR_NEW2, 'vk_scheduler.cpp light barrier 2'), crlf)
        print(f'{SCHED_FILE}: patched (GOW3_PASS_BARRIER=2: a lighter pass barrier)')
    path = ROOT / BIONIC
    text, crlf = read(path)
    if 'dmc4-android-pinmtk' in text:
        print(f'{BIONIC} (DMC4 fast cores on MediaTek): already patched')
    else:
        write(path, replace_once(text, PINMTK_OLD, PINMTK_NEW, 'run-bionic.sh DMC4 fast cores'), crlf)
        print(f'{BIONIC}: patched (DMC4SE on the fast cores on MediaTek)')
    path = ROOT / FILL_FILE
    text, crlf = read(path)
    if 'dmc4-android-fbmax' in text:
        print(f'{FILL_FILE} (render size on Mali): already patched')
    else:
        write(path, replace_once(text, FBMAX_OLD, FBMAX_NEW, 'vk_rasterizer.cpp max framebuffer'), crlf)
        print(f'{FILL_FILE}: patched (render size within u16: Mali passes were 0x0)')
    path = ROOT / NGS2_FILE
    text, crlf = read(path)
    if 'dmc4-android-cutgain' in text:
        print(f'{NGS2_FILE} (cutscene 5.1 gain): already patched')
    else:
        write(path, replace_once(text, CUTGAIN_OLD, CUTGAIN_NEW, 'runtime_ngs2.c cutscene gain'), crlf)
        print(f'{NGS2_FILE}: patched (DMC4_CUT_GAIN: the in-engine cutscenes louder)')
    sched = ROOT / 'gpu/shadps4/video_core/renderer_vulkan/vk_scheduler.cpp'
    if 'bsr-android-passbarrier' not in sched.read_text(encoding='utf-8', errors='replace'):
        print('WARNING: vk_scheduler.cpp has no GOW3_PASS_BARRIER yet: build Basara once '
              '(bash bsr_android_apk.sh) so the Mali barrier is in the runtime')


if __name__ == '__main__':
    main()
