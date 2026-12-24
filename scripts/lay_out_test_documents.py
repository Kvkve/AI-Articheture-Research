"""Lay out a named set of the test documents in a folder of its own.

The sets are in the property "sets" of test_documents/datapackage.json. A set
names the sets that it includes and the archives that it adds. The archives must
be there already: scripts/fetch_test_documents.py downloads them.

pooch is in the environment of the backend, so run this from the repository root:

    uv run --project backend python scripts/lay_out_test_documents.py first
"""

import argparse
import re
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any
from zipfile import BadZipFile, ZipFile, ZipInfo

import pooch

from fetch_test_documents import (
    check_size,
    check_unpacked_size,
    file_name_from_address,
    read_hash_and_size,
    read_list,
)

# The name of a set becomes the name of a folder that this command removes, so
# it can hold no "/" and no "..".
SAFE_SET_NAME = re.compile(r"[a-z0-9-]+")
DOWNLOAD_ADVICE = "Run scripts/fetch_test_documents.py to download it."


def is_list_of_names(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(name, str) for name in value)


def read_sets(package: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Check the sets of the list, and return the entry of each set by its name."""
    entries = package.get("sets")
    if not entries or not isinstance(entries, list):
        raise ValueError('the property "sets" is missing, empty or no list')

    sets: dict[str, dict[str, Any]] = {}
    for entry in entries:
        name = entry.get("name") if isinstance(entry, dict) else None
        if not isinstance(name, str) or not SAFE_SET_NAME.fullmatch(name):
            raise ValueError(
                f"the name of a set is {name!r}, but it may hold only "
                "small letters, digits and hyphens"
            )
        if name in sets:
            raise ValueError(f'two sets have the name "{name}"')
        for key in ("includes", "add"):
            if not is_list_of_names(entry.get(key)):
                raise ValueError(f'the set "{name}" has no list of names "{key}"')
        sets[name] = entry

    resource_names = {resource["name"] for resource in package["resources"]}
    for name, entry in sets.items():
        for included in entry["includes"]:
            if included not in sets:
                raise ValueError(
                    f'the set "{name}" includes "{included}", which is no set'
                )
        for added in entry["add"]:
            if added not in resource_names:
                raise ValueError(
                    f'the set "{name}" adds "{added}", which is no resource'
                )
    # A circle is a fault of the list, also when another set was asked for.
    for name in sets:
        archives_of_set(name, sets)
    return sets


def archives_of_set(
    name: str, sets: dict[str, dict[str, Any]], included_from: tuple[str, ...] = ()
) -> list[str]:
    """Return the names of the archives of a set, each once.

    The archives of the included sets come first, in the order of the list.
    included_from holds the sets that led to this one.
    """
    if name in included_from:
        circle = " -> ".join([*included_from, name])
        raise ValueError(f"a set includes itself: {circle}")

    archive_names: list[str] = []
    for included in sets[name]["includes"]:
        archive_names.extend(archives_of_set(included, sets, (*included_from, name)))
    archive_names.extend(sets[name]["add"])
    # Two included sets can share an archive. A dict keeps the first of each
    # name, and keeps the order, which a Python set does not.
    return list(dict.fromkeys(archive_names))


def check_archive(
    archive_path: Path, resource: dict[str, Any], max_unpacked_bytes: int | None
) -> tuple[list[ZipInfo], int]:
    """Compare a downloaded archive with the list.

    Return its entries that are files, and its unpacked size.
    """
    if not archive_path.is_file():
        raise ValueError(
            f"the file is not in the folder {archive_path.parent}. {DOWNLOAD_ADVICE}"
        )
    known_hash, expected_bytes = read_hash_and_size(resource)
    try:
        check_size(archive_path, expected_bytes)
    except ValueError as error:
        raise ValueError(f"{error}. {DOWNLOAD_ADVICE}") from error
    # pooch takes a hash in capital letters too when it downloads.
    expected_checksum = known_hash.removeprefix("sha256:").lower()
    if pooch.file_hash(archive_path, alg="sha256") != expected_checksum:
        raise ValueError(
            f"the SHA-256 checksum is not that of the list. {DOWNLOAD_ADVICE}"
        )

    with ZipFile(archive_path) as archive:
        entries = archive.infolist()
    unpacked_bytes = check_unpacked_size(entries, max_unpacked_bytes)
    return [entry for entry in entries if not entry.is_dir()], unpacked_bytes


def check_folders_are_apart(set_folder: Path, downloaded_folder: Path) -> None:
    """Stop when emptying the folder of the set would touch the downloaded files."""
    set_place = set_folder.resolve()
    downloaded_place = downloaded_folder.resolve()
    if set_place.is_relative_to(downloaded_place) or downloaded_place.is_relative_to(
        set_place
    ):
        raise ValueError(
            f"the folder of the set and the folder of the downloaded files, "
            f"{downloaded_folder}, are one inside the other"
        )


def main(arguments: Sequence[str] | None = None) -> int:
    documents_folder = Path(__file__).resolve().parent.parent / "test_documents"
    parser = argparse.ArgumentParser(
        description="Lay out a named set of the test documents in a folder."
    )
    parser.add_argument("set_name", help="the name of the set, as the list gives it")
    parser.add_argument(
        "--list",
        type=Path,
        default=documents_folder / "datapackage.json",
        help="the list of the files and of the sets (default: %(default)s)",
    )
    parser.add_argument(
        "--downloaded",
        type=Path,
        default=documents_folder / "downloaded",
        help="the folder of the downloaded files (default: %(default)s)",
    )
    parser.add_argument(
        "--sets",
        type=Path,
        default=documents_folder / "sets",
        help="the folder that holds one folder for each set (default: %(default)s)",
    )
    parser.add_argument(
        "--max-unpacked-bytes",
        type=int,
        help="the largest unpacked size of one archive (default: no limit)",
    )
    options = parser.parse_args(arguments)
    set_name: str = options.set_name
    set_folder: Path = options.sets / set_name

    # Where the command is, for the message when it stops.
    place = str(options.list)
    try:
        package = read_list(options.list)
        sets = read_sets(package)
        if set_name not in sets:
            raise ValueError(
                f'there is no set "{set_name}". The sets are: {", ".join(sets)}'
            )

        place = str(set_folder)
        check_folders_are_apart(set_folder, options.downloaded)

        # Every archive is checked before the folder of the set is touched, so a
        # bad archive leaves the folder as it was.
        resources = {resource["name"]: resource for resource in package["resources"]}
        archive_paths: list[Path] = []
        report: list[str] = []
        archive_of_file: dict[str, str] = {}
        for archive_name in archives_of_set(set_name, sets):
            resource = resources[archive_name]
            archive_path = options.downloaded / file_name_from_address(resource["path"])
            place = archive_path.name
            file_entries, unpacked_bytes = check_archive(
                archive_path, resource, options.max_unpacked_bytes
            )
            for entry in file_entries:
                # The later file would silently take the place of the earlier one.
                if entry.filename in archive_of_file:
                    raise ValueError(
                        f"the file {entry.filename!r} is in the set already, "
                        f"from {archive_of_file[entry.filename]}"
                    )
                archive_of_file[entry.filename] = archive_path.name
            archive_paths.append(archive_path)
            report.append(
                f"{archive_path.name}: {len(file_entries)} files, "
                f"{unpacked_bytes} bytes unpacked"
            )

        place = str(set_folder)
        if set_folder.exists():
            shutil.rmtree(set_folder)
        set_folder.mkdir(parents=True)
        for archive_path in archive_paths:
            place = archive_path.name
            with ZipFile(archive_path) as archive:
                archive.extractall(set_folder)

        # Two different names can still end as one file: extractall drops "..",
        # and some file systems ignore upper and lower case.
        place = str(set_folder)
        file_count = sum(path.is_file() for path in set_folder.rglob("*"))
        if file_count != len(archive_of_file):
            raise ValueError(
                f"the folder holds {file_count} files, "
                f"but the archives hold {len(archive_of_file)}"
            )
    # A fault of the list or of an archive is a ValueError or a BadZipFile, and a
    # fault of the file system is an OSError. Any other error is not expected
    # here, so it ends the command with Python's own error text.
    except (ValueError, OSError, BadZipFile) as error:
        print(f"Stopped at {place}: {error}", file=sys.stderr)
        return 1

    for line in report:
        print(line)
    print(f"Set {set_name}: {file_count} files in {set_folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
