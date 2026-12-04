# Notes

History, newest last. The first section was moved from gamepi's docs/notes.md;
paths in it (scripts/, patches/, build/) are gamepi's and now live under
build/old-gamepi/. Notes about all the ES-DE-era ports together (installing,
ROM links, quit button) stay in gamepi.

## Cross-build, 2026-11-22

Banjo-Tooie: Vidanox/BanjoTooieRecompiled v1.0.1 (9e58525) ships x86-64 only.
Its recompiled game code is committed, so no ROM is needed to build.
scripts/build-banjo-tooie.py cross-builds it with the existing Clang
toolchain. Upstream's own three dependency patches are applied with git (the
harness declined to run upstream's setup script, which does the same). Two
cross-compilation obstacles: the bundled DXC shader compiler is selected for
the target, so patches/banjo-tooie/*.patch add a HOST_DXC override pointing at
the bundled macOS DXC; and rt64's file_to_c is built for the target, so the
script builds it for the Mac and passes a CMAKE_CROSSCOMPILING_EMULATOR
wrapper that runs the Mac build. Result: build/banjo-tooie/stage, executable
SHA256 f74c3fd5bc3e7dc9e372c22d41178251ceb244b4bbabd6e946198a64b9c14501,
needing FreeType, SDL2, libatomic and libdbus. In the pinned 4 KB Docker image
all libraries resolved and it ran to "NFD_Init failed", which is the missing
D-Bus session there. Its ROM picker uses xdg-desktop-portal; the Cage session
has no portal service, so selecting the ROM on the Pi may need a portal
backend or a pre-written configuration. The runtime queries getpagesize().

Later that week: installed per user under ~/.local/share/gamepi/banjo-tooie,
ROM linked as ~/.config/BanjoTooieRecompiled/bt.n64.us.1.0.z64, and played.

## Moved to the game2pi layout, 2026-12-04

Upstream is still v1.0.1 (9e58525); it publishes x86-64 Linux, Windows and a
Flatpak, and is not on Flathub. Fork archie2x-upstream/BanjoTooieRecompiled:
- main = upstream main.
- build/host-dxc (c56eafe): the HOST_DXC override, in CMakeLists.txt and, for
  rt64, appended to upstream's own patches/rt64.patch (upstream changes its
  submodules through those patch files).
- game2pi (020356e) = main + merge of build/host-dxc.

The game takes its config folder from APP_FOLDER_PATH, so the launcher sets it
to $SAVES and links the ROM there as bt.n64.us.1.0.z64. The old
~/.config/BanjoTooieRecompiled (save, settings, empty mods) was copied to
~/.local/share/game2pi/Banjo-Tooie once; the old one is untouched. Its art was
copied into Pegasus once from the ES-DE scrape (n64, "Banjo-Tooie (U) [!]").
