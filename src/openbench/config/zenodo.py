"""Resolve explicitly configured Zenodo files to OpenBench reference paths."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from openbench.config.adapter import UNRESOLVED_ENV_RE, effective_reference_layout
from openbench.config.schema import OpenBenchConfig, ZenodoFile
from openbench.data.coordinates import NC_SUFFIXES
from openbench.data.file_lookup import prefix_candidates, single_file_paths

logger = logging.getLogger(__name__)


def reference_download_target(cfg: OpenBenchConfig, resolved_ref, layout) -> tuple[ZenodoFile, Path] | None:
    """Plan one missing input using the same binding and naming as preprocessing."""
    source = cfg.reference.zenodo.get(resolved_ref.resolved_name)
    if source is None or resolved_ref.status != "ok":
        return None

    ref_ds, var_map, root, directory = layout
    # shortcut: single-file grid products, extend when dated or station packages are registered
    if (
        ref_ds.data_type != "grid"
        or str(ref_ds.data_groupby).lower() != "single"
        or var_map is None
        or var_map.compute
        or not root
        or not directory
        or UNRESOLVED_ENV_RE.search(root)
        or UNRESOLVED_ENV_RE.search(directory)
    ):
        return None

    prefixes = prefix_candidates(var_map.prefix or "", var_map.prefix_fallback)
    suffix = var_map.suffix or ""
    expected_names = {f"{prefix}{suffix}{ext}" for prefix in prefixes for ext in NC_SUFFIXES}
    if source.filename not in expected_names:
        return None
    if any(Path(path).is_file() for prefix in prefixes for path in single_file_paths(directory, prefix, suffix)):
        return None
    destination = Path(directory) / source.filename
    if os.path.lexists(destination):
        return None
    return source, destination


def download_configured_references(cfg: OpenBenchConfig) -> None:
    """Fetch missing configured references before starting preprocessing."""
    from openbench.config.resolver import resolve_all_references
    from openbench.data.registry.manager import get_registry
    from openbench.data.zenodo import download_missing_file

    resolved = resolve_all_references(cfg, get_registry(), strict=cfg.project.strict_reference)
    for ref in resolved:
        if ref.status != "ok" or ref.resolved_name not in cfg.reference.zenodo:
            continue
        target = reference_download_target(cfg, ref, effective_reference_layout(cfg, ref))
        if target is not None:
            source, destination = target
            logger.info("Downloading %s from Zenodo record %s to %s", source.filename, source.record_id, destination)
            download_missing_file(source, destination)
