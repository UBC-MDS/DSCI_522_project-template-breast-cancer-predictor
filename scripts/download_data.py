"""Download a zip archive from the web and extract it.

Writes the zip file and the files it contains to a folder of raw data.
"""

import os
import zipfile

import click
import requests


@click.command()
@click.option(
    "--url", type=str, required=True, help="URL of the zip archive to download."
)
@click.option(
    "--write-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the raw data in (created if it doesn't exist).",
)
def main(url, write_to):
    """Download the zip archive at URL and extract its files."""
    # stop with an error if the download failed (e.g., a wrong URL)
    response = requests.get(url, timeout=60)
    response.raise_for_status()

    os.makedirs(write_to, exist_ok=True)
    zip_path = os.path.join(write_to, os.path.basename(url))
    with open(zip_path, "wb") as f:
        f.write(response.content)

    if not zipfile.is_zipfile(zip_path):
        raise click.ClickException(f"The file at {url} is not a zip archive.")

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(write_to)


if __name__ == "__main__":
    main()
