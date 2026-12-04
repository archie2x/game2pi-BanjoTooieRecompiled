# Banjo-Tooie: Banjo-Tooie: Recompiled, a native ARM64 port of the N64 game
# (static recompilation, not emulated). Run by game2pi-launcher from inside
# this folder.
#
#   BanjoTooieRecompiled  the game, built by game2pi-BanjoTooieRecompiled
#   assets/               its menus, fonts and icons
#   original/             the US ROM; the game reads its data from it at run time
#
# Settings, saves and mods go to $SAVES (APP_FOLDER_PATH). The game looks for
# its validated copy of the ROM there as bt.n64.us.1.0.z64: a link to original/.
# The game asks before quitting, so one press of Star is enough.
export APP_FOLDER_PATH="$SAVES"
ln -sfn "$PWD/original/Banjo-Tooie (USA).z64" "$SAVES/bt.n64.us.1.0.z64"
exec game2pi-quit-on-star 1 ./BanjoTooieRecompiled
