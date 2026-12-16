import typer
import yaml

from ._data import Compact, Input, Query, echo_json, query_data

app = typer.Typer()


@app.command(name="json")
def json_cli(query: Query = "@", input_path: Input = "-", compact: Compact = False):
    echo_json(query_data("YAML", input_path, query), compact=compact, ensure_ascii=False)


@app.command(name="yaml")
def yaml_cli(query: Query = "@", input_path: Input = "-"):
    typer.echo(yaml.dump(query_data("YAML", input_path, query), sort_keys=False, indent=2))
