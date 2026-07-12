"""JSON Schema validation helpers for the v2 input and output contracts."""
from functools import lru_cache
import json
import math
from pathlib import Path
from typing import Any, Dict, List

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=2)
def _validator(schema_name: str) -> Draft202012Validator:
    path = ROOT / "schemas" / schema_name
    schema = json.loads(path.read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def _errors(schema_name: str, instance: Any) -> List[str]:
    finite_errors: List[str] = []

    def walk(value: Any, path: str = "$") -> None:
        if isinstance(value, float) and not math.isfinite(value):
            finite_errors.append(f"{path}: numeric value must be finite")
        elif isinstance(value, dict):
            for key, child in value.items():
                walk(child, f"{path}.{key}")
        elif isinstance(value, (list, tuple)):
            for index, child in enumerate(value):
                walk(child, f"{path}[{index}]")

    walk(instance)
    errors = sorted(_validator(schema_name).iter_errors(instance), key=lambda e: list(e.absolute_path))
    formatted = finite_errors
    for error in errors:
        path = ".".join(str(part) for part in error.absolute_path) or "$"
        # Include missing property names from required errors, making diagnostics actionable.
        formatted.append(f"{path}: {error.message}")
    return formatted


def validate_snapshot(snapshot: Dict[str, Any]) -> List[str]:
    """Return stable, human-readable schema errors; an empty list means valid."""
    return _errors("market_snapshot.schema.json", snapshot)


def validate_output(output: Dict[str, Any]) -> List[str]:
    """Return stable output-contract errors; an empty list means valid."""
    return _errors("agent_output.schema.json", output)


def strict_json_dumps(value: Any, **kwargs: Any) -> str:
    """Serialize strict RFC 8259 JSON, rejecting NaN and infinities."""
    return json.dumps(value, allow_nan=False, **kwargs)
