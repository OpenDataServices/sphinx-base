"""Functions that are shared by the tests."""

import csv
from io import StringIO
from pathlib import Path

from jscc.schema import is_json_schema
from jscc.testing.filesystem import walk, walk_json_data

from tests import EXCLUDED

SCHEMA_DIRECTORY = Path("schema").resolve()

# The path and content of each schema.
SCHEMAS = [
    (path, data)
    for path, _, _, data in walk_json_data(top=SCHEMA_DIRECTORY)
    if is_json_schema(data)
]

# In the messages, the header is row 1, like in a spreadsheet.
FIRST_ROW = 2


def read_csv_files(top=None):
    """Yield the path, header and other rows of each CSV file."""
    for path, _ in walk(top=top, excluded=EXCLUDED):
        if path.suffix == ".csv":
            try:
                # "utf-8-sig" ignores the invisible character that Excel adds.
                text = path.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                # test_encoding in test_csv.py reports these files.
                continue
            header, *rows = list(csv.reader(StringIO(text))) or [[]]
            yield path, header, rows
