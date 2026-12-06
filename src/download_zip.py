import os
import zipfile

import requests


def download_zip(url, directory):
    """Download a zip archive from a URL and extract its files into a folder.

    The zip file itself is saved in the folder too, under the name it has
    at the end of the URL.

    Parameters
    ----------
    url : str
        The URL of the zip archive, e.g.
        "https://archive.ics.uci.edu/static/public/15/breast+cancer+wisconsin+original.zip".
    directory : str
        The folder to save the zip file and its contents in.
        It is created if it doesn't exist.

    Returns
    -------
    list of str
        The paths of the files extracted from the archive, sorted.

    Raises
    ------
    requests.HTTPError
        If the download fails (e.g., the URL doesn't exist).
    ValueError
        If the file at the URL is not a zip archive.

    Examples
    --------
    >>> download_zip("https://example.com/data.zip", "data/raw")
    ['data/raw/data.csv']
    """
    response = requests.get(url, timeout=60)
    response.raise_for_status()

    os.makedirs(directory, exist_ok=True)
    zip_path = os.path.join(directory, os.path.basename(url))
    with open(zip_path, "wb") as f:
        f.write(response.content)

    if not zipfile.is_zipfile(zip_path):
        os.remove(zip_path)
        raise ValueError(f"The file at {url} is not a zip archive.")

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(directory)
        names = zip_ref.namelist()

    return sorted(
        os.path.join(directory, name) for name in names if not name.endswith("/")
    )
