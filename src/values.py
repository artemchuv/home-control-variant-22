"""Transform a Lark syntax tree into configuration values."""

from math import isfinite, sqrt

from lark import Transformer, v_args


class ConfigError(ValueError):
    """Report invalid configuration syntax or constant expressions."""


def finite(value):
    """Ensure a number can be represented as a finite YAML scalar."""
    if not isfinite(value):
        raise ConfigError("numeric value is outside the finite range")
    return value


def ensure_number(value):
    """Reject nonnumeric operands in arithmetic expressions."""
    if not isinstance(value, float):
        raise ConfigError("arithmetic requires numeric operands")
    return value


@v_args(inline=True)
class ConfigValues(Transformer):
    """Build values and keep constants local to the current translation."""

    def __init__(self):
        super().__init__()
        self.constants = {}

    def start(self, *items):
        """Return the document value after processing its declarations."""
        return items[-1]

    def declaration(self, name, value):
        """Bind a new constant for the rest of the document."""
        if name in self.constants:
            raise ConfigError(f"duplicate constant: {name}")
        self.constants[name] = value

    def number(self, token):
        """Convert a numeric token to a finite floating-point number."""
        return finite(float(token))

    def string(self, token):
        """Remove the input string delimiters."""
        return str(token)[1:-1]

    def array(self, *items):
        """Collect all transformed elements in a list."""
        return list(items)

    def pair(self, name, value):
        """Convert the field name to a plain string."""
        return str(name), value

    def mapping(self, *pairs):
        """Make a dictionary, checking that each key is unique."""
        result = {}
        for key, value in pairs:
            if key in result:
                raise ConfigError(f"duplicate dictionary key: {key}")
            result[key] = value
        return result

    def reference(self, name):
        """Return a constant already declared in this document."""
        if name not in self.constants:
            raise ConfigError(f"unknown constant: {name}")
        return self.constants[name]

    def add(self, left, right):
        """Add two numbers."""
        return finite(ensure_number(left) + ensure_number(right))

    def subtract(self, left, right):
        """Subtract the second number from the first."""
        return finite(ensure_number(left) - ensure_number(right))

    def multiply(self, left, right):
        """Multiply two numbers."""
        return finite(ensure_number(left) * ensure_number(right))

    def call(self, name, value):
        """Evaluate one of the two supported numeric functions."""
        if name == "abs":
            return abs(ensure_number(value))
        if name == "sqrt":
            number = ensure_number(value)
            if number < 0:
                raise ConfigError("sqrt() requires a nonnegative operand")
            return sqrt(number)
        raise ConfigError(f"unknown function: {name}")
