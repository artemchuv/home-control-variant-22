"""Parse the configuration language with Lark and evaluate declarations."""

from pathlib import Path

from lark import Lark
from lark.exceptions import UnexpectedInput, VisitError

from values import ConfigError, ConfigValues

GRAMMAR = Path(__file__).with_name("config.lark")
PARSER = Lark.open(GRAMMAR, parser="lalr", maybe_placeholders=False)


def translate(source):
    """Return the single top-level value produced by the source."""
    try:
        tree = PARSER.parse(source)
        return ConfigValues().transform(tree)
    except UnexpectedInput as error:
        context = error.get_context(source).rstrip()
        message = f"syntax error at line {error.line}, column {error.column}"
        raise ConfigError(f"{message}\n{context}") from None
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from None
        raise
