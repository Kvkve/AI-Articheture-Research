from pathlib import Path


def write_documents(folder: Path, contents: dict[str, str]) -> Path:
    """Write a small set of documents and return its folder.

    A key is the place of a file in the folder, such as "wiki/d1__a.txt", and
    the value is the whole text of that file. The tests make their documents
    with it, so none of them needs the downloaded ones.
    """
    for name, content in contents.items():
        file = folder / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")
    return folder
