"""Check that JSON files are valid, not empty and consistently formatted."""

from jscc.testing.checks import (
    get_empty_files,
    get_invalid_json_files,
    get_misindented_files,
)
from jscc.testing.util import warn_and_assert

from tests import EXCLUDED


def is_json(path, name):
    return path.suffix == ".json"


def test_valid():
    """JSON files must be valid and mustn't contain duplicate keys."""
    warn_and_assert(
        get_invalid_json_files(excluded=EXCLUDED),
        "{0} is not valid JSON: {1}",
        "JSON files are invalid. See warnings below.",
    )


def test_not_empty():
    """JSON files mustn't be empty, or contain only an empty object or array."""
    warn_and_assert(
        get_empty_files(is_json, excluded=EXCLUDED),
        "{0} is empty",
        "JSON files are empty. See warnings below.",
    )


def test_indent():
    """JSON files must be indented with two spaces and end with a new line."""
    warn_and_assert(
        get_misindented_files(excluded=EXCLUDED),
        "{0} is not indented as expected, run: ocdskit indent {0}",
        "JSON files are not indented as expected. See warnings below.",
    )
