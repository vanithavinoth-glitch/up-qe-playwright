#!/bin/bash
# Assemble src/*.body into .mmd files with shared styling, then render PNGs (run gen.py first to refresh the bodies).
cd "$(dirname "$0")"
for b in src/*.body; do
  n=$(basename "$b" .body)
  title=$(head -1 "$b")
  {
    echo '---'
    echo "title: \"$title\""
    echo '---'
    echo '%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial","fontSize":"15px","lineColor":"#64748b"},"flowchart":{"htmlLabels":true,"curve":"basis","wrappingWidth":380,"nodeSpacing":35,"rankSpacing":50}}}%%'
    echo 'flowchart TD'
    tail -n +2 "$b"
    cat src/styles.txt
  } > "$n.mmd"
  if [ "$1" = "--render" ]; then npx -y @mermaid-js/mermaid-cli -i "$n.mmd" -o "$n.png" -p src/puppeteer.json -b white -s 2 2>&1 | grep -iE "error|fail"; fi
done
