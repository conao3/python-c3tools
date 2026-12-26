import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from typer.testing import CliRunner

from c3tools.cli import clitypes
from c3tools.main import app


class CliTests(unittest.TestCase):
    def setUp(self):
        self.runner = CliRunner()

    def invoke(self, *args, stdin=None):
        return self.runner.invoke(app, list(args), input=stdin)

    def assert_success(self, result):
        self.assertEqual(result.exit_code, 0, result.output or str(result.exception))
        self.assertEqual(result.stderr, "")

    def assert_error(self, result, message):
        self.assertEqual(result.exit_code, 1, result.output or str(result.exception))
        self.assertEqual(result.stdout, "")
        self.assertIn(message, result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_pretty_json_keeps_existing_encoding_for_each_input_format(self):
        result = self.invoke("json", "json", stdin='{"name": "東京"}')
        self.assert_success(result)
        self.assertEqual(result.stdout, '{\n  "name": "\\u6771\\u4eac"\n}\n')

        result = self.invoke("yaml", "json", stdin="name: 東京\n")
        self.assert_success(result)
        self.assertEqual(result.stdout, '{\n  "name": "東京"\n}\n')

    def test_query_preserves_false_and_null(self):
        cases = (
            ("json", '{"enabled": false}', "enabled", "false\n"),
            ("yaml", "enabled: false", "missing", "null\n"),
        )
        for source, document, query, expected in cases:
            with self.subTest(source=source, query=query):
                result = self.invoke(source, "json", "--query", query, stdin=document)
                self.assert_success(result)
                self.assertEqual(result.stdout, expected)

    def test_files_and_queries_work_for_every_conversion(self):
        with TemporaryDirectory() as directory:
            docs = {"json": '{"names":["東京","Paris"]}', "yaml": "names: [東京, Paris]\n"}
            for source, contents in docs.items():
                path = Path(directory) / f"input file.{source}"
                path.write_text(contents, encoding="utf-8")
                for target in docs:
                    with self.subTest(source=source, target=target):
                        flag = "--input" if target == "json" else "-f"
                        result = self.invoke(
                            source,
                            target,
                            flag,
                            str(path),
                            "--query",
                            "names",
                            stdin="not the file",
                        )
                        self.assert_success(result)
                        load = json.loads if target == "json" else yaml.safe_load
                        self.assertEqual(load(result.stdout), ["東京", "Paris"])

    def test_explicit_dash_reads_stdin(self):
        result = self.invoke("yaml", "json", "-f", "-", stdin="answer: 42\n")
        self.assert_success(result)
        self.assertEqual(json.loads(result.stdout), {"answer": 42})

    def test_compact_outputs_keep_encoding_and_one_newline(self):
        cases = (
            ("json", '{"name":"東京","list":[1,2]}', '{"name":"\\u6771\\u4eac","list":[1,2]}\n'),
            ("yaml", "name: 東京\nlist: [1, 2]\n", '{"name":"東京","list":[1,2]}\n'),
        )
        for source, document, expected in cases:
            with self.subTest(source=source):
                result = self.invoke(source, "json", "--compact", stdin=document)
                self.assert_success(result)
                self.assertEqual(result.stdout, expected)

    def test_json_to_yaml_keeps_indent_list_alias(self):
        document = '{"items":["東京"]}'
        result = self.invoke("json", "yaml", "-i", stdin=document)
        self.assert_success(result)
        self.assertEqual(result.stdout, "items:\n  - 東京\n\n")
        result = self.invoke("json", "yaml", stdin=document)
        self.assert_success(result)
        self.assertEqual(yaml.safe_load(result.stdout), {"items": ["東京"]})
        self.assertIn("\n- ", result.stdout)

    def test_missing_file_and_invalid_utf8(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            result = self.invoke("json", "json", "-f", str(path))
            self.assert_error(result, "Could not read input")
            path.write_bytes(b"\xff")
            result = self.invoke("json", "json", "-f", str(path))
            self.assert_error(result, "Could not decode input")

    def test_parse_errors_do_not_pollute_stdout(self):
        for source, document in (("json", "["), ("yaml", "items: [1, 2")):
            with self.subTest(source=source):
                result = self.invoke(source, "yaml", stdin=document)
                self.assert_error(result, f"Invalid {source.upper()} input")

    def test_query_parse_and_runtime_errors_use_stderr(self):
        for query in ("items[", "length(number)"):
            with self.subTest(query=query):
                result = self.invoke("yaml", "json", "--query", query, stdin="number: 42")
                self.assert_error(result, "Invalid JMESPath query")

    def test_yaml_only_data_reports_json_encoding_error(self):
        result = self.invoke("yaml", "json", stdin="date: 2026-01-01\n")
        self.assert_error(result, "Could not represent result as JSON")

    def test_colliding_json_keys_are_rejected(self):
        for document in ('1: a\n"1": b\n', 'items:\n  - {true: a, "true": b}\n'):
            for options in ((), ("--compact",)):
                with self.subTest(document=document, options=options):
                    result = self.invoke("yaml", "json", *options, stdin=document)
                    self.assert_error(result, "Could not represent result as JSON")

    def test_noncolliding_keys_and_queries_still_convert_to_json(self):
        cases = (
            ("@", "1: a\nnull: b\n", '{"1":"a","null":"b"}\n'),
            ("ok", 'bad: {1: a, "1": b}\nok: 2\n', "2\n"),
        )
        for query, document, expected in cases:
            with self.subTest(query=query):
                result = self.invoke("yaml", "json", "--compact", "--query", query, stdin=document)
                self.assert_success(result)
                self.assertEqual(result.stdout, expected)

    def test_oas_input_derives_endpoint_main_from_alias_or_field_name(self):
        common = {"summary": "a", "tags": [], "params": [], "response": {}}
        cases = (
            ({"endpoint": "/test_getData"}, "test"),
            ({"Endpoint": "/test"}, "test"),
            ({"Endpoint": "/alias", "endpoint": "/name"}, "alias"),
            ({"endpoint": "/test", "endpoint_main": "custom"}, "custom"),
        )
        for fields, expected in cases:
            with self.subTest(fields=fields):
                value = clitypes.OasInputType(**common, **fields)
                self.assertEqual(value.endpoint_main, expected)
                self.assertEqual(value.endpoint, fields.get("Endpoint", fields.get("endpoint")))

    def test_oas_input_accepts_reference_instances_but_not_mappings(self):
        common = {"Summary": "a", "Tags": [], "Endpoint": "/test", "Response": {}}
        params = clitypes.OasInputType(
            **common, Params="id: 1 // ID\ndataRowNum: 10 // Rows"
        ).params
        self.assertIsInstance(params[1], clitypes.OasRefParameterType)
        self.assertEqual(clitypes.OasInputType(**common, Params=params).params, params)
        with self.assertRaises(ValueError):
            clitypes.OasInputType(**common, Params=[{"ref": "x"}])

    def test_glams_parameter_parser_emits_json_lines_that_feed_schema_generation(self):
        result = self.invoke(
            "glams",
            "oas-parse-parameter",
            stdin="id: 42 // 識別子\n\nlabel: // display name\n",
        )
        self.assert_success(result)
        params = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(
            params,
            [
                {"name": "id", "example": "42", "description": "識別子", "required": False},
                {
                    "name": "label",
                    "example": None,
                    "description": "display name",
                    "required": False,
                },
            ],
        )
        self.assertIn("識別子", result.stdout)

        result = self.invoke("glams", "oas-parameter", stdin=result.stdout)
        self.assert_success(result)
        schemas = json.loads(result.stdout)["parameters"]
        self.assertEqual([param["name"] for param in schemas], ["id", "label"])
        self.assertEqual([param["schema"]["type"] for param in schemas], ["number", "string"])

    def test_glams_parameter_parser_reports_line_without_partial_output(self):
        result = self.invoke(
            "glams", "oas-parse-parameter", stdin="id: 42 // ID\n\nnot a parameter\n"
        )
        self.assert_error(result, "Line 3: Invalid parameter")

    def test_openapi_distinguishes_booleans_from_numbers(self):
        result = self.invoke(
            "glams",
            "oas-response",
            stdin='{"yes":true,"no":false,"count":1,"ratio":1.5,"legacy":"42","list":[false]}',
        )
        self.assert_success(result)
        self.assertEqual(
            json.loads(result.stdout)["properties"],
            {
                "yes": {"type": "boolean"},
                "no": {"type": "boolean"},
                "count": {"type": "number"},
                "ratio": {"type": "number"},
                "legacy": {"type": "number"},
                "list": {"type": "array", "items": {"type": "boolean"}},
            },
        )

    def test_non_finite_numbers_are_rejected_in_json_output(self):
        cases = (("yaml", "value: .nan"), ("yaml", "value: -.inf"), ("json", '{"value": 1e999}'))
        for source, document in cases:
            with self.subTest(source=source, document=document):
                result = self.invoke(source, "json", stdin=document)
                self.assert_error(result, "Could not represent result as JSON")

    def test_query_evaluation_errors_use_stderr(self):
        for query in ("items[::0]", "to_number(date)"):
            with self.subTest(query=query):
                result = self.invoke(
                    "yaml", "json", "--query", query, stdin="items: [1]\ndate: 2026-01-01\n"
                )
                self.assert_error(result, "Invalid JMESPath query")

    def test_random_chars_length(self):
        result = self.invoke(
            "random", "chars", "--length", "8", "--prefix", "a_", "--suffix", "_z"
        )
        self.assert_success(result)
        self.assertRegex(result.stdout, r"\Aa_[0-9a-f]{8}_z\n\Z")

        result = self.invoke("random", "chars", "--length", "-1")
        self.assertEqual(result.exit_code, 2)
        self.assertEqual(result.stdout, "")

    def test_glams_oas_generates_openapi_operation(self):
        document = """\
Summary: List users
Tags: [users]
Endpoint: {endpoint}
Params: |
  id: 42 // Identifier *必須
  label: // Display name
  dataRowNum: 10 // Rows
Response: {{id: 1}}
"""
        for endpoint in ("/user_list_getData", "/user_list"):
            with self.subTest(endpoint=endpoint):
                result = self.invoke("glams", "oas", stdin=document.format(endpoint=endpoint))
                self.assert_success(result)
                output = json.loads(result.stdout)
                operation = output["paths"][endpoint]["get"]
                self.assertEqual(operation["summary"], "List users")
                self.assertEqual(operation["tags"], ["users"])
                self.assertEqual(
                    operation["parameters"],
                    [
                        {
                            "schema": {"type": "number"},
                            "in": "query",
                            "name": "id",
                            "description": "Identifier",
                            "required": True,
                        },
                        {
                            "schema": {"type": "string"},
                            "in": "query",
                            "name": "label",
                            "description": "Display name",
                        },
                        {"$ref": "#/components/parameters/dataRowNum"},
                    ],
                )
                content = operation["responses"]["200"]["content"]["application/json"]
                self.assertEqual(content["schema"], {"$ref": "#/components/schemas/UserList"})
                self.assertEqual(list(output["components"]["schemas"]), ["UserList"])
