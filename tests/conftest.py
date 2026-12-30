"""Settings that pytest loads before it runs the tests."""

import os
import warnings

from jscc.exceptions import JSCCWarning


def formatwarning(message, category, filename, lineno, line=None):
    """Shorten warnings, so that they show only the problem and the file's path."""
    text = str(message).replace(os.getcwd() + os.sep, "")
    if issubclass(category, JSCCWarning):
        text = f"ERROR: {text}"
    if text.startswith("ERROR: "):
        return f"{text}\n"
    # Leave other warnings as they are, such as those about outdated Python code.
    return default_formatwarning(message, category, filename, lineno, line)


default_formatwarning = warnings.formatwarning
warnings.formatwarning = formatwarning
