# pair-design

질문과 답으로 시스템을 함께 설계하는 Claude Code 스킬입니다. Claude가 실패 상황을 하나씩 내면 여러분이 대처를 답합니다. 그다음에 Claude가 원리를 설명하고, 실행으로 확인하고, 기록합니다.

[English](README.md)

## 스킬

| 스킬 | 하는 일 |
|---|---|
| `pair-design` | 실패 상황 하나를 묻고, 답을 판단하고, 전략이 있을 때와 없을 때를 SQL, 시뮬레이션, 계산으로 비교하고, 비교 그림과 설계 노트를 남김 |

## 설치

```bash
claude plugin marketplace add SeokRae/pair-design
claude plugin install pair-design@pair-design
```

## 쓰는 법

`/pair-design:pair-design`으로 부르거나 "도서관 예약 시스템 설계 같이 해 보자"처럼 요청합니다. 스킬 설명을 보고 모델이 부를지 정하므로, 자동 호출은 보장되지 않습니다. "이 설계 이어서"라고 하면 멈춘 곳부터 잇습니다.

1. 다룰 시스템을 고릅니다. 새 시스템과 이미 만든 시스템 모두 됩니다.
2. Claude가 실패 상황을 하나 내면 대처를 답합니다. 모르면 "모르겠어"라고 합니다.
3. Claude가 답을 판단하고, 원리와 잃는 것을 설명하고, 실행해서 확인합니다.
4. 모듈이 끝나면 노트와 그림을 저장소에 옮깁니다.

## 만들어지는 것

| 결과물 | 위치 |
|---|---|
| 진행 기록, 작성 중인 노트, 그림 스크립트, 확인 스크립트 | `~/.local/state/pair-design/{시스템}/` |
| 설계 노트와 그림 | 처음에 한 번 묻는 위치. 기본값은 `docs/design/` |
| 전략 비교 그림 | SVG. Obsidian Vault(`.obsidian` 폴더가 있는 곳)에서는 압축하지 않은 JSON의 `.excalidraw.md`도 만듦 |

Issue, 브랜치, PR은 그 저장소의 규칙을 따릅니다. 규칙이 없으면 파일만 씁니다. 머지는 매번 묻습니다.

## 필요한 것

- `python3` (표준 라이브러리만 씀)
- 선택: 그림을 PNG로 볼 `rsvg-convert` 같은 변환 도구
- 선택: SQL 확인에 쓸 Docker. 없으면 SQL 확인은 "미확인"으로 적음
- 선택, Vault에서만: `obsidian` 명령줄 도구와 Excalidraw 플러그인

## 한계

- 지금까지 써 본 설계 사례가 적습니다.
- [evals](evals/README.md)의 대화 시험을 돌리지 않았습니다.
- 시뮬레이션은 넣은 규칙만 보여 줍니다. 실제 시스템을 시험하지 않습니다.
- 이미 있는 `.excalidraw.md`를 읽어 고치지 못합니다. 그림은 스크립트로 다시 만듭니다.
- `.excalidraw.md` 결과를 Obsidian에서 열어 확인하지 않았습니다.

## 개발

```bash
python3 scripts/validate-structure.py
claude plugin validate .
```

## 라이선스

MIT
