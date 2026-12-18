# ADR 0001: Publication of the IPPcode23 toolchain

- Status: accepted
- Date: 2026-12-18
- Deciders: René Češka (owner), assisted migration tooling

## Context

Two private repositories contain the original 2023 university assignments
for the IPP course (FIT VUT):

- `nod3zer0/ipp_proj_1` — IPPcode23 parser written in PHP (`parse.php`),
  plus the assignment PDF, Czech implementation notes (`readme1.md`,
  `FSM.md`), test logs (`log.txt`, `log2.txt`) and a sample program.
- `nod3zer0/ipp_proj2` — IPPcode23 interpreter written in Python
  (`interpret.py`), plus Czech implementation notes (`readme2.md`), a UML
  image, a sample XML file and extension notes (`rozsireni`).

The owner decided to publish a combined, cleaned-up repository
(`ippcode23-toolchain`) and confirmed that all contributors approved the
public migration and licensing the code AGPL-3.0-only.

## Decisions

1. **Combine both components in one repository.** The parser and the
   interpreter form a natural pipeline (source → XML → execution). They
   live under `bin/` with a small bash driver `bin/ipp23` that chains the
   two stages. The components' logic was **not** re-engineered: the code
   is preserved as written, minus the changes listed below, so that the
   published code stays a faithful representation of the original work.
2. **Language semantics preserved.** No behaviour-changing edits were made
   to the parser or interpreter beyond:
   - removing the university-header docstrings/comments (logins, course
     references) from the sources;
   - no other functional changes; known quirks (for example the parser
     accepting variable names with `-`, the interpreter's `DIV` stack
     variant checking the wrong operand for zero) are documented in the
     README limitations rather than "fixed", to keep the published code
     faithful to the original.
3. **Removed non-code artifacts.** The assignment PDF (`ipp23spec.pdf`),
   test logs, university-specific documentation with the student login,
   binaries/images from the original repos, and the Czech implementation
   notes are not republished. The Czech `--help` text embedded in
   `parse.php` remains, since it is part of the program behaviour.
4. **License: AGPL-3.0-only.** No project license existed in the original
   repositories; the owner chose AGPL-3.0-only and confirmed contributor
   approval. The full license text ships as `LICENSE`.
5. **Fresh history.** The new repository starts from a single initial
   commit; the original Git histories (with their working messages and
   possibly identifying metadata) are not carried over.
6. **Tests and CI.** A Python test runner (`tests/run_tests.py`) covers the
   parser (accept/reject with exit codes 21/22/23), the interpreter
   (order handling, structural validation, runtime error codes 31–58) and
   the end-to-end pipeline with recorded expected output. CI runs the same
   suite for both the PHP and Python paths on multiple versions.
7. **Documentation.** An English README documents the pipeline, usage,
   limitations and structure; a static SVG diagram shows the
   parser→XML→interpreter flow; example programs with real output are
   included in `examples/`.

## Consequences

- The published repository is self-contained and does not reference the
  assignment specification; users rely on the README and examples.
- Extension-only programs (stack/float opcodes) cannot be parsed by
  `bin/parse.php`; this limitation is documented, and such programs must
  be given to the interpreter as XML.
- Any future semantic fixes should be deliberate and documented, keeping
  the "close to the original" principle visible in the history.
