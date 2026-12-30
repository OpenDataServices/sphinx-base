"""Check that CSV files are tidy."""

from collections import Counter

from jscc.testing.filesystem import walk
from jscc.testing.util import warn_and_assert

from tests import EXCLUDED
from tests.util import FIRST_ROW, read_csv_files


def test_encoding():
    """CSV files must be saved as UTF-8, without a byte order mark (BOM)."""

    def get_errors():
        for path, _ in walk(excluded=EXCLUDED):
            if path.suffix == ".csv":
                content = path.read_bytes()
                if content.startswith(b"\xef\xbb\xbf"):
                    yield path, "UTF-8 with BOM"
                    continue
                try:
                    content.decode("utf-8")
                except UnicodeDecodeError:
                    yield path, "another encoding"

    warn_and_assert(
        get_errors(),
        "{0} is saved as {1}, not UTF-8",
        "CSV files are not saved as UTF-8. See warnings below.",
    )


def test_columns():
    """Each column must have a unique name."""

    def get_errors():
        for path, header, _ in read_csv_files():
            for name, count in Counter(name.strip() for name in header).items():
                if not name:
                    yield path, "a column without a name"
                elif count > 1:
                    yield path, f'more than one column named "{name}"'
            if not header:
                yield path, "no columns"

    warn_and_assert(
        get_errors(),
        "{0} has {1}",
        "CSV files have missing or repeated column names. See warnings below.",
    )


def test_rows():
    """Rows mustn't be blank, and must have the same number of cells as the header."""

    def get_errors():
        for path, header, rows in read_csv_files():
            for number, row in enumerate(rows, FIRST_ROW):
                if not any(cell.strip() for cell in row):
                    yield path, "is blank", number
                elif len(row) != len(header):
                    yield path, f"has {len(row)} cells instead of {len(header)}", number

    warn_and_assert(
        get_errors(),
        "{0}: row {2} {1}",
        "CSV files have blank or uneven rows. See warnings below.",
    )


def test_whitespace():
    """Cells mustn't start or end with spaces or line breaks."""
    warn_and_assert(
        (
            (path, cell, number)
            for path, header, rows in read_csv_files()
            for number, row in enumerate([header, *rows], 1)
            for cell in row
            if cell != cell.strip()
        ),
        '{0}: "{1}" in row {2} starts or ends with a space or line break',
        "CSV files have extra spaces or line breaks. See warnings below.",
    )
