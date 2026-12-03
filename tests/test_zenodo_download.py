import hashlib
import io
from dataclasses import replace
from urllib.error import HTTPError, URLError
from urllib.request import Request

import pytest

from openbench.config.schema import ZenodoFile
from openbench.data import zenodo
from openbench.util.exceptions import DataProcessingError

_PAYLOAD = b"reference data"
_SOURCE = ZenodoFile(
    record_id=12345,
    filename="reference.nc",
    size=len(_PAYLOAD),
    sha256=hashlib.sha256(_PAYLOAD).hexdigest(),
)


class _Opener:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def open(self, request, *, timeout):
        self.calls.append((request.full_url, request.get_header("User-agent"), timeout))
        if isinstance(self.payload, Exception):
            raise self.payload
        return io.BytesIO(self.payload)


def _stub_zenodo(monkeypatch, payload=_PAYLOAD):
    opener = _Opener(payload)
    monkeypatch.setattr(zenodo, "build_opener", lambda *args: opener)
    return opener


def test_download_validates_and_reuses_local_file(tmp_path, monkeypatch):
    opener = _stub_zenodo(monkeypatch)
    destination = tmp_path / "nested" / _SOURCE.filename

    assert zenodo.download_missing_file(_SOURCE, destination)
    assert destination.read_bytes() == _PAYLOAD
    assert list(destination.parent.iterdir()) == [destination]
    assert not zenodo.download_missing_file(_SOURCE, destination)
    assert len(opener.calls) == 1
    url, agent, timeout = opener.calls[0]
    assert url == "https://zenodo.org/api/records/12345/files/reference.nc/content"
    assert agent.startswith("OpenBench")
    assert timeout > 0


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (_PAYLOAD[:-1], "size mismatch"),
        (_PAYLOAD + b"+", "exceeds its configured size"),
        (b"x" * len(_PAYLOAD), "SHA-256 mismatch"),
        (HTTPError("https://zenodo.org", 403, "Forbidden", {}, None), "HTTP Error 403"),
    ],
)
def test_download_failure_keeps_no_partial_files(tmp_path, monkeypatch, payload, message):
    _stub_zenodo(monkeypatch, payload)
    destination = tmp_path / "data" / _SOURCE.filename

    with pytest.raises(DataProcessingError, match=message):
        zenodo.download_missing_file(_SOURCE, destination)

    assert not list(destination.parent.iterdir())


def test_download_does_not_replace_a_concurrent_local_file(tmp_path, monkeypatch):
    _stub_zenodo(monkeypatch)
    destination = tmp_path / "data" / _SOURCE.filename

    def local_file_appeared(*_args):
        destination.write_bytes(b"existing local data")
        raise FileExistsError

    monkeypatch.setattr(zenodo.os, "link", local_file_appeared)

    assert not zenodo.download_missing_file(_SOURCE, destination)
    assert destination.read_bytes() == b"existing local data"
    assert list(destination.parent.iterdir()) == [destination]


def test_download_rejects_an_occupied_nonfile_target(tmp_path, monkeypatch):
    opener = _stub_zenodo(monkeypatch)
    destination = tmp_path / _SOURCE.filename
    destination.mkdir()

    with pytest.raises(DataProcessingError, match="not a regular file"):
        zenodo.download_missing_file(_SOURCE, destination)

    assert destination.is_dir()
    assert not opener.calls


@pytest.mark.parametrize("filename", ["../reference.nc", r"folder\reference.nc", ".."])
def test_download_rejects_a_path_as_the_remote_filename(tmp_path, monkeypatch, filename):
    opener = _stub_zenodo(monkeypatch)

    with pytest.raises(DataProcessingError, match="plain filename"):
        zenodo.download_missing_file(replace(_SOURCE, filename=filename), tmp_path / _SOURCE.filename)

    assert not opener.calls


@pytest.mark.parametrize("url", ["http://zenodo.org/download", "https://example.org/download"])
def test_redirect_stays_on_https_zenodo(url):
    request = Request("https://zenodo.org/api/records/12345/files/reference.nc/content")
    with pytest.raises(URLError, match="redirected outside HTTPS zenodo.org"):
        zenodo._ZenodoRedirect().redirect_request(request, None, 302, "Found", {}, url)
