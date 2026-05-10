#!/usr/bin/env bash
# Compiles BuggyBank.sol, emits the K spec, runs the prover 3 times,
# and reports median wall-clock (s) and peak RSS (MB) for each claim.
#
# Usage:  bash scripts/measure_buggy_bank.sh
# Output: results printed to stdout + appended to thesis/data/proof_metrics.csv

set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONTRACTS_DIR="$REPO_ROOT/contracts"
SPECS_DIR="$REPO_ROOT/specs"
BUILD_DIR="$SPECS_DIR/build"
OUT_DIR="$REPO_ROOT/thesis/data"
OUT_FILE="$OUT_DIR/proof_metrics.csv"
RUNS=3

mkdir -p "$BUILD_DIR" "$OUT_DIR"

echo "==> Compiling BuggyBank.sol..."
solc --bin-runtime -o "$BUILD_DIR" --overwrite "$CONTRACTS_DIR/BuggyBank.sol"
echo "    OK: $BUILD_DIR/BuggyBank.bin-runtime"
echo ""

echo "==> Emitting K spec from buggy-bank.py..."
bprover emit --spec "$SPECS_DIR/buggy-bank.py" --out "$SPECS_DIR/buggy-bank.k"
echo "    OK: $SPECS_DIR/buggy-bank.k"
echo ""

LABEL="buggy-bank"
SPEC_K="$SPECS_DIR/buggy-bank.k"
MOD="BUGGY-BANK-SPEC"

median3() {
  echo "$1 $2 $3" | tr ' ' '\n' | sort -n | sed -n '2p'
}

echo "==> Running prover 3 times (module: $MOD)..."
echo "    NOTE: claim 2 (overdraft) is expected to FAIL — that is the correct outcome."
echo ""

w1="" w2="" w3=""
r1="" r2="" r3=""

for i in 1 2 3; do
  echo "    run $i/3..."
  TIME_OUT=$( { /usr/bin/time -l bprover prove \
      --spec  "$SPEC_K" \
      --spec-module "$MOD" \
      > /dev/null; } 2>&1 || true )

  wall=$(echo "$TIME_OUT" | grep -E '^\s+[0-9]+\.[0-9]+ real' | awk '{print $1}')
  rss_bytes=$(echo "$TIME_OUT" | grep 'maximum resident set size' | awk '{print $1}')
  rss_mb=$(echo "scale=1; $rss_bytes / 1048576" | bc)

  if [[ -z "$wall" ]]; then
    echo "    ERROR: could not parse timing for run $i — raw output:"
    echo "$TIME_OUT" | tail -8
    continue
  fi

  echo "       wall=${wall}s  rss=${rss_mb}MB"

  if [[ ! -f "$OUT_FILE" ]]; then
    echo "spec,run,wall_s,rss_mb" > "$OUT_FILE"
  fi
  echo "$LABEL,$i,$wall,$rss_mb" >> "$OUT_FILE"

  case $i in
    1) w1=$wall; r1=$rss_mb ;;
    2) w2=$wall; r2=$rss_mb ;;
    3) w3=$wall; r3=$rss_mb ;;
  esac
done

echo ""
if [[ -n "$w1" && -n "$w2" && -n "$w3" ]]; then
  med_wall=$(median3 "$w1" "$w2" "$w3")
  med_rss=$(median3  "$r1" "$r2" "$r3")
  echo "=== RESULT (copy into thesis tables) ==="
  printf "%-25s | %8s | %8s\n" "spec" "wall_s" "rss_mb"
  echo "-----------------------------------------"
  printf "%-25s | %8s | %8s\n" "$LABEL" "$med_wall" "$med_rss"
  echo ""
  echo "Expected claim outcomes:"
  echo "  withdraw_valid_succeeds      -> P  (proof succeeds)"
  echo "  withdraw_overdraft_must_revert -> F  (proof fails = bug detected)"
else
  echo "WARNING: fewer than 3 successful runs — check errors above"
fi

echo ""
echo "Raw rows appended to: $OUT_FILE"
