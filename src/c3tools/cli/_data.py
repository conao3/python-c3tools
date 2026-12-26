import json
import sys
from pathlib import Path
from typing import Annotated, Any, Literal, NoReturn

import jmespath
import typer
import yaml
from jmespath.exceptions import JMESPathError

Input = Annotated[str, typer.Option("--input", "-f", help="Read a UTF-8 file, or '-' for stdin")]
Query = Annotated[str, typer.Option(help="JMESPath query")]
Compact = Annotated[bool, typer.Option("--compact", help="Emit JSON on one line")]


def fail(message: str) -> NoReturn:
    typer.echo(f"Error: {message}", err=True)
    raise typer.Exit(code=1)


def query_data(source: Literal["JSON", "YAML"], input_path: str, query: str) -> Any:
    try:
        raw = (
            sys.stdin.read() if input_path == "-" else Path(input_path).read_text(encoding="utf-8")
        )
    except UnicodeError as exc:
        fail(f"Could not decode input: {exc}")
    except OSError as exc:
        fail(f"Could not read input: {exc}")

    try:
        data = json.loads(raw) if source == "JSON" else yaml.safe_load(raw)
    except (ValueError, yaml.YAMLError) as exc:
        fail(f"Invalid {source} input: {exc}")

    try:
        return jmespath.search(query, data)
    except (JMESPathError, TypeError, ValueError) as exc:
        fail(f"Invalid JMESPath query: {exc}")


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> None:
    seen = set()
    for key, _ in pairs:
        if key in seen:
            raise ValueError(f"Multiple keys encode as {json.dumps(key)}")
        seen.add(key)


def echo_json(value: Any, *, compact: bool, ensure_ascii: bool) -> None:
    try:
        rendered = json.dumps(
            value,
            indent=None if compact else 2,
            separators=(",", ":") if compact else None,
            ensure_ascii=ensure_ascii,
            allow_nan=False,
        )
        # Encoding turns keys such as 1 and "1" into the same JSON name.
        json.loads(rendered, object_pairs_hook=_reject_duplicate_keys)
    except (TypeError, ValueError) as exc:
        fail(f"Could not represent result as JSON: {exc}")
    typer.echo(rendered)
