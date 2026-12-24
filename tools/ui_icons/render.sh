#!/bin/sh
# Draws every .svg here as a transparent PNG into ../../icons, with Microsoft Edge.
cd "$(dirname "$0")" || exit 1
edge="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
for svg in *.svg; do
	name=${svg%.svg}; wide=512 high=512
	case $name in xmas_bells) high=256 ;; find_blast*) wide=1024 high=1024 ;; find_bat) wide=1024 high=220 ;; find_shell) wide=480 high=320 ;; find_flecks_*) wide=680 high=160 ;; find_ball) wide=256 high=256 ;; lucky_wheel) wide=1024 high=1024 ;; snow_sheet) wide=1024 high=720 ;; esac
	printf '<body style="margin:0"><img src="%s" style="display:block;width:%spx;height:%spx">' "$svg" "$wide" "$high" > "$name.html"
	"$edge" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$(cygpath -w "${TMP:-/tmp}/ui-icons-edge")" --default-background-color=00000000 --window-size=$wide,$high --screenshot="$(cygpath -w "$PWD/../../icons/$name.png")" "$(cygpath -m "$PWD/$name.html" | sed 's|^|file:///|')" >/dev/null 2>&1
	rm "$name.html"
done
