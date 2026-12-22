"""Download the test documents, check each file, and unpack the archives.

The list of the files is test_documents/datapackage.json. Its field names are
those of the Data Package standard. The package pooch does the download, the
check of the checksum and the unpacking.

pooch is in the environment of the backend, so run this from the repository root:

    uv run --project backend python scripts/fetch_test_documents.py
"""

import argparse
import json
import sys
from collections.abc import Sequence
from functools import partial
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
from zipfile import BadZipFile, ZipFile

import pooch

# What pooch tells a processor when the file was in place and its checksum right.
ACTION_ALREADY_THERE = "fetch"


def check_and_unpack(
    file_path: str,
    action: str,
    pooch_object: None,
    *,
    expected_bytes: int,
    max_unpacked_bytes: int | None,
) -> str:
    """Check the size of one file, unpack it if it is an archive, and describe it.

    pooch.retrieve calls this after its own check of the checksum, and gives
    back what this returns.
    """
    actual_bytes = Path(file_path).stat().st_size
    if actual_bytes != expected_bytes:
        raise ValueError(
            f"the size is {actual_bytes} bytes, but the list says {expected_bytes}"
        )

    report = "already there" if action == ACTION_ALREADY_THERE else "downloaded"
    if not file_path.endswith(".zip"):
        return report

    with ZipFile(file_path) as archive:
        entries = archive.infolist()
    unpacked_bytes = sum(entry.file_size for entry in entries)
    # The archive is outside data, and neither pooch nor zipfile sets a limit. A
    # right checksum says nothing about how much disk space the content takes.
    if max_unpacked_bytes is not None and unpacked_bytes > max_unpacked_bytes:
        raise ValueError(
            f"the unpacked size is {unpacked_bytes} bytes, "
            f"above the limit of {max_unpacked_bytes}"
        )

    pooch.Unzip()(file_path, action, pooch_object)
    return f"{report}, {unpacked_bytes} bytes unpacked, {len(entries)} entries"


def main(arguments: Sequence[str] | None = None) -> int:
    documents_folder = Path(__file__).resolve().parent.parent / "test_documents"
    parser = argparse.ArgumentParser(
        description="Download, check and unpack the test documents."
    )
    parser.add_argument(
        "--list",
        type=Path,
        default=documents_folder / "datapackage.json",
        help="the list of the files (default: %(default)s)",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=documents_folder / "downloaded",
        help="the folder for the files (default: %(default)s)",
    )
    parser.add_argument(
        "--max-unpacked-bytes",
        type=int,
        help="the largest unpacked size of one archive (default: no limit)",
    )
    options = parser.parse_args(arguments)

    package = json.loads(options.list.read_text(encoding="utf-8"))
    for resource in package["resources"]:
        address = resource["path"]
        file_name = PurePosixPath(urlsplit(address).path).name
        try:
            report = pooch.retrieve(
                address,
                known_hash=resource["hash"],
                fname=file_name,
                path=options.target,
                processor=partial(
                    check_and_unpack,
                    expected_bytes=resource["bytes"],
                    max_unpacked_bytes=options.max_unpacked_bytes,
                ),
            )
        # A wrong checksum, size or unpacked size is a ValueError. A failed
        # download is an OSError, because the errors of requests are.
        except (ValueError, OSError, BadZipFile) as error:
            print(f"Stopped at {file_name}: {error}", file=sys.stderr)
            return 1
        print(f"{file_name}: {report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
