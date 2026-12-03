"""Resolve explicitly configured Zenodo files to OpenBench reference paths."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from openbench.config.adapter import UNRESOLVED_ENV_RE, effective_reference_layout
from openbench.config.reference_coverage import required_reference_years
from openbench.config.schema import OpenBenchConfig, ZenodoFile
from openbench.data.coordinates import NC_SUFFIXES
from openbench.data.file_lookup import prefix_candidates, single_file_paths, year_file_paths, year_matches
from openbench.util.exceptions import DataProcessingError

logger = logging.getLogger(__name__)


def reference_download_plan(
    cfg: OpenBenchConfig, resolved_ref, layout, registry, *, inventory: list[str] | None = None
) -> tuple[list[tuple[ZenodoFile, Path]], list[str]]:
    """Plan missing inputs using the same binding, coverage and names as preprocessing."""
    name = resolved_ref.resolved_name
    manifest = cfg.reference.zenodo.get(name)
    if manifest is None or resolved_ref.status != "ok":
        return [], []

    ref_ds, var_map, root, directory = layout
    annual = isinstance(manifest, dict)
    expected_grouping = "year" if annual else "single"
    if (
        ref_ds.data_type != "grid"
        or str(ref_ds.data_groupby).strip().lower() != expected_grouping
        or var_map is None
        or var_map.compute
    ):
        if annual:
            return [], [f"Zenodo annual files for {name} require a gridded reference with data_groupby Year"]
        return [], []
    if (
        not root
        or not directory
        or UNRESOLVED_ENV_RE.search(root)
        or UNRESOLVED_ENV_RE.search(directory)
        or (os.path.exists(directory) and not os.path.isdir(directory))
    ):
        if annual:
            return [], [f"Zenodo annual files for {name} require a valid reference data directory"]
        return [], []

    prefix = var_map.prefix or ""
    prefixes = prefix_candidates(prefix, var_map.prefix_fallback)
    suffix = var_map.suffix or ""
    if isinstance(manifest, ZenodoFile):
        expected = {f"{prefix}{suffix}{ext}" for prefix in prefixes for ext in NC_SUFFIXES}
        if manifest.filename not in expected or any(
            Path(path).is_file() for prefix in prefixes for path in single_file_paths(directory, prefix, suffix)
        ):
            return [], []
        destination = Path(directory) / manifest.filename
        return ([], []) if os.path.lexists(destination) else ([(manifest, destination)], [])

    years = required_reference_years(cfg, registry, resolved_ref.var_name, ref_ds, var_map)
    if not years:
        return [], []
    local = year_matches(directory, prefix, suffix, years, var_map.prefix_fallback, inventory=inventory)
    targets, errors = [], []
    for year, files in local.items():
        if files:
            continue
        source = manifest.get(year)
        if source is None:
            errors.append(f"Zenodo manifest for {name} has no file for missing year {year}")
            continue
        destination = Path(directory) / source.filename
        if not any(
            year_file_paths(directory, prefix, year, suffix, inventory=[str(destination)]) for prefix in prefixes
        ):
            errors.append(
                f"Zenodo filename {source.filename!r} for {name} does not match year {year}'s reference layout"
            )
            continue
        if os.path.lexists(destination):
            errors.append(f"Zenodo download destination is not available: {destination}")
            continue
        targets.append((source, destination))
    return targets, errors


def download_configured_references(cfg: OpenBenchConfig) -> None:
    """Fetch missing configured references before starting preprocessing."""
    from openbench.config.resolver import resolve_all_references
    from openbench.data.registry.manager import get_registry
    from openbench.data.zenodo import download_missing_file

    registry = get_registry()
    resolved = resolve_all_references(cfg, registry, strict=cfg.project.strict_reference)
    downloads = {}
    for ref in resolved:
        if ref.status != "ok" or ref.resolved_name not in cfg.reference.zenodo:
            continue
        targets, errors = reference_download_plan(cfg, ref, effective_reference_layout(cfg, ref), registry)
        if errors:
            raise DataProcessingError("\n".join(errors))
        for source, destination in targets:
            if downloads.setdefault(destination, source) != source:
                raise DataProcessingError(f"Conflicting Zenodo files configured for {destination}")
    for destination, source in downloads.items():
        logger.info("Downloading %s from Zenodo record %s to %s", source.filename, source.record_id, destination)
        download_missing_file(source, destination)
