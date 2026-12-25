#!/bin/bash
# rebuild, then the word check and the eight viewer tests side by side
cd "$(dirname "$0")/.."; o=$(mktemp -d); python3 tools/rebuild.py -q > $o/rebuild 2>&1 || { tail -20 $o/rebuild; exit 1; }
python3 tools/finances.py; tail -8 $o/rebuild; (python3 tools/verify.py > $o/verify 2>&1; echo "verify exit $?" >> $o/verify) &
for t in a l b d c r o m; do (node tools/test_viewer.js $t > $o/$t 2>&1; echo "test $t exit $?: $(tail -1 $o/$t)" >> $o/$t.r) & done; wait
node tools/story_pages.js --check; cat $o/verify $o/*.r; rm -r "$o"
