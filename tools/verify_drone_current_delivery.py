"""Verify the current VINTROX Drone appearance delivery and print its report."""
from pathlib import Path
import json
from verify_drone_v452_delivery import verify


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    result = verify(root)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if not result['passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
