<p align="center"><img src="docs/assets/banner.png" alt="c3tools: Command-line tools for everyday development tasks, built with Python" width="880"></p>

<p align="center"><strong>Command-line tools for everyday development tasks, built with Python</strong></p>

<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/python-c3tools" alt="License"></a> <a href="https://github.com/conao3/python-c3tools/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-c3tools?style=flat" alt="GitHub stars"></a></p>

<p align="center"><a href="#installation">Installation</a> | <a href="#usage">Usage</a> | <a href="#development">Development</a> | <a href="#license">License</a></p>

<h1>c3tools</h1>

A collection of command-line utilities for everyday development tasks. Built with Python and Typer for a clean, intuitive interface.

## Features

- **JSON/YAML Processing** - Transform and query data using JMESPath expressions
- **String Manipulation** - Capitalize words from underscore- or delimiter-separated text
- **Random Generation** - Generate UUIDs and random character strings
- **OpenAPI Utilities** - Generate OpenAPI schemas from sample data

## Installation

```bash
pip install c3tools
```

Or install from source using Poetry:

```bash
git clone https://github.com/conao3/python-c3tools.git
cd python-c3tools
poetry install
```

## Usage

### JSON Processing

Convert JSON to JSON or YAML with optional JMESPath queries:

```bash
# Pretty print JSON
echo '{"name": "example"}' | c3tools json json

# Query with JMESPath
echo '{"items": [1, 2, 3]}' | c3tools json json --query "items[0]"

# Convert JSON to YAML
echo '{"name": "example"}' | c3tools json yaml

# Read a file and emit a compact JSON result
c3tools json json --input payload.json --query 'items' --compact
```

### YAML Processing

Convert YAML to JSON or YAML with optional JMESPath queries:

```bash
# Convert YAML to JSON
echo 'name: example' | c3tools yaml json

# Query YAML data
echo 'items: [1, 2, 3]' | c3tools yaml yaml --query "items"

# Read YAML from a file and emit compact JSON
c3tools yaml json -f config.yaml --compact
```

All four conversions read standard input by default. Use `--input PATH` (short `-f`) to read
a UTF-8 file, or pass `-` as the input path to read standard input explicitly. JSON output is
pretty-printed unless you pass `--compact`. Errors are reported on standard error, with a
nonzero exit status and no conversion result on standard output.

### String Transformation

Capitalize underscore-separated words with the legacy `camel` command, or split on hyphens,
underscores, and spaces with `pascal`:

```bash
# Capitalize underscore-separated words
printf '%s' 'hello_world' | c3tools string camel
# Output: HelloWorld

# Convert delimiter-separated words to PascalCase
printf '%s' 'hello-world' | c3tools string pascal
# Output: HelloWorld
```

### Random Generation

Generate random values:

```bash
# Generate a UUID
c3tools random uuid

# Generate random hex characters
c3tools random chars --length 16
c3tools random chars --length 8 --prefix "id_" --suffix "_v1"
```

### OpenAPI Schema Generation

Generate OpenAPI components from sample data:

```bash
# Generate response schema from JSON
echo '{"id": 1, "name": "test"}' | c3tools glams oas-response

# Parse a parameter to JSON Lines, then build the OpenAPI parameter schema
printf '%s\n' 'id: 42 // Identifier' |
  c3tools glams oas-parse-parameter |
  c3tools glams oas-parameter
```

## Requirements

- Python 3.11+
- Dependencies: typer, jmespath, pyyaml, jinja2, pydantic

## Development

```bash
# Install development dependencies
poetry install

# Run offline unit and CLI tests
make test

# Check tests, formatting, and lint
make check

# Format code
make format
```

## License

[Apache License 2.0](LICENSE)

## Author

Naoya Yamashita (conao3@gmail.com)
