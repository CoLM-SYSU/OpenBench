"""Retrieve a pinned file from a public Zenodo record."""

from __future__ import annotations

import hashlib
import os
import tempfile
from http.client import HTTPException
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.error import URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from openbench.util.exceptions import DataProcessingError

if TYPE_CHECKING:
    from openbench.config.schema import ZenodoFile

_CHUNK_SIZE = 1024 * 1024
_USER_AGENT = "OpenBench (+https://github.com/CoLM-SYSU/OpenBench)"


class _ZenodoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if target.scheme != "https" or target.netloc.lower() not in {"zenodo.org", "zenodo.org:443"}:
            raise URLError("Zenodo download redirected outside HTTPS zenodo.org")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _local_file_exists(destination: Path) -> bool:
    if destination.is_file():
        return True
    if os.path.lexists(destination):
        raise DataProcessingError(f"Zenodo download destination is not a regular file: {destination}")
    return False


def verify_local_file(source: ZenodoFile, path: Path) -> None:
    """Confirm a pre-existing annual input belongs to the selected release."""
    try:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            if os.fstat(stream.fileno()).st_size == source.size:
                while chunk := stream.read(_CHUNK_SIZE):
                    digest.update(chunk)
                if digest.hexdigest() == source.sha256:
                    return
    except OSError as exc:
        raise DataProcessingError(f"Cannot verify local Zenodo input {path}", original_error=exc) from exc
    raise DataProcessingError(
        f"Local input {path} differs from Zenodo record {source.record_id}; "
        "use a separate reference directory for the new version"
    )


def download_missing_file(source: ZenodoFile, destination: Path) -> bool:
    """Install a verified file and return whether this call created it."""
    try:
        if _local_file_exists(destination):
            return False

        if source.filename in {"", ".", ".."} or any(char in source.filename for char in ("/", "\\", "\0")):
            raise DataProcessingError("Zenodo download requires a plain filename")
        if source.size < 0:
            raise DataProcessingError("Zenodo download requires a non-negative file size")
        filename = quote(source.filename, safe="")
        url = f"https://zenodo.org/api/records/{source.record_id:d}/files/{filename}/content"
        request = Request(url, headers={"User-Agent": _USER_AGENT})
        opener = build_opener(_ZenodoRedirect())

        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".openbench-zenodo-") as staging_dir:
            staged = Path(staging_dir) / "download.part"
            digest = hashlib.sha256()
            size = 0
            with opener.open(request, timeout=30) as response, staged.open("wb") as stream:
                while chunk := response.read(min(_CHUNK_SIZE, source.size - size + 1)):
                    size += len(chunk)
                    if size > source.size:
                        raise DataProcessingError(
                            f"Zenodo file exceeds its configured size of {source.size} bytes: {url}"
                        )
                    digest.update(chunk)
                    stream.write(chunk)
            if size != source.size:
                raise DataProcessingError(
                    f"Zenodo file size mismatch at {url}: expected {source.size}, received {size}"
                )
            if digest.hexdigest() != source.sha256.lower():
                raise DataProcessingError(f"Zenodo file SHA-256 mismatch: {url}")

            # A hard link installs the validated file without overwriting a concurrent writer.
            try:
                os.link(staged, destination)
            except FileExistsError:
                if _local_file_exists(destination):
                    return False
                raise
        return True
    except (OSError, HTTPException) as exc:
        raise DataProcessingError(
            f"Could not download Zenodo record {source.record_id} to {destination}", original_error=exc
        ) from exc
