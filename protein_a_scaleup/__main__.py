"""Run with ``python -m protein_a_scaleup examples/illustrative_scaleup.json``."""

import argparse
import json
from pathlib import Path
from typing import Sequence

from .calculator import Column, scale_up


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Preliminary constant-bed-height Protein A column sizing."
    )
    parser.add_argument("config", type=Path, help="JSON file with explicit unit-suffixed keys")
    args = parser.parse_args(argv)
    try:
        with args.config.open(encoding="utf-8") as handle:
            config = json.load(handle)
        if not isinstance(config, dict):
            raise ValueError("configuration must be a JSON object")
        reference_config = config.pop("reference_column")
        if not isinstance(reference_config, dict):
            raise ValueError("reference_column must be a JSON object")
        result = scale_up(reference=Column(**reference_config), **config)
        output = json.dumps(result.as_dict(), indent=2, allow_nan=False)
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
        parser.error(f"invalid configuration: {exc}")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
