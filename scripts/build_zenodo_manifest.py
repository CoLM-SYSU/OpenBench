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
from openbench.config.zenodo import _file_metadata  # noqa: E402
from openbench.util.names import canonical_variable_name  # noqa: E402

_RECORD_BYTES = 50_000_000_000
_RECORD_FILES = 100


def _read_annual_yaml(path: Path) -> tuple[int | None, dict]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ConfigError("The existing YAML must contain a years mapping")
    validated = _validate_zenodo_years(raw.get("years"), 1, str(path))
    years = {year: _file_metadata(file) for year, file in validated.items()}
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


def _manifest_json(manifest: dict | list[dict]) -> str:
    return json.dumps(manifest, indent=2, sort_keys=True) + "\n"


def _split_manifest(manifest: dict) -> list[dict]:
    years = manifest["years"]
    if max(years) - min(years) + 1 != len(years):
        raise ConfigError("A split release requires consecutive years")

    def fits(files: dict, data_bytes: int) -> bool:
        manifest_bytes = len(_manifest_json({**manifest, "years": files}).encode())
        data_files = sum(len(entry.get("parts", ())) or 1 for entry in files.values())
        return data_files < _RECORD_FILES and data_bytes + manifest_bytes <= _RECORD_BYTES

    records = []
    files = {}
    data_bytes = 0
    for year, entry in sorted(years.items()):
        size = entry["size"]
        if not fits({year: entry}, size):
            raise ConfigError(f"Year {year} and its manifest exceed the default Zenodo record capacity")
        if files and not fits({**files, year: entry}, data_bytes + size):
            records.append({**manifest, "years": files})
            files = {}
            data_bytes = 0
        files[year] = entry
        data_bytes += size
    records.append({**manifest, "years": files})
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", help="Resolved OpenBench dataset name")
    parser.add_argument("variable", nargs="?", help="OpenBench evaluation variable name")
    parser.add_argument("--from-yaml", type=Path, help="Existing annual pinned manifest")
    parser.add_argument("--year", action="append", default=[], metavar="YEAR=PATH", help="Set or replace a year")
    parser.add_argument(
        "--split",
        action="store_true",
        help="Print a JSON list of single-variable manifests within the default Zenodo record limits",
    )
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
            if args.variable or args.from_yaml or args.year or args.split:
                parser.error(
                    "--variable-yaml cannot be used with a positional variable, --from-yaml, --year, or --split"
                )
            manifest["variables"] = _shared_variable_years(args.variable_yaml)
        else:
            if not args.variable:
                parser.error("supply a positional variable or --variable-yaml")
            manifest["variable"] = canonical_variable_name(args.variable)
            manifest["years"] = _single_variable_years(args.from_yaml, args.year)
        output = _split_manifest(manifest) if args.split else manifest
    except (OSError, ValueError, ConfigError, yaml.YAMLError) as exc:
        parser.error(str(exc))

    print(_manifest_json(output), end="")


if __name__ == "__main__":
    main()
