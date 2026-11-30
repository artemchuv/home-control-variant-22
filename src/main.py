"""Transform a source configuration file into YAML from the command line."""

import argparse
from pathlib import Path

from translator import translate
from values import ConfigError
from yaml_output import render_yaml


def build_parser():
    """Define required input and output options."""
    parser = argparse.ArgumentParser(description="Variant 22 YAML converter")
    parser.add_argument("-i", "--input", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    return parser


def convert(source_path, output_path):
    """Translate first so an invalid source leaves the output untouched."""
    if source_path.resolve() == output_path.resolve():
        raise ConfigError("input and output must be different files")
    if output_path.exists() and source_path.samefile(output_path):
        raise ConfigError("input and output must be different files")
    text = source_path.read_text(encoding="utf-8-sig")
    document = render_yaml(translate(text))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(document, encoding="utf-8", newline="\n")


def main():
    """Run the converter and return a nonzero code on errors."""
    parser = build_parser()
    args = parser.parse_args()
    try:
        convert(args.input, args.output)
    except (OSError, UnicodeError, ConfigError) as error:
        parser.exit(1, f"error: {error}\n")
    print(f"YAML written to {args.output}")


if __name__ == "__main__":
    main()
