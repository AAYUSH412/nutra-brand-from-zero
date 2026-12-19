#!/usr/bin/env bash
# Every repeatable command for this repo. Run from anywhere: tools/dev.sh <command>
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PLUGIN="plugins/nutra-brand-from-zero"
OUT="${OUT:-$ROOT/out}"

case "${1:-help}" in
  sync)     python3 -I tools/sync_shared.py ;;
  data)     python3 -I tools/build_data.py && python3 -I tools/sync_shared.py ;;
  test)     python3 -I -m unittest discover -s tests -v ;;
  limits)   python3 -I tools/check_plugin.py ;;
  validate) claude plugin validate "./$PLUGIN" && claude plugin validate . ;;
  check)    python3 -I tools/sync_shared.py --check
            python3 -I -m unittest discover -s tests
            python3 -I tools/check_plugin.py
            if command -v claude >/dev/null; then claude plugin validate "./$PLUGIN" && claude plugin validate .; fi ;;
  render)   mkdir -p "$OUT"
            python3 -I shared/scripts/build_label_content.py shared/spec/example-spec.json --out "$OUT"
            node shared/scripts/render_label.mjs "$OUT/label-content.json" --tokens shared/assets/tokens.example.json --out "$OUT/render"
            python3 -I shared/scripts/pdf_check.py "$OUT/render/label.pdf" --set-boxes \
              --render-report "$OUT/render/render-report.json" --out "$OUT/render/label-press.pdf" \
              --readme "$OUT/label-content.json" --out-readme "$OUT/render/PRINTER-README.md" ;;
  watch)    python3 -I shared/scripts/fetch_fssai.py --relevant-only "${@:2}" ;;
  schedules)
            # tools/dev.sh schedules <nutra-2016.md> <direction-2022.md>   (markdown made from the official PDFs)
            python3 -I tools/extract_schedules.py --nutra2016 "$2" --direction2022 "$3" --out shared/references/schedules
            python3 -I tools/sync_shared.py ;;
  eval)     (cd "$PLUGIN" && claude plugin eval . "${@:2}") ;;
  zip)      # ZIP of the plugin folder for the OpenAI plugin directory upload
            mkdir -p "$OUT"; rm -f "$OUT/nutra-brand-from-zero.zip"
            (cd plugins && zip -r -X "$OUT/nutra-brand-from-zero.zip" nutra-brand-from-zero -x '*/evals/results/*' -x '*/.DS_Store' -x '*/__pycache__/*')
            echo "wrote $OUT/nutra-brand-from-zero.zip" ;;
  *)        sed -n '1,3p' "$0"; echo "commands: sync data test limits validate check render watch schedules eval zip" ;;
esac
