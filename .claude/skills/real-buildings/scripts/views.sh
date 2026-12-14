#!/bin/bash
# Copies the newest screen views of this Claude session to a short temporary folder, because Windows programs cannot open the very long original paths.
# Views stay outside the project: no Google picture is ever saved in it. usage: views.sh <temp folder> [how many, default 4]; prints the copies, newest last
mkdir -p "$1"; find "$HOME/.claude/projects" -path '*tool-results*' -name '*Claude_Browser-blob-*' -size +30k -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -${2:-4} | cut -d' ' -f2- | while IFS= read -r f; do b="${f##*blob-}"; cp -n "$f" "$1/$b" 2>/dev/null; echo "$1/$b"; done
