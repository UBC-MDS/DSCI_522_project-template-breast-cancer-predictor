import io
import os
import zipfile

import pytest
import requests

from src.download_zip import download_zip


class FakeResponse:
    """A stand-in for what requests.get returns, so the tests need no internet."""

    def __init__(self, content, status_code=200):
        self.content = content
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} Error")


def make_zip(files):
    """Return the bytes of a zip archive holding `files` ({name: text})."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zip_file:
        for name, text in files.items():
            zip_file.writestr(name, text)
    return buffer.getvalue()


@pytest.fixture
def serve(monkeypatch):
    """Make requests.get return the given content and status code."""

    def _serve(content, status_code=200):
        monkeypatch.setattr(
            requests,
            "get",
            lambda url, timeout: FakeResponse(content, status_code),
        )

    return _serve


# Normal cases


def test_extracts_files_and_returns_their_paths(serve, tmp_path):
    serve(make_zip({"b.data": "1,2\n", "a.names": "some names"}))
    paths = download_zip("https://example.com/files.zip", str(tmp_path))
    assert paths == [str(tmp_path / "a.names"), str(tmp_path / "b.data")]
    assert (tmp_path / "b.data").read_text() == "1,2\n"
    # the zip file is kept, next to its contents
    assert (tmp_path / "files.zip").exists()


def test_creates_missing_folder(serve, tmp_path):
    serve(make_zip({"a.data": "1"}))
    directory = tmp_path / "new" / "folder"
    download_zip("https://example.com/files.zip", str(directory))
    assert (directory / "a.data").exists()


def test_extracts_files_in_subfolders(serve, tmp_path):
    serve(make_zip({"inner/a.data": "1"}))
    paths = download_zip("https://example.com/files.zip", str(tmp_path))
    assert paths == [os.path.join(str(tmp_path), "inner/a.data")]


# Edge cases


def test_empty_zip_returns_no_paths(serve, tmp_path):
    serve(make_zip({}))
    assert download_zip("https://example.com/empty.zip", str(tmp_path)) == []


# Errors


def test_not_a_zip_raises_error_and_leaves_no_file(serve, tmp_path):
    serve(b"<html>not a zip</html>")
    with pytest.raises(ValueError, match="not a zip archive"):
        download_zip("https://example.com/page.zip", str(tmp_path))
    assert not (tmp_path / "page.zip").exists()


def test_failed_download_raises_error(serve, tmp_path):
    serve(b"", status_code=404)
    with pytest.raises(requests.HTTPError):
        download_zip("https://example.com/missing.zip", str(tmp_path))
