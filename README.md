# ippcode23-toolchain

A two-stage toolchain for the educational assembly-like language
**IPPcode23**: a PHP parser that converts IPPcode23 source code into an XML
representation, and a Python 3 interpreter that executes that XML.

The project was originally developed in 2023 by René Češka as two separate
university assignments (a parser and an interpreter for the FIT VUT course
IPP). This repository combines the two components into a single toolchain,
adds tests, CI, documentation and a driver script, and republishes them
under AGPL-3.0-only with the author's consent. The implementation logic was
kept close to the original; the only source changes are the removal of the
university header comments and small compatibility fixes described below.

## Pipeline

```
IPPcode23 source ──> bin/parse.php ──> XML ──> bin/interpret.py ──> stdout
      (text)            (PHP 8.1+)            (Python 3)
```

![Pipeline diagram](docs/pipeline.svg)

1. **Parser (`bin/parse.php`)** reads IPPcode23 source code from stdin,
   checks the header, opcodes and operand syntax, and prints the XML
   representation of the program to stdout. On a lexical or syntax error it
   exits with code 21 (bad/missing header), 22 (unknown/bad opcode) or 23
   (other lexical/syntax error).
2. **Interpreter (`bin/interpret.py`)** loads the XML (from a file given by
   `--source`, or stdin), validates its structure, sorts instructions by
   their `order` attribute, and executes them. Program input for the `READ`
   instruction comes from `--input FILE` or stdin. Runtime errors exit with
   codes 31–58 (e.g. 32 invalid XML structure, 52 semantic error, 53 wrong
   operand types, 54 undefined variable, 55 undefined frame, 56 missing
   value, 57 division by zero, 58 invalid string operation).

### Supported language features

- All base IPPcode23 instructions: `MOVE`, `CREATEFRAME`, `PUSHFRAME`,
  `POPFRAME`, `DEFVAR`, `CALL`, `RETURN`, `PUSHS`, `POPS`, `ADD`, `SUB`,
  `MUL`, `IDIV`, `LT`, `GT`, `EQ`, `AND`, `OR`, `NOT`, `INT2CHAR`,
  `STRI2INT`, `READ`, `WRITE`, `CONCAT`, `STRLEN`, `GETCHAR`, `SETCHAR`,
  `TYPE`, `LABEL`, `JUMP`, `JUMPIFEQ`, `JUMPIFNEQ`, `EXIT`, `DPRINT`,
  `BREAK`.
- Interpreter-side extensions: stack instructions (`ADDS`, `SUBS`, `MULS`,
  `IDIVS`, `LTS`, `GTS`, `EQS`, `ANDS`, `ORS`, `NOTS`, `INT2CHARS`,
  `STRI2INTS`, `JUMPIFEQS`, `JUMPIFNEQS`, `CLEARS`) and float instructions
  (`INT2FLOAT`, `FLOAT2INT`, `INT2FLOATS`, `FLOAT2INTS`), plus the `DIV`
  variant. Frames `GF`, `TF` and `LF` and literal types `int`, `string`,
  `bool`, `nil` (and `float` for the interpreter) are supported.
- **Parser limitation:** the parser only accepts the base instruction set
  listed above. Programs that use the stack/float *extensions* must be fed
  to the interpreter as XML directly (or via a parser extended with those
  opcodes); `WRITE float@...` literals likewise cannot be parsed by
  `bin/parse.php`.

## Usage

Requirements: PHP ≥ 8.1 CLI with the `dom`/`simplexml`/`xml` extensions,
and Python ≥ 3.10 (the interpreter uses `match`/`case`).

The recommended entry point is the driver script, which runs the parser and
pipes its XML output into the interpreter:

```console
$ bin/ipp23 examples/counter.src
2\4\6\8\10\done

$ printf '10\n3\n' > input.txt
$ bin/ipp23 --input input.txt examples/arithmetic.src
13
30
3
7
```

You can also run both stages by hand. This is useful for inspecting the
intermediate XML, and it is the only way to run programs that use the
interpreter-only extensions:

```console
$ php bin/parse.php < examples/counter.src > program.xml
$ python3 bin/interpret.py --source program.xml
2\4\6\8\10\done
```

Both components also accept `--help` for their exact command-line
contracts. Exit codes follow the IPP assignment specification (10 for CLI
errors, 21–23 parser, 31–58 interpreter).

## Example

`examples/counter.src` (IPPcode23 source):

```
.ippcode23
# Counts by twos up to five using a label loop.
DEFVAR GF@counter
DEFVAR GF@result
MOVE GF@counter int@0
MOVE GF@result int@0
LABEL loop
JUMPIFEQ end GF@counter int@5
ADD GF@result GF@result int@2
WRITE GF@result
WRITE string@\092
ADD GF@counter GF@counter int@1
JUMP loop
LABEL end
WRITE string@done
```

Parsed XML (excerpt of `php bin/parse.php < examples/counter.src`):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<program language="IPPcode23">
  <instruction order="1" opcode="DEFVAR">
    <arg1 type="var">GF@counter</arg1>
  </instruction>
  <instruction order="3" opcode="MOVE">
    <arg1 type="var">GF@counter</arg1>
    <arg2 type="int">0</arg2>
  </instruction>
  <!-- ... -->
  <instruction order="5" opcode="JUMPIFEQ">
    <arg1 type="label">end</arg1>
    <arg2 type="var">GF@counter</arg2>
    <arg3 type="int">5</arg3>
  </instruction>
</program>
```

Interpreting it prints `2\4\6\8\10\done` (the `\092` escape becomes a
literal backslash). See `examples/` for the full set of demo programs and
`tests/cases/` for the corpus used by the test suite.

## Implementation structure

```
bin/
  parse.php        IPPcode23 -> XML parser (single Parser class; the
                   instruction switch maps each opcode to its operand
                   schema, parse_var/parse_symb validate operands with
                   regexes defined in the constructor)
  interpret.py     XML interpreter (Framing manages GF/TF/LF and labels,
                   frame holds variables, Stack backs the PUSHS/POPS
                   family, one _<opcode> method per instruction, a
                   validator class checks the XML structure)
  ipp23            bash driver wiring parser -> interpreter
examples/          demo programs (source files)
tests/
  run_tests.py     parser / interpreter / end-to-end checks
  cases/           .src programs, optional .in input and .out stdout files
docs/
  pipeline.svg     pipeline diagram
  adr/0001-publication.md   publication decisions
```

## Tests and checks

```console
$ python3 tests/run_tests.py --php php
```

The runner executes three groups: parser acceptance/rejection (including
the 21/22/23 error codes), interpreter behaviour on crafted XML (ordering
by `order`, structural validation, runtime error codes), and end-to-end
runs of `bin/ipp23` against recorded expected output. All 29 checks pass
locally with PHP 8.5 and Python 3.14; CI (`.github/workflows/ci.yml`)
runs the same suite on PHP 8.1–8.3 and Python 3.11–3.13.

## Limitations

- The parser does not accept the stack/float extension opcodes; such
  programs must be supplied to the interpreter as XML (see above).
- `parse.php` splits lines on whitespace and `#` (comments), following the
  IPPcode23 rules; escape sequences inside string literals are limited to
  `\0NN` octal form, as in the original assignment.
- Error messages are printed to stderr in English/they mirror the original
  implementation; the `--help` text of `parse.php` remains in Czech, as it
  was produced for the original course assignment.
- `BREAK` is parsed but only recognised as a no-op by the interpreter.
- No static type checking beyond operand-type checks at runtime.

## Authors and attribution

- **René Češka** (`xceska06`, GitHub [@nod3zer0](https://github.com/nod3zer0))
  — author of both original components (parser and interpreter) and of
  this combined toolchain.
- IPPcode23 is an educational language of the **IPP course at Faculty of
  Information Technology, Brno University of Technology**; the language
  specification is not included in this repository.

## License

This project is licensed under the **GNU Affero General Public License
v3.0 only** (`LICENSE`). All former rights holders approved the public
release under this license.
