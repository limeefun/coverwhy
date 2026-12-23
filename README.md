# CoverWhy

Did your Go tests improve, or did a file disappear from the report?

CoverWhy compares two Go text coverage profiles offline, ranks files by their
contribution to the overall change, and warns when the file lists differ.
Python 3.9+ with no third-party dependencies. No source checkout required.

[Download v0.1.0](https://github.com/shoubhitroy-create/coverwhy/archive/refs/tags/v0.1.0.zip) · [See the tests](https://github.com/shoubhitroy-create/coverwhy/actions/workflows/tests.yml) · [First contribution](https://github.com/shoubhitroy-create/coverwhy/issues/1)

## Try it

Extract the ZIP and open a terminal in the folder containing `coverwhy.py`.
On Windows you can replace `python` with `py`. On macOS or Linux use `python3` if needed.

    python coverwhy.py examples/base.out examples/head.out

    8/20 (40.00%) -> 8/10 (80.00%)  +40.000 pp
    File lists differ. Check build tags, package filters, renames and deletions.
      +40.000 pp  base-only 0/10 -> 0/0  app/db/db.go

The same eight statements were covered both times. Ten uncovered ones
disappeared. Check the test command before celebrating the improvement.
0/0 means no measured statements on that side.

## Compare two revisions

Run the first command on the baseline and the second on the proposed change.
Keep both output files outside your checkout. Use the same Go version,
build tags and package selection for each run.

    go test -coverprofile=../base.out ./...
    go test -coverprofile=../head.out ./...
    python coverwhy.py ../base.out ../head.out --json --strict-scope

Exit 0 means success. With --strict-scope, exit 1 flags different file lists,
including ordinary additions and deletions. Exit 2 indicates an input error.
JSON pairs are [covered statements, total statements]. File paths may reveal
private package names. Review before sharing.

If two profiles refer to the same files with different slash conventions,
opt in to separator normalization:

    python coverwhy.py ../base.out ../head.out --strict-scope --normalize-separators

This compares paths with backslashes replaced by forward slashes in both
profiles, including in the text and JSON output. Case and drive letters
remain unchanged; it does not resolve relative paths or rename files.
Exact matching remains the default because backslashes may be literal
characters in Unix filenames. If two different paths within either profile
normalize to the same path, CoverWhy reports an input error (exit 2)
rather than merging their statement counts.

## Reading the numbers

One percentage point (pp) is the difference between 40% and 41%.
For each file we subtract the baseline coverage fraction times its change
in statement count from its change in covered statements. Divide by the new
project statement total and multiply by 100. These contributions add up to
the overall change before rounding. Files with unchanged counts are omitted
unless present on just one side.

This is accounting, not proof of why a test ran. A rename appears as two
paths. Different blocks can have identical totals. An unchanged file list
does not guarantee equivalent builds. Use profiles from a single revision
per side. Exact duplicate ranges count once if any execution hit them.
Supports set, count and atomic modes. Empty measurements are rejected.

## Can you reproduce a misleading coverage change?

Try the same two revisions with and without a package filter. Did a package
drop out, or did the tests reach more code? [Share a small example](https://github.com/shoubhitroy-create/coverwhy/issues/new)
with the Go version, command, expected change and actual output. Replace
private paths and project names with placeholders before posting. No full
coverage report is needed.

## Contribute

Run `python -m unittest -v`. For a bug report include the command, expected
result and minimal anonymized profiles. Especially welcome are cases involving
build tags, generated files or multi-module workspaces. Add a regression test
with a fix. The repository workflow also creates two Go profiles for a smoke test.

## v0.1.0

Initial release candidate with file attribution, file-list checks and JSON.
MIT licensed.
