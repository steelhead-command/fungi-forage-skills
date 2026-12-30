#!/bin/zsh
# The console scan (W98): the game's own error and fault lines, and a count per message.
#   <compact `log show` output> | zsh console-scan.zsh <out folder>
# Writes <out>/console-errors.log (kept lines, at most 20,000) and <out>/console-counts.txt
# ("count<TAB>[subsystem:category] message", most common first; numbers and addresses read as N).
# Why: XCTest runs inside the game's process, so a process filter alone keeps the test runner's
# lines, and a word filter matched "fault" in their category "Default" (run 2: 2,519 of 3,000 lines).
# So: only type E (error) or F (fault), and never a com.apple.dt.* subsystem (xctest, automationmode).
OUT=${1:?out folder}
awk '$3 == "E" || $3 == "F"' | grep -v '\[com\.apple\.dt\.' | head -20000 > "$OUT/console-errors.log"
sed -E 's/^[^ ]+ [^ ]+ [EF] +[^ ]+ //; s/0x[0-9a-fA-F]+/N/g; s/[0-9]+/N/g' "$OUT/console-errors.log" \
  | sort | uniq -c | sort -rn | awk '{c=$1; sub(/^ *[0-9]+ /, ""); print c "\t" $0}' > "$OUT/console-counts.txt"
