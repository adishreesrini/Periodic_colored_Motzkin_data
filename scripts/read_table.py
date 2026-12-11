"""Read a header-commented, tab-separated data table."""

from pathlib import Path


def read_table(path: Path):
    with path.open() as stream:
        header = stream.readline().removeprefix("#").rstrip("\n")
        columns = [field.strip() for field in header.split("\t")]
        for line in stream:
            if line.strip():
                fields = [field.strip() for field in line.rstrip("\n").split("\t")]
                yield dict(zip(columns, fields, strict=True))
