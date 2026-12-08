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


def _read_annual_yaml(path: Path) -> tuple[int | None, dict]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ConfigError("The existing YAML must contain a years mapping")
    validated = _validate_zenodo_years(raw.get("years"), 1, str(path))
    years = {
        year: {"filename": file.filename, "size": file.size, "sha256": file.sha256} for year, file in validated.items()
    }
    return raw.get("record_id"), years


def _single_variable_years(source: Path | None, assignments: list[str]) -> dict:
    years = _read_annual_yaml(source)[1] if source else {}
    supplied = set()
    for assignment in assignments:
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
    return years


def _shared_variable_years(assignments: list[str]) -> dict:
    records = set()
    variables = {}
    for assignment in assignments:
        name, equals, pathname = assignment.partition("=")
        if not (name.strip() and equals and pathname):
            raise ValueError(f"Expected VARIABLE=PATH, got {assignment!r}")
        variable = canonical_variable_name(name)
        if variable in variables:
            raise ValueError(f"Variable {variable} was supplied more than once")
        record, variables[variable] = _read_annual_yaml(Path(pathname))
        if type(record) is not int or record <= 0:
            raise ConfigError(f"{pathname} must identify its source Zenodo record with a positive record_id")
        records.add(record)
    if len(records) != 1:
        raise ConfigError("All variable manifests must refer to the same Zenodo record")
    return variables


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", help="Resolved OpenBench dataset name")
    parser.add_argument("variable", nargs="?", help="OpenBench evaluation variable name")
    parser.add_argument("--from-yaml", type=Path, help="Existing annual pinned manifest")
    parser.add_argument("--year", action="append", default=[], metavar="YEAR=PATH", help="Set or replace a year")
    parser.add_argument(
        "--variable-yaml",
        action="append",
        default=[],
        metavar="VARIABLE=PATH",
        help="Add an annual pinned YAML for a variable in a shared Zenodo record",
    )
    args = parser.parse_args()

    manifest = {"dataset": args.dataset}
    try:
        if args.variable_yaml:
            if args.variable or args.from_yaml or args.year:
                parser.error("--variable-yaml cannot be used with a positional variable, --from-yaml, or --year")
            manifest["variables"] = _shared_variable_years(args.variable_yaml)
        else:
            if not args.variable:
                parser.error("supply a positional variable or --variable-yaml")
            manifest["variable"] = canonical_variable_name(args.variable)
            manifest["years"] = _single_variable_years(args.from_yaml, args.year)
    except (OSError, ValueError, ConfigError, yaml.YAMLError) as exc:
        parser.error(str(exc))

    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
