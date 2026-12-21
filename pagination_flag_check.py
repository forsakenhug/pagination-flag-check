"""Compare pagination flags in saved JSON responses with known fixture conditions."""
import argparse
import json
from pathlib import Path
import sys


def json_pointer(value, pointer):
    if pointer == "":
        return value
    if not pointer.startswith("/"):
        raise ValueError(f"invalid JSON pointer: {pointer!r}")
    for token in pointer[1:].split("/"):
        key = token.replace("~1", "/").replace("~0", "~")
        if not isinstance(value, dict) or key not in value:
            raise ValueError(f"field not found: {pointer}")
        value = value[key]
    return value


def check(response, expected, paths):
    failures = []
    for label, pointer in paths.items():
        actual = json_pointer(response, pointer)
        if type(actual) is not bool or type(expected[label]) is not bool:
            raise ValueError(f"{label} must be a JSON boolean")
        if actual != expected[label]:
            failures.append(f"{pointer}: expected {str(expected[label]).lower()}, got {str(actual).lower()}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", type=Path)
    parser.add_argument("--has-more", choices=("true", "false"), required=True)
    parser.add_argument("--capped", choices=("true", "false"), required=True)
    parser.add_argument("--more-field", default="/pagination/hasMore")
    parser.add_argument("--capped-field", default="/pagination/truncated")
    args = parser.parse_args()
    if args.more_field == args.capped_field:
        parser.error("the two flags must have distinct paths")
    try:
        result = check(json.loads(args.response.read_text(encoding="utf-8-sig")),
                       {"has_more": args.has_more == "true", "capped": args.capped == "true"},
                       {"has_more": args.more_field, "capped": args.capped_field})
    except (OSError, ValueError) as error:
        print(f"{args.response}: {error}", file=sys.stderr)
        return 2
    if result:
        print("\n".join(result), file=sys.stderr)
        return 1
    print("Both pagination flags match the fixture conditions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
