#!/usr/bin/env bash
# Ablation experiment: effect of removing key-disjointness constraints
# (K_X =/=Int K_Y and notBool (K_X in_keys(REST))).
# Runs each spec twice — with and without key constraints — and records
# outcome (proved/failed/timeout), wall-clock time, and peak RSS.
#
# Usage: bash scripts/ablation_key_disjointness.sh
# Output: thesis/data/ablation_key_disjointness.csv
#         thesis/data/ablation_key_disjointness_summary.txt

set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SPECS_DIR="$REPO_ROOT/specs"
EXP_DIR="$REPO_ROOT/specs/key-disjointness-experiment"
OUT_DIR="$REPO_ROOT/thesis/data"
CSV="$OUT_DIR/ablation_key_disjointness.csv"
SUMMARY="$OUT_DIR/ablation_key_disjointness_summary.txt"
TIMEOUT_S=300

mkdir -p "$OUT_DIR"

SPECS=(
  "role-token|role-token.k|ROLE-TOKEN-SPEC"
  "allowance|allowance.k|ALLOWANCE-SPEC"
)

echo "spec,variant,outcome,wall_s,rss_mb" > "$CSV"

run_one() {
  local label="$1" spec_path="$2" mod="$3" variant="$4"
  echo "    running ($variant)..."

  local tmp_stdout tmp_time
  tmp_stdout=$(mktemp)
  tmp_time=$(mktemp)

  # Run proof: stdout (proved/failed) → tmp_stdout, time info → tmp_time
  ( /usr/bin/time -l bprover prove \
      --spec "$spec_path" --spec-module "$mod" \
      > "$tmp_stdout" ) 2>"$tmp_time" &
  local pid=$!

  # macOS-compatible timeout via background kill
  ( sleep "$TIMEOUT_S" && kill -TERM "$pid" 2>/dev/null ) &
  local timer=$!

  wait "$pid" 2>/dev/null
  kill "$timer" 2>/dev/null
  wait "$timer" 2>/dev/null

  local proof_out time_out wall rss_bytes rss_mb outcome
  proof_out=$(cat "$tmp_stdout")
  time_out=$(cat "$tmp_time")
  rm -f "$tmp_stdout" "$tmp_time"

  wall=$(echo "$time_out" | grep -E '^\s+[0-9]+\.[0-9]+ real' | awk '{print $1}')
  rss_bytes=$(echo "$time_out" | grep 'maximum resident set size' | awk '{print $1}')
  rss_mb=$(echo "scale=1; ${rss_bytes:-0} / 1048576" | bc)

  local combined="$proof_out"$'\n'"$time_out"

  if [[ -z "$wall" ]]; then
    outcome="timeout"
    wall=">${TIMEOUT_S}"
  elif echo "$combined" | grep -qi "proved"; then
    outcome="proved"
  elif echo "$combined" | grep -qi "failed\|counterexample"; then
    outcome="failed"
  elif echo "$combined" | grep -qi "error\|exception"; then
    outcome="error"
  else
    outcome="unknown"
  fi

  echo "      outcome=${outcome}  wall=${wall}s  rss=${rss_mb}MB"
  echo "$label,$variant,$outcome,$wall,$rss_mb" >> "$CSV"
}

for triple in "${SPECS[@]}"; do
  label="${triple%%|*}"
  rest="${triple#*|}"
  spec="${rest%%|*}"
  mod="${rest##*|}"

  echo "==> $label"
  run_one "$label" "$SPECS_DIR/$spec" "$mod" "with_keys"
  run_one "$label" "$EXP_DIR/$spec"   "$mod" "no_keys"
  echo ""
done

{
  printf "%-12s | %-10s | %-10s | %10s | %8s\n" \
    "spec" "variant" "outcome" "wall_s" "rss_mb"
  printf '%s\n' "$(printf '%0.s-' {1..62})"
  while IFS=',' read -r spec variant outcome wall rss; do
    [[ "$spec" == "spec" ]] && continue
    printf "%-12s | %-10s | %-10s | %10s | %8s\n" \
      "$spec" "$variant" "$outcome" "$wall" "$rss"
  done < "$CSV"
} | tee "$SUMMARY"

echo ""
echo "CSV:     $CSV"
echo "Summary: $SUMMARY"
