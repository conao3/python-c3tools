# Stage 1 audit

Full review of all 18 source modules and tests/test_cli.py at 3361dac7da601060eeba99c67f422b5ed9a71d56. Locations are relative to src/c3tools. Stage 1 findings await independent review.

All 17 tests exercise observable behavior. No unconditional passes, fixed sleeps or victim processes. The two query error loops exercise different failure modes. No confirmed dead legacy paths. The camel command and numeric string inference have documented or tested behavior.

## 1. bug (cli/clitypes.py:84)

OasInputType(summary='a', tags=[], endpoint='/test', params=[], response={}) raises KeyError('Endpoint') despite validate_by_name=True. The pre-validator only reads the alias when deriving endpoint_main.

## 2. bug (cli/clitypes.py:63)

With Summary='a', Tags=[], Endpoint='/test' and Response={}, Params=[OasRefParameterType(ref='x')] raises ValidationError. The list pre-validator excludes the reference type declared in the union.

## 3. bug (cli/_data.py:44)

Passing YAML `1: number` and `"1": string` on separate lines to `yaml json` succeeds with two JSON keys named `1`. Loading the result with json.loads loses the first value.

## 4. repeated comment (lib/openapi.py:8)

The int parsing comment restates the conversion. Successful int(arg) already returns an int, so the isinstance check adds no information.

## 5. redundant wrapper (lib/subr.py:12)

keep_if negates the predicate before remove_if negates it again. A direct filtering comprehension expresses the same predicate.

## 6. duplicate logic (cli/json.py:35, cli/yaml.py:16)

Both default YAML output paths call typer.echo on yaml.dump with sort_keys=False and indent=2. Preserve the separate list indentation mode and trailing newline behavior.

## 7. unused internally (lib/subr.py:4-45)

identity, remove, some, every and find have no internal callers. Only the latter three use some_if, every_if and find_if respectively. Public imports remain possible. External use is unknown.

## 8. shadowed export (cli/__init__.py:1-5)

Five imports assign app to the same name. Only the YAML app survives there. main.py relies on all five module imports for registration, so dropping the imports would break startup.
