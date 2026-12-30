"""Check that codelists are valid, and that schemas match them."""

import json
from collections import Counter
from pathlib import Path

from jscc.testing.util import warn_and_assert
from jsonschema import Draft202012Validator

from tests.util import FIRST_ROW, SCHEMA_DIRECTORY, SCHEMAS, read_csv_files

# A copy of version 1.0.0 of the codelist schema from
# https://github.com/OpenDataServices/codelist-schema
CODELIST_SCHEMA = json.loads(Path("tests/schema/codelist-schema.json").read_text())


def read_codelists():
    """Yield the path and rows of each codelist, with each row as a dictionary."""
    for path, header, rows in read_csv_files(SCHEMA_DIRECTORY):
        if "Code" in header:
            yield path, [dict(zip(header, row)) for row in rows]


# The filename and codes of each codelist.
CODELISTS = {
    path.name: {row["Code"] for row in rows if row.get("Code")}
    for path, rows in read_codelists()
}


def get_codelist_fields(data, pointer=""):
    """Yield the JSON Pointer and content of each field that has a codelist."""
    if isinstance(data, list):
        for index, item in enumerate(data):
            yield from get_codelist_fields(item, f"{pointer}/{index}")
    elif isinstance(data, dict):
        # If "codelist" isn't text, it's a field that is named "codelist".
        if isinstance(data.get("codelist"), str):
            yield pointer, data
        for key, value in data.items():
            yield from get_codelist_fields(value, f"{pointer}/{key}")


def test_codelist_schema():
    """Codelists must be valid against the codelist schema."""
    validator = Draft202012Validator(CODELIST_SCHEMA)

    def get_errors():
        for path, rows in read_codelists():
            # The codelist schema uses null for blank cells.
            data = [{key: cell or None for key, cell in row.items()} for row in rows]
            # Every row has the same columns, so report problems with them only once.
            column_errors = set()
            for error in validator.iter_errors(data):
                location = list(error.absolute_path)
                if len(location) == 2:
                    index, column = location
                    number = index + FIRST_ROW
                    if error.instance is None:
                        yield path, f"{column} is blank in row {number}"
                    else:
                        yield path, (
                            f'{column} "{error.instance}" in row {number} '
                            "isn't in the expected format"
                        )
                # test_unique_codes reports repeated rows.
                elif error.validator != "uniqueItems":
                    column_errors.add(error.message)
            for message in sorted(column_errors):
                yield path, message

    warn_and_assert(
        get_errors(),
        "{0} is not a valid codelist: {1}",
        "Codelists are invalid. See warnings below.",
    )


def test_unique_codes():
    """Each code must appear only once in a codelist."""
    warn_and_assert(
        (
            (path, code, count)
            for path, rows in read_codelists()
            for code, count in Counter(row.get("Code") for row in rows).items()
            if code and count > 1
        ),
        '{0} includes the code "{1}" {2} times',
        "Codelists have repeated codes. See warnings below.",
    )


def test_codelists_exist():
    """Each codelist that a schema refers to must have a CSV file."""
    warn_and_assert(
        (
            (path, field["codelist"], pointer)
            for path, data in SCHEMAS
            for pointer, field in get_codelist_fields(data)
            if field["codelist"] not in CODELISTS
        ),
        "{0} refers to a missing codelist, {1}, at {2}",
        "Codelists are missing. See warnings below.",
    )


def test_codelists_used():
    """Each codelist must be used by at least one schema."""
    used = {
        field["codelist"]
        for _, data in SCHEMAS
        for _, field in get_codelist_fields(data)
    }
    warn_and_assert(
        ((name,) for name in sorted(CODELISTS.keys() - used)),
        "{0} is not used by any schema",
        "Codelists are unused. See warnings below.",
    )


def test_enum():
    """The "enum" of each closed codelist must match the codes in its CSV file."""

    def get_mismatches():
        for path, data in SCHEMAS:
            for pointer, field in get_codelist_fields(data):
                # If the field is an array, "enum" is set on its items.
                enum = field.get("enum", field.get("items", {}).get("enum"))
                codes = CODELISTS.get(field["codelist"])
                # Open codelists don't have an "enum".
                if enum is None or codes is None:
                    continue
                for code in sorted(codes - set(enum)):
                    yield path, code, "missing from", field["codelist"], pointer
                for code in sorted(set(enum) - codes, key=str):
                    yield path, code, "only in", field["codelist"], pointer

    warn_and_assert(
        get_mismatches(),
        '{0} doesn\'t match {3}: "{1}" is {2} "enum" at {4}',
        "Schemas don't match their codelists. See warnings below.",
    )
