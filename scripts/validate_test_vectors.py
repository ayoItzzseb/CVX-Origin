#!/usr/bin/env python3
"""Validate the shared CVX test-vector corpus without printing vector contents."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError, ValidationError

ROOT = Path(__file__).resolve().parents[1]
VECTOR_ROOT = ROOT / "test-vectors"
SCHEMA_PATH = VECTOR_ROOT / "schema" / "cvx-test-vector.schema.json"
HEX_FIELDS = {
    "key_hex",
    "nonce_hex",
    "aad_hex",
    "plaintext_hex",
    "ciphertext_hex",
    "tag_hex",
    "envelope_hex",
    "raw_input_hex",
    "password_utf8_hex",
    "salt_hex",
    "derived_key_hex",
}


class DuplicateKeyError(ValueError):
    """Raised when a JSON object contains a duplicate key."""


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle, object_pairs_hook=reject_duplicate_keys)


def validate_hex_fields(record: dict[str, Any], path: Path) -> list[str]:
    errors: list[str] = []
    input_data = record.get("input", {})
    expected = record.get("expected", {})
    for section_name, section in (("input", input_data), ("expected", expected)):
        if not isinstance(section, dict):
            continue
        for field in HEX_FIELDS:
            value = section.get(field)
            if value is not None and (
                not isinstance(value, str)
                or re.fullmatch(r"(?:[0-9a-f]{2})*", value) is None
            ):
                errors.append(f"{path.relative_to(ROOT)}: {section_name}.{field} is not lowercase even-length hex")
    if isinstance(expected, dict) and expected.get("outcome") in {"reject", "authentication_failure"}:
        if "plaintext_hex" in expected:
            errors.append(f"{path.relative_to(ROOT)}: negative outcome must not contain expected plaintext")
    return errors


def main() -> int:
    if not SCHEMA_PATH.is_file():
        print("ERROR: test-vector schema is missing")
        return 2

    try:
        schema = load_json(SCHEMA_PATH)
        Draft202012Validator.check_schema(schema)
    except (OSError, json.JSONDecodeError, DuplicateKeyError, SchemaError) as exc:
        print(f"ERROR: schema could not be loaded or is invalid ({type(exc).__name__})")
        return 2

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    record_paths = sorted(
        path for path in VECTOR_ROOT.rglob("*.json")
        if path != SCHEMA_PATH
    )
    if not record_paths:
        print("ERROR: no vector records found")
        return 2

    seen_ids: set[str] = set()
    error_count = 0

    for path in record_paths:
        try:
            record = load_json(path)
        except (OSError, json.JSONDecodeError, DuplicateKeyError) as exc:
            print(f"FAIL {path.relative_to(ROOT)}: invalid JSON ({type(exc).__name__})")
            error_count += 1
            continue

        if not isinstance(record, dict):
            print(f"FAIL {path.relative_to(ROOT)}: record must be a JSON object")
            error_count += 1
            continue

        record_errors: list[str] = []
        for error in sorted(validator.iter_errors(record), key=lambda item: str(list(item.path))):
            location = ".".join(str(part) for part in error.path) or "<root>"
            record_errors.append(f"{path.relative_to(ROOT)}:{location}: {error.message}")

        record_errors.extend(validate_hex_fields(record, path))
        record_id = record.get("id")
        if isinstance(record_id, str):
            if record_id in seen_ids:
                record_errors.append(f"{path.relative_to(ROOT)}: duplicate record id")
            seen_ids.add(record_id)

        if record_errors:
            for message in record_errors:
                print(f"FAIL {message}")
            error_count += len(record_errors)
        else:
            print(f"PASS {record_id}")

    if error_count:
        print(f"FAILED: {error_count} validation error(s) across {len(record_paths)} record(s)")
        return 1

    print(f"OK: schema and {len(record_paths)} vector record(s) validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
