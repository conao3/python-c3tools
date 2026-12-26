# Stage 2 independent review

Auditor commit `6b207621bc0cf80eb18a3b90061b17ecb725c49d`

5 survived, 1 disproved, 2 vetoed. Counts cover the eight numbered audit findings.

## 1. Endpoint derivation ignores field names (survived)

`cli/clitypes.py:84`

With summary='a', tags=[], endpoint='/test', params=[] and response={}, construction raised KeyError('Endpoint'). Providing endpoint_main='foo' worked, and the alias-only equivalent derived 'test'. CamelModel enables validate_by_name. The before-validator indexes only Endpoint when deriving the missing value. The glams oas test covers aliases and the _getData suffix only. Preserve explicit overrides and alias precedence.

## 2. Reference objects fail list validation (survived)

`cli/clitypes.py:63`

With Summary='a', Tags=[], Endpoint='/test' and Response={}, Params=[OasRefParameterType(ref='x')] raised ValidationError. Even feeding back the params list generated from 'dataRowNum: 10 // Rows' failed. The list guard excludes a declared union member that glams.oas renders as a reference. The operation test covers the string path. Limit the finding to typed instances, without assuming a new mapping format.

## 3. JSON key coercion loses data (survived)

`cli/_data.py:44`

Passing 1: number and "1": string on separate lines to yaml json --compact returned exit 0, empty stderr and {"1":"number","1":"string"}. json.loads retains only the second value. Both keys survive YAML parsing and the identity query. Both output modes use json.dumps, which coerces integer keys. The date and non-finite error tests miss collisions. Check the selected result recursively before output, preserving noncolliding conversions and queries that exclude the collision.

## 4. Redundant integer type check (survived)

`lib/openapi.py:8`

Successful int(arg) already produces an integer. Only the outer isinstance and restating comment are redundant. Keep the conversion and ValueError handling. gen_schema classified '0', '-1' and '42' as numbers, '1.0' and 'a' as strings and True as boolean. glams response and parameter tests require the numeric string behavior. No speed claim.

## 5. Double negation in keep_if (survived)

`lib/subr.py:12`

remove_if negates the lambda that already negates pred. A direct comprehension calls pred once per element in order, retaining the same objects. Keep both public functions and signatures. keep and the parameter list validator rely on this filtering. For list(range(1000)), outputs matched and the direct comprehension was 2.37x faster with bool and 1.69x with an even-number lambda (timeit, minimum of five runs of 1000 calls per variant). These are helper timings only.

## 6. Shared YAML formatting needs no extraction (disproved)

`cli/json.py:35, cli/yaml.py:16`

Each command has one default dump and echo expression. The sources differ, and json yaml -i uses ListIndentDumper and allow_unicode. Tests check list indentation, Unicode and conversion behavior. Extracting a helper for the shared options fixes no observed defect and offers no measured benefit. Preserve trailing newlines.

## 7. Public sequence helpers (vetoed)

`lib/subr.py:4-45`

Repository search found only keep and keep_if used outside subr in source, both in clitypes. lib/__init__.py imports subr. All eleven functions are public in the API snapshot, including identity, remove, some, every, find and their predicate helpers. No evidence establishes that downstream callers can lose those imports.

## 8. CLI package imports have observable effects (vetoed)

`cli/__init__.py:1-5`

Verified cli.app is cli.yaml.app and main.app registers random, json, yaml, glams and string. Importing the submodules populates the package attributes used by main.py. Dropping earlier imports risks startup and changing the last binding risks callers importing cli.app. No demonstrated registration bug.

## Verification

CPython 3.12.14 with locked runtime dependencies including Pydantic 2.14.4 and PyYAML 6.0.5. All 17 tests passed with PYTHONPATH=src python -B -m unittest discover -s tests. No sleeps or timeout victims found. No test reductions recommended.

## YAML loader (vetoed as a drop-in replacement)

Repeated the 10wh.md workload alternating AB and BA, starting with AB. All 3000 IDs matched in each run. Paired speedups were 4.90, 5.69, 4.23, 4.31, 4.99, 3.37, 4.49, 4.55, 2.54 and 3.71. Despite the speedup, yaml json --compact on [a,\tb] (literal tab after comma) changed from exit 1 with Invalid YAML input to exit 0 with ["a","b"]. A fallback for installations lacking LibYAML alone cannot preserve this behavior.

## CI cache (unverified)

ci.yml installs Poetry after setup-python and runs make check once on Python 3.14. Reusing a local environment on 3.12 omits runner cache transfer costs. No verified net CI win. Action tags match actions.lock. No workflow change needed.

WORKFLOW_ACTIONS_LOCK_NEEDED: no
