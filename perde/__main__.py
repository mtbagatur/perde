"""Komut satırı: stdin'den metni oku, maskeli halini yaz.  echo "..." | python -m perde"""

import json
import sys

from .gecit import maskele


def main() -> int:
    m = maskele(sys.stdin.read())
    sys.stdout.write(m.metin)
    if "--sozluk" in sys.argv:
        sys.stderr.write(json.dumps(m.sozluk, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
