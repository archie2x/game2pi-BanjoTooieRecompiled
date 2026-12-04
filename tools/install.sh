#!/bin/sh
# install.sh: copy build/stage and the title files into the title folder on the
# Pi. Saves are not touched. The previous executable is kept as
# BanjoTooieRecompiled.previous. On the first install the ROM is copied into
# original/ from /srv/ROMs/orig/n64 (checked against the US release's SHA-1).
# Also installs the Pegasus entry (titles/banjo-tooie/pegasus*.txt) and any
# art of our own (titles/banjo-tooie/art/).
# Settings from ~/.config/game2pi/local.mk (or $GAME2PI_CONFIG): PI_HOST.
set -eu
cd "$(dirname "$0")/.."
cfg=${GAME2PI_CONFIG:-$HOME/.config/game2pi/local.mk}
[ -f "$cfg" ] && . "$cfg"
host=${PI_HOST:-game2pi}
dest="/srv/GAMES/Banjo-Tooie.game"
rom="/srv/ROMs/orig/n64/Banjo-Tooie (USA).z64"
sha1=af1a89e12b638b8d82cc4c085c8e01d4cba03fb3
title=titles/banjo-tooie
[ -f build/stage/BanjoTooieRecompiled ] || { echo "install.sh: nothing staged; run make build" >&2; exit 1; }
if ssh "$host" pgrep -x BanjoTooieRecom >/dev/null; then
    echo "install.sh: the game is running on $host; quit it first" >&2; exit 1
fi
ssh "$host" "set -e; mkdir -p '$dest/original'; cd '$dest'
    [ ! -f BanjoTooieRecompiled ] || cp -p BanjoTooieRecompiled BanjoTooieRecompiled.previous
    if [ ! -f 'original/Banjo-Tooie (USA).z64' ]; then
        [ \"\$(sha1sum '$rom' | cut -d' ' -f1)\" = $sha1 ] ||
            { echo 'install.sh: $rom is missing or not the US release' >&2; exit 1; }
        cp '$rom' original/
    fi"
# -s keeps the spaces in the remote path. assets/ is complete in the stage, so
# --delete only drops files the new build no longer has.
rsync -s -rlt --delete --chmod=Dg+s,ug+rwx,o+rx,Fug+rw,o+r build/stage/assets "$host:$dest/"
rsync -s -lt --chmod=ug+rwx,o+rx build/stage/BanjoTooieRecompiled "$host:$dest/"
rsync -s -lt --chmod=ug+rw,o+r build/stage/SOURCE.txt "$title/TODO.md" "$host:$dest/"
rsync -s -lt --chmod=ug+rw,o+r "$title/launch.sh" "$host:$dest/Banjo-Tooie.game"
ssh "$host" "cd '$dest' && sha256sum BanjoTooieRecompiled | cut -c1-8 && tail -1 SOURCE.txt"

# Pegasus (the game2pi account's Flatpak, written over ssh as game2pi): the
# entry and the manual's entry. Its art was copied from ES-DE once, when the
# title moved to game2pi; art of our own in $title/art/ (named as Pegasus
# names it: boxFront.png, logo.png, ...) replaces it.
meta=.var/app/org.pegasus_frontend.Pegasus/config/pegasus-frontend/metafiles
rsync -s -t --chmod=u=rw,go=r "$title/pegasus.txt" "game2pi@$host:$meta/Banjo-Tooie.metadata.pegasus.txt"
rsync -s -t --chmod=u=rw,go=r "$title/pegasus-manual.txt" "game2pi@$host:$meta/Banjo-Tooie manual.metadata.pegasus.txt"
if [ -d "$title/art" ]; then
    rsync -s -rt --chmod=Du=rwx,go=rx,Fu=rw,go=r "$title/art/" "game2pi@$host:$meta/media/Banjo-Tooie/"
fi
echo "Pegasus: restart it to pick up changes"
