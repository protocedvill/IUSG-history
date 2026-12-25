#!/bin/bash
# Put the current rebuild and the working tools on main as one commit; the old main is kept as branch previous-main-N.
# usage: tools/publish_main.sh MESSAGE_FILE
set -e; cd "$(dirname "$0")/.."; [ "$(git branch --show-current)" = main ]; m=$(realpath "$1"); k=$(mktemp -d)
n=1; while git rev-parse -q --verify refs/heads/previous-main$([ $n -gt 1 ] && echo -$n) >/dev/null; do n=$((n+1)); done
cp -r tools viewer data README.md CONTRIBUTING.md LICENSE LICENSE-CONTENT.md docs COVERAGE.md .gitignore index.html stories records laws 404.html favicon.ico robots.txt sitemap.xml CNAME .nojekyll "$k"/; git branch previous-main$([ $n -gt 1 ] && echo -$n) main
git reset -q --hard rebuild; rm -rf tools viewer data; cp -r "$k"/. .; rm -rf tools/__pycache__; git add -A
git -c user.name='IUSG-history rebuild' -c user.email='rebuild@iusg-history.invalid' commit -q -F "$m"
git diff --quiet rebuild HEAD -- constitution bylaws bills cases; git log --oneline -1; git status --short | wc -l; rm -r "$k"
