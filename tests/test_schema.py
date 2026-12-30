"""Check that schemas are valid, consistent and follow good practice."""

import json
from copy import deepcopy
from pathlib import Path

import jsonref
from jscc.schema import is_json_schema
from jscc.testing.checks import (
    validate_array_items,
    validate_items_type,
    validate_letter_case,
    validate_metadata_presence,
    validate_null_type,
    validate_object_id,
    validate_ref,
)
from jscc.testing.filesystem import walk_csv_data, walk_json_data
from jscc.testing.util import warn_and_assert
from jsonschema import Draft202012Validator
from ocdskit.schema import add_validation_properties

SCHEMA_DIRECTORY = Path("schema").resolve()

# The path and content of each schema.
SCHEMAS = [
    (path, data)
    for path, _, _, data in walk_json_data(top=SCHEMA_DIRECTORY)
    if is_json_schema(data)
]

# The filename and codes of each codelist.
CODELISTS = {
    name: {row["Code"] for row in rows}
    for _, name, _, fieldnames, rows in walk_csv_data(top=SCHEMA_DIRECTORY)
    if "Code" in (fieldnames or [])
}

# A copy of version 2.0.0 of the metaschema from
# https://github.com/OpenDataServices/json-schema-extension
METASCHEMA = json.loads(Path("tests/schema/metaschema.json").read_text())


def check(validate, **kwargs):
    """Run one of JSCC's checks on each schema."""
    errors = sum(validate(path, data, **kwargs) for path, data in SCHEMAS)
    assert not errors, "Schemas have errors. See warnings below."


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


def test_schemas_found():
    """There must be at least one schema, otherwise the other tests check nothing."""
    assert SCHEMAS, f"No schemas found in {SCHEMA_DIRECTORY}"


def test_metaschema():
    """Schemas must be valid against the metaschema."""
    validator = Draft202012Validator(
        METASCHEMA, format_checker=Draft202012Validator.FORMAT_CHECKER
    )

    def get_pointer(error):
        return "".join(f"/{part}" for part in error.absolute_path)

    def get_errors():
        for path, data in SCHEMAS:
            errors = list(validator.iter_errors(data))
            for error in errors:
                # An error in a field also causes a misleading "unevaluatedProperties"
                # error in each of its parents, so report only the original error.
                pointer = get_pointer(error)
                if error.validator == "unevaluatedProperties" and any(
                    get_pointer(other).startswith(f"{pointer}/") for other in errors
                ):
                    continue
                yield path, error.message, pointer or "the top level"

    warn_and_assert(
        get_errors(),
        "{0} is not a valid schema: {1} at {2}",
        "Schemas are invalid. See warnings below.",
    )


def test_ref():
    """Each "$ref" must refer to something that exists."""
    check(validate_ref)


def test_metadata():
    """Schemas, fields and definitions must have a title, description and type."""
    check(
        validate_metadata_presence,
        # To allow exceptions, add their JSON Pointers:
        # allow_missing=lambda pointer: pointer in {"/properties/example"},
    )


def test_array_items():
    """Arrays must set "items"."""
    check(validate_array_items)


def test_items_type():
    """Arrays must contain strings, numbers or arrays, or use "$ref" for objects."""
    check(
        validate_items_type,
        # To allow other types:
        # additional_valid_types=["integer"],
    )


def test_null_type():
    """Fields mustn't allow null values."""
    check(validate_null_type, no_null=True)


def test_letter_case():
    """Field names must be in camelCase, and definition names in PascalCase."""
    check(
        validate_letter_case,
        # To allow exceptions, add their names:
        # property_exceptions=["example_field"],
        # definition_exceptions=["example_definition"],
    )


def test_object_id():
    """Objects in arrays must have a required "id" field."""

    def validate(path, data, **kwargs):
        return validate_object_id(path, jsonref.replace_refs(data), **kwargs)

    check(
        validate,
        # Some objects might not need an identifier, such as links or addresses. To
        # allow exceptions, add the JSON Pointers of the arrays that contain them:
        # allow_missing=lambda pointer: pointer in {"/properties/links"},
    )


def test_strict():
    """Schemas must prevent empty values, and repeated items in arrays."""

    def is_strict(data):
        strict = deepcopy(data)
        add_validation_properties(strict)
        return strict == data

    warn_and_assert(
        ((path,) for path, data in SCHEMAS if not is_strict(data)),
        "{0} allows empty values or repeated items, run: ocdskit schema-strict {0}",
        "Schemas allow empty values or repeated items. See warnings below.",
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
