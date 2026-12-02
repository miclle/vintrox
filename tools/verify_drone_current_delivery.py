"""Verify the current VINTROX Drone appearance delivery.

The formal package revision is read from the current concept manifest so the
same entry point continues to validate staged appearance iterations.
"""
from pathlib import Path
import json
from verify_drone_v452_delivery import verify


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    result = verify(root)
    output = root / 'cad/drone-concept/delivery-verification-current.json'
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if not result['passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
