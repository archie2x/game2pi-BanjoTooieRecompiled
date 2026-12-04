# game2pi-BanjoTooieRecompiled

Builds Banjo-Tooie for game2pi, a Raspberry Pi 5 (8 GB, Raspberry Pi OS,
arm64, AMD GPU over PCIe, Vulkan) running Pegasus. The game is
Vidanox/BanjoTooieRecompiled, an N64: Recompiled port (the game's code
statically recompiled to C, rendered by RT64). It reads the US ROM at run
time. Nothing is emulated.

## State (2026-12-04)

- `source/` is a submodule pointing to archie2x-upstream/BanjoTooieRecompiled,
  branch game2pi: upstream main (v1.0.1) plus build/host-dxc, which lets a
  cross build use a shader compiler that runs on the build machine. Not
  proposed upstream.
- The game was played under the old ES-DE session (build from 2026-11-22).
  This layout's build and install are new.

## Build and install

- `make build` cross-builds source/ (the project must be clean; its submodules
  are patched by the build, as upstream's setup does) with Homebrew Clang
  against the sysroot from GAME2PI_TOOLCHAIN in ~/.config/game2pi/local.mk.
  No ROM needed. Output: build/stage.
- `make install` copies the stage, the launcher (as `Banjo-Tooie.game`) and
  TODO.md to `/srv/GAMES/Banjo-Tooie.game` on PI_HOST. On the first install it
  copies the ROM from /srv/ROMs/orig/n64 into original/. The previous
  executable is kept as BanjoTooieRecompiled.previous. Saves are untouched.
- `make install` also installs the Pegasus entry (titles/banjo-tooie/pegasus.txt
  and pegasus-manual.txt) over ssh as the game2pi user. Pegasus's art was
  copied once from the ES-DE scrape; art of our own in titles/banjo-tooie/art/
  (Pegasus names: boxFront.png, logo.png, ...) replaces it. Restart Pegasus to
  see changes.
- The launcher sets APP_FOLDER_PATH=$SAVES (settings, saves, mods) and links
  the ROM there as bt.n64.us.1.0.z64, the name the game looks for.
- build/old-gamepi/ has gamepi's earlier scripts, patches and build output.
  Reference only.

## Rules

- No patches of our own. Source changes are commits on a topic branch of the
  fork, merged into game2pi. (Upstream's patches/*.patch are upstream's way of
  changing its submodules; a topic branch may change them.)
- No sudo in scripts.
- I test a build before fixes for it are pushed.
- No private information in the repo.
- Commit messages: plain English, short, no Co-Authored-By lines.
- History goes in NOTES.md, newest last.
