#!/usr/bin/env python
"""Build the annual file manifest to attach to a published Zenodo version."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from openbench.config.loader import ConfigError, _validate_zenodo_years  # noqa: E402
from openbench.util.names import canonical_variable_name  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", help="Resolved OpenBench dataset name")
    parser.add_argument("variable", help="OpenBench evaluation variable name")
    parser.add_argument("--from-yaml", type=Path, help="Existing annual pinned manifest")
    parser.add_argument("--year", action="append", default=[], metavar="YEAR=PATH", help="Set or replace a year")
    args = parser.parse_args()

    try:
        years = {}
        if args.from_yaml:
            previous = yaml.safe_load(args.from_yaml.read_text(encoding="utf-8"))
            if not isinstance(previous, dict):
                raise ConfigError("The existing YAML must contain a years mapping")
            years = {
                year: {"filename": file.filename, "size": file.size, "sha256": file.sha256}
                for year, file in _validate_zenodo_years(previous.get("years"), 1, str(args.from_yaml)).items()
            }

        supplied = set()
        for assignment in args.year:
            year_text, equals, pathname = assignment.partition("=")
            if not (equals and year_text.isascii() and len(year_text) == 4 and year_text.isdecimal() and pathname):
                raise ValueError(f"Expected YEAR=PATH, got {assignment!r}")
            year = int(year_text)
            if year in supplied:
                raise ValueError(f"Year {year} was supplied more than once")
            supplied.add(year)
            path = Path(pathname)
            digest = hashlib.sha256()
            size = 0
            with path.open("rb") as stream:
                while chunk := stream.read(1024 * 1024):
                    digest.update(chunk)
                    size += len(chunk)
            years[year] = {"filename": path.name, "size": size, "sha256": digest.hexdigest()}
        _validate_zenodo_years(years, 1, "manifest")
    except (OSError, ValueError, ConfigError, yaml.YAMLError) as exc:
        parser.error(str(exc))

    manifest = {
        "dataset": args.dataset,
        "variable": canonical_variable_name(args.variable),
        "years": years,
    }
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
