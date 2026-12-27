<p align="center"><img src="docs/assets/banner.png" alt="c3tools: Command-line tools for everyday development tasks, built with Python" width="880"></p>
<p align="center"><strong>Command-line tools for everyday development tasks, built with Python</strong></p>
<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/python-c3tools" alt="License"></a> <a href="https://github.com/conao3/python-c3tools/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-c3tools?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#installation">Installation</a> | <a href="#usage">Usage</a> | <a href="#license">License</a></p>

Routine terminal tasks such as converting JSON and YAML, querying nested fields, changing identifier casing, generating UUIDs, and inspecting OpenAPI snippets often end up scattered across separate one-off scripts. `c3tools` bundles these everyday developer helpers into a single Typer-based CLI.

## Installation

Install from source with Poetry (the `c3tools` package on PyPI belongs to an unrelated project):

```bash
git clone https://github.com/conao3/python-c3tools.git
cd python-c3tools
poetry install
```

## Usage

Convert and query JSON or YAML:

```bash
echo '{"user": {"name": "alice"}}' | poetry run c3tools json yaml
echo '{"user": {"name": "alice"}}' | poetry run c3tools json json --query 'user.name' --compact
echo 'user:\n  name: alice' | poetry run c3tools yaml json --compact
```

Example output from `c3tools json yaml`:

```yaml
user:
  name: alice
```

Transform strings and generate random values:

```bash
poetry run c3tools string camel hello_world
# helloWorld

poetry run c3tools random uuid
# 550e8400-e29b-41d4-a716-446655440000
```

## Command Groups

- `json json` / `json yaml`: format, convert, and filter JSON (`--query`, `-f`, `--compact`)
- `yaml json` / `yaml yaml`: convert YAML to JSON (`--compact`) or format YAML (`yaml yaml` outputs standard block YAML)
- `string camel` / `string pascal`: convert strings to camelCase or PascalCase
- `random uuid` / `random chars`: generate random UUIDs or character strings
- `glams`: OpenAPI helpers (`oas`, `oas-parameter`, `oas-response`, `oas-parse-parameter`)

## License

Apache-2.0. See [LICENSE](LICENSE) for details.
