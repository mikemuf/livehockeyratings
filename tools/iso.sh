#!/bin/bash
# tools/iso.sh : make a scratch copy for isolated tests and PROVE we are in it before anything runs.
# ENFORCED Dec 4 2026 8:05 PM: a test meant for a scratch copy ran in the working repo (the copy step failed and the next commands ran where they stood).
# Use:  source tools/iso.sh   (then run the test commands; they are in /tmp/iso)   Never chain a test after `cd` with && in one line.
set -e
SRC=/home/claude/livehockeyratings
rm -rf /tmp/iso; mkdir /tmp/iso; cp -a "$SRC/build" "$SRC/tools" "$SRC/data" /tmp/iso/
cd /tmp/iso
[ "$(pwd)" = "/tmp/iso" ] || { echo "*** NOT IN /tmp/iso: STOP"; exit 1; }
echo "isolated copy ready in $(pwd)"
set +e
