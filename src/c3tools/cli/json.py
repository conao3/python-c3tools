from typing import Annotated

import typer
import yaml

from .. import lib
from ._data import Compact, Input, Query, echo_json, query_data

app = typer.Typer()


@app.command(name="json")
def json_cli(query: Query = "@", input_path: Input = "-", compact: Compact = False):
    echo_json(query_data("JSON", input_path, query), compact=compact, ensure_ascii=True)


@app.command(name="yaml")
def yaml_cli(
    query: Query = "@",
    indent_list: Annotated[bool, typer.Option("--indent-list", "-i", help="Indent lists")] = False,
    input_path: Input = "-",
):
    data = query_data("JSON", input_path, query)
    if indent_list:
        typer.echo(
            yaml.dump(
                data,
                Dumper=lib.yaml.ListIndentDumper,
                sort_keys=False,
                indent=2,
                allow_unicode=True,
            )
        )
    else:
        typer.echo(yaml.dump(data, sort_keys=False, indent=2))
