"""Download a zip archive from the web and extract it.

Writes the zip file and the files it contains to a folder of raw data.
"""

import os
import sys

import click

# let Python find the src folder, one level up from this script
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.download_zip import download_zip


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
    # stops with an error if the download failed (e.g., a wrong URL)
    # or the file is not a zip archive
    try:
        download_zip(url, write_to)
    except ValueError as e:
        raise click.ClickException(str(e))


if __name__ == "__main__":
    main()
