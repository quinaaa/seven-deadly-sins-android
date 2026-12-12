## The Seven Deadly Sins: Knights of Britannia on Android, v0.3.0

Update of the port of your own PS4 dump (CUSA08054 v01.03, a Unity game).

**No game files are included.** Use your own legally dumped copy of the game. The port never connects to official servers.

### What's new

**Cheats (new Cheat tab)**
- Infinite Health, Infinite Magic and 1 Hit Kill, each with an ON/OFF switch.
- Switch them in the launcher's **Cheat** tab or in the in-game menu (**Cheat** tab). Changes apply right away, also while playing.
- The cheats that are on are shown in the top-right corner of the game screen.
- 1 Hit Kill also makes a duel opponent's attacks hit hard, so use it with Infinite Health.
- Single player, offline only.

**Shadows (Patch tab)**
- Four levels: OFF (fastest, the default), LOW, MEDIUM, HIGH (the game's own).

**Resolution**
- New 480p and 360p resolution patches, for weaker phones.

**Launcher and settings**
- Settings work the same way as in the Devil May Cry 4 SE and Sengoku Basara 4 ports.
- The texture budget and texture size are picked by the phone's RAM.

### Mali phones (MediaTek, Google Tensor, Exynos with Mali), experimental
- Use the PanVK faux123 driver (Settings → Driver). The phone's own Mali driver cannot run the game.
- Low frame rate for now: the game is limited by the CPU (Unity under the x86 translator).

### Requirements
- Adreno (Snapdragon): a Vulkan 1.3 driver, Turnip recommended.
- Mali: a PanVK driver (experimental, low FPS for now).
- 8 GB RAM or more recommended.

### Install
1. Download the APK below and install it over the previous version (your settings and saves are kept).
2. Open the launcher, set Game folder to your CUSA08054 folder, pick a resolution and a GPU driver, press Launch.

### Support
If this port helps you, you can support my work. Donations are for my time on the open-source launcher and runtime patches; they don't buy the game, any game files or any feature.

- Saweria (QRIS, GoPay, OVO, DANA; for Indonesia): https://saweria.co/quinaport
- PayPal: https://paypal.me/anisadanial
- USDT on Solana (SPL, send on the Solana network only): `9xAs88mShwMJ1WykfyN7Yyma8Q9ryK9zcvJe9C8ewpks`

### Community
Telegram: https://t.me/+6hcocLiKroc0OWFl

---
Based on gow3_android by zFitness (GPL-2.0-or-later): https://github.com/zFitness/gow3_android. Mali fix from the Sengoku Basara 4 port (with fixes from B4S-Android, krixsan and Razz, GPL-2.0-or-later); the cheat switches after the Sengoku Basara 4 and Devil May Cry 4 SE ports. Mesa (Turnip, PanVK), FEX-Emu, shadPS4; PanVK Android builds by faux123 and JimVulkan.
