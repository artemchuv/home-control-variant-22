"""Emit YAML for strings, finite numbers, lists and string-keyed mappings."""

import json
import re

YAML_SPECIAL = re.compile(r"[\x7F-\x9F\u2028\u2029\uFEFF\uFFFE\uFFFF]")


def yaml_string(value):
    """Quote a string and escape characters that YAML treats specially."""
    quoted = json.dumps(value, ensure_ascii=False)
    return YAML_SPECIAL.sub(lambda char: f"\\u{ord(char[0]):04X}", quoted)


def scalar(value):
    """Format a scalar or an empty collection as one YAML token."""
    if isinstance(value, str):
        return yaml_string(value)
    if isinstance(value, float):
        mantissa, separator, exponent = repr(value).partition("e")
        if separator and "." not in mantissa:
            mantissa += ".0"
        return mantissa + separator + exponent
    return "{}" if isinstance(value, dict) else "[]"


def entries(collection):
    """Yield YAML entry prefixes paired with their values."""
    if isinstance(collection, dict):
        for key, value in collection.items():
            yield yaml_string(key) + ":", value
    else:
        for item in collection:
            yield "-", item


def yaml_lines(value, indent=""):
    """Yield a block-style document with indented nested collections."""
    if not isinstance(value, (dict, list)) or not value:
        yield indent + scalar(value)
        return
    for key, item in entries(value):
        if isinstance(item, (dict, list)) and item:
            yield indent + key
            yield from yaml_lines(item, indent + "  ")
        else:
            yield indent + key + " " + scalar(item)


def render_yaml(value):
    """Return a UTF-8-ready YAML document with a final newline."""
    return "\n".join(yaml_lines(value)) + "\n"
