#!/usr/bin/env python3
"""Test runner for the ippcode23-toolchain.

Runs three groups of checks:
  parser     - parse.php accepts valid sources and rejects invalid ones
               with the IPPcode23 parser exit codes (21/22/23).
  interpreter- interpret.py executes pre-parsed XML programs and rejects
               invalid XML with IPPcode23 interpreter exit codes (31-58).
  e2e        - the full parser->XML->interpreter pipeline through bin/ipp23
               reproduces the recorded stdout of each example/case.

Cases live in tests/cases/. A case is "positive" if it has an expected
.stdout file; a case whose name starts with "bad-" is expected to fail.

Usage: python3 tests/run_tests.py [--php BIN] [--quiet]
Exit code 0 when all checks pass, 1 otherwise.
"""
import argparse
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, "tests", "cases")
PARSE = os.path.join(ROOT, "bin", "parse.php")
INTERPRET = os.path.join(ROOT, "bin", "interpret.py")
DRIVER = os.path.join(ROOT, "bin", "ipp23")

# Exit codes of the reference IPP project (subset relevant for tests).
PARSER_CODES = {"header": 21, "opcode": 22, "syntax": 23}
INTERPRET_CODES = {
    "xml": 31, "structure": 32, "semantic": 32, "operands": 53,
    "label": 52, "frame": 55, "value": 56, "divzero": 57,
}


class Check:
    def __init__(self, group, name, passed, detail=""):
        self.group, self.name, self.passed, self.detail = group, name, passed, detail


def php_cmd(php_bin):
    return [php_bin, PARSE]


# The parse.php script needs the simplexml/dom extensions; expose the
# extension-loading flags through PHP_FLAGS (CI passes them explicitly).
PHP_FLAGS = os.environ.get("PHP_FLAGS", "")
def php_cmd(php_bin):
    cmd = [php_bin] + (PHP_FLAGS.split() if PHP_FLAGS else []) + [PARSE]
    return cmd


def run_parser(php_bin, source):
    with open(source, "rb") as fh:
        return subprocess.run(php_cmd(php_bin), stdin=fh,
                              capture_output=True, timeout=30)


def run_interpreter(xml_path, stdin_bytes=b"", input_file=None):
    cmd = [sys.executable, INTERPRET, "--source", xml_path]
    if input_file is not None:
        cmd += ["--input", input_file]
        return subprocess.run(cmd, capture_output=True, timeout=30)
    return subprocess.run(cmd, input=stdin_bytes, capture_output=True, timeout=30)


def case_sources():
    return sorted(f for f in os.listdir(CASES) if f.endswith(".src"))


def parser_tests(php_bin):
    checks = []
    for src in case_sources():
        name = src[:-4]
        res = run_parser(php_bin, os.path.join(CASES, src))
        if name.startswith("bad-"):
            # Negative case: either the parser rejects it (21/22/23) or the
            # program parses and the interpreter fails at run time (>= 31).
            ok = res.returncode in (21, 22, 23)
            if res.returncode == 0:
                with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as fh:
                    fh.write(res.stdout)
                    xml_path = fh.name
                interp = run_interpreter(xml_path)
                os.unlink(xml_path)
                ok = 31 <= interp.returncode <= 58
                detail = (f"parse=0 interp_exit={interp.returncode}")
            else:
                detail = f"parse_exit={res.returncode}"
            checks.append(Check("parser", name, ok, detail))
        else:
            checks.append(Check("parser", name, res.returncode == 0,
                                f"exit={res.returncode} stderr={res.stderr.decode()!r}"))
    # targeted negative checks beyond the corpus
    for label, code, snippet in [
        ("empty-header", PARSER_CODES["header"], b"DEFVAR GF@a\n"),
        ("unknown-opcode", PARSER_CODES["opcode"],
         b".ippcode23\nFROBNICATE GF@a\n"),
        ("bad-label-syntax", PARSER_CODES["syntax"],
         b".ippcode23\nLABEL 9lives\n"),
        ("bad-int-literal", PARSER_CODES["syntax"],
         b".ippcode23\nWRITE int@12x3\n"),
        ("trailing-args", PARSER_CODES["syntax"],
         b".ippcode23\nDEFVAR GF@a GF@b\n"),
    ]:
        with tempfile.NamedTemporaryFile(suffix=".src", delete=False) as fh:
            fh.write(snippet)
            path = fh.name
        res = run_parser(php_bin, path)
        os.unlink(path)
        checks.append(Check("parser", label, res.returncode == code,
                            f"exit={res.returncode}"))
    return checks


def interpreter_tests():
    checks = []
    with tempfile.TemporaryDirectory() as tmp:
        # valid program, custom order attributes are honoured
        xml = """<?xml version="1.0" encoding="UTF-8"?>
<program language="IPPcode23">
  <instruction order="3" opcode="WRITE"><arg1 type="int">2</arg1></instruction>
  <instruction order="1" opcode="WRITE"><arg1 type="int">1</arg1></instruction>
</program>
"""
        path = os.path.join(tmp, "order.xml")
        with open(path, "w") as fh:
            fh.write(xml)
        res = run_interpreter(path)
        checks.append(Check("interpreter", "order-attributes",
                            res.returncode == 0 and res.stdout == b"12",
                            f"exit={res.returncode} out={res.stdout!r}"))
        # interpreter-side structural errors
        for label, code, body in [
            ("bad-xml", INTERPRET_CODES["xml"], "<program><instruction"),
            ("bad-language", INTERPRET_CODES["structure"],
             '<program language="IPPcode24"></program>'),
            ("bad-opcode", INTERPRET_CODES["structure"],
             '<program language="IPPcode23">'
             '<instruction order="1" opcode="FROB"><arg1 type="int">1</arg1>'
             "</instruction></program>"),
            ("bad-argcount", INTERPRET_CODES["structure"],
             '<program language="IPPcode23">'
             '<instruction order="1" opcode="DEFVAR"></instruction>'
             "</program>"),
            ("bad-undefined-var", 54,
             '<program language="IPPcode23">'
             '<instruction order="1" opcode="WRITE">'
             '<arg1 type="var">GF@a</arg1></instruction></program>'),
        ]:
            path = os.path.join(tmp, label + ".xml")
            with open(path, "w") as fh:
                fh.write(body)
            res = run_interpreter(path)
            checks.append(Check("interpreter", label, res.returncode == code,
                                f"exit={res.returncode}"))
    return checks


def e2e_tests(php_bin, driver):
    checks = []
    env = dict(os.environ, PHP_BIN=php_bin)
    for src in case_sources():
        name = src[:-4]
        expected_out = os.path.join(CASES, name + ".out")
        if not os.path.exists(expected_out):
            continue  # negative cases only need parse/interp exit codes
        with open(expected_out, "rb") as fh:
            expected = fh.read()
        input_file = os.path.join(CASES, name + ".in")
        cmd = [driver]
        if os.path.exists(input_file):
            cmd += ["--input", input_file]
        cmd.append(os.path.join(CASES, src))
        res = subprocess.run(cmd, capture_output=True, timeout=60, env=env)
        checks.append(Check("e2e", name,
                            res.returncode == 0 and res.stdout == expected,
                            f"exit={res.returncode} out={res.stdout!r} "
                            f"err={res.stderr.decode()!r}"))
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--php", default="php", help="php binary to use")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    checks = (parser_tests(args.php) + interpreter_tests()
              + e2e_tests(args.php, DRIVER))
    failed = [c for c in checks if not c.passed]
    if not args.quiet or failed:
        for c in checks:
            status = "PASS" if c.passed else "FAIL"
            print(f"[{status}] {c.group}/{c.name} {c.detail}")
    print(f"{len(checks) - len(failed)}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
