#!/bin/sh
# Draws every .svg here as a transparent PNG into ../../icons, with Microsoft Edge.
cd "$(dirname "$0")" || exit 1
edge="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
for svg in *.svg; do
	name=${svg%.svg}; high=512; [ "$name" = xmas_bells ] && high=256
	printf '<body style="margin:0"><img src="%s" style="display:block;width:512px;height:%spx">' "$svg" "$high" > "$name.html"
	"$edge" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$(cygpath -w "${TMP:-/tmp}/ui-icons-edge")" --default-background-color=00000000 --window-size=512,$high --screenshot="$(cygpath -w "$PWD/../../icons/$name.png")" "$(cygpath -m "$PWD/$name.html" | sed 's|^|file:///|')" >/dev/null 2>&1
	rm "$name.html"
done
