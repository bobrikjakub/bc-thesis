#!/usr/bin/env bash
# Runs each thesis spec (gas accounting ON) 3 times and outputs median wall-clock (s) and peak RSS (MB).
# Usage: bash scripts/measure_proofs_withgas.sh
# Output: thesis/data/proof_metrics_withgas.csv

set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SPECS_DIR="$REPO_ROOT/specs/withGas"
OUT_DIR="$REPO_ROOT/thesis/data"
OUT_FILE="$OUT_DIR/proof_metrics_withgas.csv"
RUNS=3

mkdir -p "$OUT_DIR"

SPECS=(
  "simple-points|simple-points.k|SIMPLE-POINTS-SPEC"
  "simple-bank-withdraw|simple-bank-withdraw.k|SIMPLE-BANK-WITHDRAW-SPEC"
  "simple-escrow-cancel|simple-escrow-cancel.k|SIMPLE-ESCROW-CANCEL-SPEC"
  "token-mint|token_only_owner_mint.k|TOKEN-ONLY-OWNER-MINT-SPEC"
  "buggytoken-mint|buggytoken_only_owner_mint.k|BUGGYTOKEN-ONLY-OWNER-MINT-SPEC"
  "role-token|role-token.k|ROLE-TOKEN-SPEC"
  "allowance|allowance.k|ALLOWANCE-SPEC"
  "points-airdrop|points-airdrop.k|POINTS-AIRDROP-SPEC"
  "vault|vault.k|VAULT-SPEC"
  "buggy-escrow|buggy-escrow.k|BUGGY-ESCROW-SPEC"
)

echo "spec,run,wall_s,rss_mb" > "$OUT_FILE"

median3() {
  echo "$1 $2 $3" | tr ' ' '\n' | sort -n | sed -n '2p'
}

for triple in "${SPECS[@]}"; do
  label="${triple%%|*}"
  rest="${triple#*|}"
  spec="${rest%%|*}"
  mod="${rest##*|}"
  spec_path="$SPECS_DIR/$spec"

  if [[ ! -f "$spec_path" ]]; then
    echo "WARNING: $spec_path not found, skipping"
    continue
  fi

  echo "==> $label  (module: $mod)"

  w1="" w2="" w3=""
  r1="" r2="" r3=""

  for i in 1 2 3; do
    echo "    run $i/3..."
    TIME_OUT=$( { /usr/bin/time -l bprover prove --spec "$spec_path" --spec-module "$mod" > /dev/null; } 2>&1 || true )

    wall=$(echo "$TIME_OUT" | grep -E '^\s+[0-9]+\.[0-9]+ real' | awk '{print $1}')
    rss_bytes=$(echo "$TIME_OUT" | grep 'maximum resident set size' | awk '{print $1}')
    rss_mb=$(echo "scale=1; $rss_bytes / 1048576" | bc)

    if [[ -z "$wall" ]]; then
      echo "    ERROR: could not parse timing for run $i — output was:"
      echo "$TIME_OUT" | tail -5
      continue
    fi

    echo "       wall=${wall}s  rss=${rss_mb}MB"
    echo "$label,$i,$wall,$rss_mb" >> "$OUT_FILE"

    case $i in
      1) w1=$wall; r1=$rss_mb ;;
      2) w2=$wall; r2=$rss_mb ;;
      3) w3=$wall; r3=$rss_mb ;;
    esac
  done

  if [[ -n "$w1" && -n "$w2" && -n "$w3" ]]; then
    med_wall=$(median3 "$w1" "$w2" "$w3")
    med_rss=$(median3  "$r1" "$r2" "$r3")
    echo "    MEDIAN: wall=${med_wall}s  rss=${med_rss}MB"
  fi
  echo ""
done

echo "Raw data written to: $OUT_FILE"
echo ""
echo "=== MEDIAN SUMMARY (copy into tab:runtimes gas column) ==="
printf "%-25s | %8s | %8s\n" "spec" "wall_s" "rss_mb"
echo "-------------------------------------------"

for triple in "${SPECS[@]}"; do
  label="${triple%%|*}"
  walls=( $(grep "^${label}," "$OUT_FILE" | cut -d',' -f3) )
  rsss=(  $(grep "^${label}," "$OUT_FILE" | cut -d',' -f4) )
  if [[ ${#walls[@]} -lt 3 ]]; then
    printf "%-25s | %8s | %8s\n" "$label" "MISSING" "MISSING"
    continue
  fi
  med_wall=$(median3 "${walls[0]}" "${walls[1]}" "${walls[2]}")
  med_rss=$(median3  "${rsss[0]}"  "${rsss[1]}"  "${rsss[2]}")
  printf "%-25s | %8s | %8s\n" "$label" "$med_wall" "$med_rss"
done
