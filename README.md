# pair-design

A Claude Code skill for designing a system by question and answer. Claude raises one failure situation at a time, you say how to handle it, and only then does Claude explain the principle, check it by running something, and record it.

[한국어](README.ko.md)

The skill text, its questions and the documents it writes are in Korean.

## Skills

| Skill | What it does |
|---|---|
| `pair-design` | Asks one failure situation, judges your answer, compares the strategy with and without it (SQL, simulation or calculation), draws a comparison diagram and records a design note |

## Install

```bash
claude plugin marketplace add SeokRae/pair-design
claude plugin install pair-design@pair-design
```

## Use

Call it with `/pair-design:pair-design`, or just ask, for example "도서관 예약 시스템 설계 같이 해 보자". The model decides whether to call a skill from its description, so an automatic call is not guaranteed. "이 설계 이어서" resumes an earlier design.

## What it produces

| Output | Where |
|---|---|
| Progress, draft note, diagram scripts, verification scripts | `~/.local/state/pair-design/{system}/` |
| Design note and diagrams | A location asked once at the start, `docs/design/` by default |
| Comparison diagram | SVG. Inside an Obsidian Vault (a folder with `.obsidian`) also `.excalidraw.md` with uncompressed JSON |

Issues, branches and pull requests follow the rules of your repository. Without such rules the skill only writes files. It asks before every merge.

## Requirements

- `python3` (standard library only)
- Optional: `rsvg-convert` or another converter to look at diagrams as PNG
- Optional: Docker for SQL checks. Without it SQL checks are reported as `미확인` (not verified)
- Optional, Vault only: the `obsidian` command line tool and the Excalidraw plugin

## Limits

- The skill has been used on few designs so far.
- The conversation tests in [evals](evals/README.md) have not been run.
- Simulations show only the rules that were put into them. They do not test your real system.
- It cannot read an existing `.excalidraw.md`. Diagrams are rebuilt from their scripts.
- The `.excalidraw.md` output has not been opened in Obsidian.

## Development

```bash
python3 scripts/validate-structure.py
claude plugin validate .
```

## License

MIT
