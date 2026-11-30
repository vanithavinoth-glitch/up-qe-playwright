#!/bin/bash
# Assemble src/*.body into .mmd files with shared styling
cd "$(dirname "$0")"
for b in src/*.body; do
  n=$(basename "$b" .body)
  [ "$n" = dispatch ] && n=dispatch-dr-event-ecobee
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
done
