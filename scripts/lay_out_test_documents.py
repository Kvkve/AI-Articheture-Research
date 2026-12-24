"""Lay out a named set of the test documents in a folder of its own.

The sets are in the property "sets" of test_documents/datapackage.json. A set
names the sets that it includes and the archives that it adds. The archives must
be there already: scripts/fetch_test_documents.py downloads them.

pooch and pydantic are in the environment of the backend, so run this from the
repository root:

    uv run --project backend python scripts/lay_out_test_documents.py first
"""

import argparse
import shutil
import sys
from collections.abc import Sequence
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from typing import Any
from zipfile import BadZipFile, ZipFile, ZipInfo

import pooch
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from fetch_test_documents import (
    check_size,
    check_unpacked_size,
    file_name_from_address,
    read_hash_and_size,
    read_list,
)

# The name of a set becomes the name of a folder that this command removes, so
# it can hold no "/" and no "..". pydantic reads "$" as the very end of the text,
# where Python's re would also allow a line break after the name.
SAFE_SET_NAME = r"^[a-z0-9-]+$"
DOWNLOAD_ADVICE = "Run scripts/fetch_test_documents.py to download it."


# The three classes give the shape of what this command reads from the list.
# pydantic allows other properties, and "strict" stops it from turning one type
# into another. read_hash_and_size checks "hash" and "bytes".


class ResourceShape(BaseModel):
    model_config = ConfigDict(strict=True)

    name: str
    path: str


class SetShape(BaseModel):
    model_config = ConfigDict(strict=True)

    name: str = Field(pattern=SAFE_SET_NAME)
    includes: list[str]
    add: list[str]


class ListShape(BaseModel):
    model_config = ConfigDict(strict=True)

    resources: list[ResourceShape]
    sets: list[SetShape] = Field(min_length=1)


# scripts/check_questions.py uses this function, names_of_included_sets and
# read_sets too, so that both commands read the sets and report a fault in one way.


def describe_first_fault(error: ValidationError) -> str:
    """Return one line: the text of the error itself has several."""
    first_fault = error.errors()[0]
    place = ".".join(str(part) for part in first_fault["loc"]) or "the top level"
    return f"{place}: {first_fault['msg']}"


def check_shape(package: object) -> None:
    try:
        ListShape.model_validate(package)
    except ValidationError as error:
        raise ValueError(describe_first_fault(error)) from error


def check_names_are_unique(kind: str, entries: list[dict[str, Any]]) -> None:
    names: set[str] = set()
    for entry in entries:
        name = entry["name"]
        if name in names:
            raise ValueError(f'two {kind} have the name "{name}"')
        names.add(name)


def read_sets(package: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Check the sets of the list, and return the entry of each set by its name."""
    check_shape(package)
    check_names_are_unique("resources", package["resources"])
    check_names_are_unique("sets", package["sets"])

    resource_names = {resource["name"] for resource in package["resources"]}
    sets: dict[str, dict[str, Any]] = {
        entry["name"]: entry for entry in package["sets"]
    }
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
    included_sets = {name: entry["includes"] for name, entry in sets.items()}
    try:
        TopologicalSorter(included_sets).prepare()
    except CycleError as error:
        # graphlib puts an included set before the one that includes it. The
        # message reads the other way: each set includes the next one.
        circle = " -> ".join(reversed(error.args[1]))
        raise ValueError(f"a set includes itself: {circle}") from error
    return sets


def names_of_included_sets(name: str, sets: dict[str, dict[str, Any]]) -> list[str]:
    """Return the sets that a set includes, directly or through others, each once.

    A set comes after the sets that it includes itself.
    The sets must come from read_sets: a set that includes itself has no end here.
    """
    set_names: list[str] = []
    for included in sets[name]["includes"]:
        set_names.extend(names_of_included_sets(included, sets))
        set_names.append(included)
    return list(dict.fromkeys(set_names))


def archives_of_set(name: str, sets: dict[str, dict[str, Any]]) -> list[str]:
    """Return the names of the archives of a set, each once.

    The archives of the included sets come first, in the order of the list.
    """
    archive_names: list[str] = []
    for set_name in [*names_of_included_sets(name, sets), name]:
        archive_names.extend(sets[set_name]["add"])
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


def is_same_or_inside(folder: Path, other: Path) -> bool:
    """Say whether a folder is the other one or is inside it. The other one exists.

    This asks the file system and does not compare the paths as text: where
    upper and lower case are ignored, "sets/Base" and "sets/base" are one folder.
    """
    places = [folder, *folder.parents]
    return any(place.exists() and place.samefile(other) for place in places)


def check_folder_can_be_removed(set_folder: Path, downloaded_folder: Path) -> None:
    """Stop when removing the folder of the set is not possible or not safe."""
    # shutil.rmtree refuses a link too, but its message does not say why.
    if set_folder.is_symlink():
        raise ValueError("the folder of the set is a link, which is not removed")

    # With no downloaded files, removing the folder of the set cannot touch them.
    if not downloaded_folder.exists():
        return
    set_place = set_folder.resolve()
    downloaded_place = downloaded_folder.resolve()
    if is_same_or_inside(set_place, downloaded_place) or (
        set_place.exists() and is_same_or_inside(downloaded_place, set_place)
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
        check_folder_can_be_removed(set_folder, options.downloaded)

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
