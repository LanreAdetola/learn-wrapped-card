#!/usr/bin/env bash
# Dump a Microsoft Learn transcript PDF to text and list the credential lines.
# Usage: bash extract_transcript.sh transcript.pdf [outfile.txt]
set -euo pipefail
pdf="${1:?usage: extract_transcript.sh transcript.pdf [out.txt]}"
out="${2:-transcript.txt}"
pdftotext -layout "$pdf" "$out"
echo "Wrote $out"
echo "--- Applied Skills and certifications (name lines) ---"
grep -n -E "Microsoft Applied Skills:|Microsoft Certified:|Applied Skills" "$out" | head -80
echo "--- Dates in 2026 near credentials: check the Completed on / Earned on column in $out ---"
