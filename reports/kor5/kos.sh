#!/usr/bin/env bash
# Kör set 5: donuk-v5 TEK koşu (ikinci koşuyu reddeder). Kullanım: bash reports/kor5/kos.sh
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$R"
if [ -e sonuc/perde-donuk-v5-kor5.json ]; then echo "ZATEN KOŞULDU: ikinci koşu yok"; exit 1; fi
sha256sum -c data/kor-test-5.sha256
T="$(mktemp -d)"
git archive donuk-v5 perde reports/denetim/bagimsiz_olcum.py | tar -x -C "$T"
echo "donuk-v5 = $(git rev-parse donuk-v5)" | tee reports/kor5-ham-cikti.txt
( cd "$T" && "$R/.venv/bin/python" -m perde.olcum "$R/data/kor-test-5.jsonl" --json "$R/sonuc/perde-donuk-v5-kor5.json" ) | tee -a reports/kor5-ham-cikti.txt
"$R/.venv/bin/python" -I "$T/reports/denetim/bagimsiz_olcum.py" "$T" data/kor-test-5.jsonl > reports/kor5/bagimsiz-olcum.txt
python3 reports/kor5/sozlu_tel.py sonuc/perde-donuk-v5-kor5.json data/kor-test-5.jsonl | tee -a reports/kor5-ham-cikti.txt
