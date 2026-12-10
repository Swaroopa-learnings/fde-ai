#!/usr/bin/env bash
# Usage:
#   ./scripts/new-topic.sh "Topic Title" [YYYY-MM-DD]   create a new topic (+ daily log, index row)
#   ./scripts/new-topic.sh --sync                       add any new template sections to existing topics
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TPL="$ROOT/topics/_template"

if [[ "${1:-}" == "--sync" ]]; then
  for dir in "$ROOT"/topics/[0-9]*/; do
    for f in "$TPL"/*.md; do
      name="$(basename "$f")"
      [[ "$name" == "README.md" ]] && continue
      if [[ ! -e "$dir$name" ]]; then
        title="$(head -1 "$dir/README.md" | sed -e 's/^# //' -e 's/[&|\\/]/\\&/g')"
        sed "s|{{TOPIC_TITLE}}|$title|g" "$f" > "$dir$name"
        echo "added $name → $(basename "$dir")"
      fi
    done
  done
  exit 0
fi

TITLE="${1:?Usage: new-topic.sh \"Topic Title\" [YYYY-MM-DD]}"
DATE="${2:-$(date +%F)}"
SLUG="$(echo "$TITLE" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-|-$//g')"
N=$(find "$ROOT/topics" -maxdepth 1 -type d -name '[0-9]*' | wc -l | tr -d ' ')
NUM=$(printf "%02d" $((N + 1)))
ID="$NUM-$SLUG"
esc() { printf '%s' "$1" | sed -e 's/[&|\\/]/\\&/g'; }   # escape for sed replacement
ETITLE="$(esc "$TITLE")"
DEST="$ROOT/topics/$ID"

[[ -e "$DEST" ]] && { echo "exists: $DEST"; exit 1; }
cp -R "$TPL" "$DEST"
find "$DEST" -name '*.md' -exec sed -i '' -e "s|{{TOPIC_TITLE}}|$ETITLE|g" -e "s|{{TOPIC_ID}}|$ID|g" -e "s|{{DATE}}|$DATE|g" {} +

# Daily log: one file per date; append topic if the day already exists
LOG="$ROOT/daily-log/$DATE.md"
if [[ -e "$LOG" ]]; then
  sed -i '' "/<!-- topics-end -->/i\\
- [$ETITLE](../topics/$ID/README.md)
" "$LOG"
else
  DAY=$(( $(find "$ROOT/daily-log" -name '20*.md' | wc -l | tr -d ' ') + 1 ))
  sed -e "s|{{DAY}}|$DAY|g" -e "s|{{DATE}}|$DATE|g" -e "s|{{TOPIC_TITLE}}|$ETITLE|g" -e "s|{{TOPIC_ID}}|$ID|g" \
    "$ROOT/daily-log/_template.md" > "$LOG"
fi

# Index row in root README
# insert after the last table row inside the TOPIC-INDEX block (keeps the table contiguous)
ROW="| $NUM | [$TITLE](topics/$ID/README.md) | $DATE | 🟡 |" \
awk '
  BEGIN { row = ENVIRON["ROW"] }
  { lines[NR] = $0 }
  /<!-- TOPIC-INDEX:START -->/ { inblk = 1 }
  inblk && /^\|/ { last = NR }
  /<!-- TOPIC-INDEX:END -->/ { inblk = 0 }
  END { for (i = 1; i <= NR; i++) { print lines[i]; if (i == last) print row } }
' "$ROOT/README.md" > "$ROOT/README.md.tmp" && mv "$ROOT/README.md.tmp" "$ROOT/README.md"

echo "Created topics/$ID"
echo "Daily log: daily-log/$DATE.md"
