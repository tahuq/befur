# befur

befur is a command-line checker that scans robots.txt files for rules that crawlers will ignore and prints one line per problem.

Reads a robots.txt file and reports rules that sit outside a group, unknown fields and bad paths.

## Install

```sh
git clone https://github.com/tahuq/befur
cd befur
```

It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.txt
```

Pass several files at once, or `-` to read standard input. From your own code:

```python
from main import check

with open("sample.txt", encoding="utf-8") as f:
    for line, message in check(f.read()):
        print(line, message)
```

## What it checks

- An `Allow` or `Disallow` line before any `User-agent` line, which crawlers ignore.
- An unknown field name, often a typo such as `Dissallow`.
- A path that does not start with `/` or `*`, and a `Crawl-delay` that is not a number.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.txt` file in this repository prints:

```text
sample.txt:1: Disallow before any User-agent line is ignored
sample.txt:4: unknown field 'Dissallow'
sample.txt:5: path 'public/' should start with /
sample.txt:6: crawl-delay 'soon' is not a number
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when befur finds rules that crawlers will ignore in your robots.txt files, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. befur only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

RFC 9309 defines robots.txt rules as belonging to the user-agent group above them. Field names are case-insensitive, but a misspelled field is silently skipped. Crawl-delay is not part of RFC 9309, and some major crawlers ignore it. Paths are matched as prefixes, so a missing leading slash usually matches nothing.

## Limitations

It checks syntax only; it does not decide which crawler a rule applies to.

## License

MIT. See [LICENSE](LICENSE).
