# 전략 비교 그림

모듈마다 그림 한 장이고, 상황 하나가 한 줄이다. 파일 이름은 `{시스템}-전략-{모듈}`로 짓는다. 결과는 SVG이고, Obsidian Vault(`.obsidian` 폴더가 있는 저장소)에서 실행하면 `.excalidraw.md`도 만든다.

아래 코드를 작업 폴더의 `diagrams/`에 파일로 두고, `PYTHONPATH="{스킬 폴더}/scripts" python3 {파일}.py`로 실행한다. 스킬 폴더는 `SKILL.md`가 있는 폴더다. Vault에 옮길 때는 Vault 안에서 다시 실행한다.

```python
from pathlib import Path

from compare import *

d = Board('lib', '도서관 알림 전략: 알림이 두 번 가지 않는다', '왼쪽은 전략이 없을 때, 오른쪽은 전략이 막는 지점입니다.')
d.row('응답이 오지 않는다',
      '실패로 보면', '한 회원이 두 통을 받는다',
      lambda x, y: d.chain(x, y + 22, [(150, '응답 없음', WARN), (150, '새 번호로\n다시 보냄', BAD)]),
      '"모름"으로 두고 조회하면', '한 통만 나간다',
      lambda x, y: d.chain(x, y + 22, [(150, '응답 없음', WARN), (150, '번호로 조회', INFO), (150, 'SENT 기록', GOOD)]))
d.save(Path(__file__).with_name('library-전략-알림'))
```

- 한쪽 칸에서 쓸 수 있는 넓이는 가로 573, 세로 104다. `chain`으로 부족하면 `box`, `arrow`, `text`로 직접 놓는다.
- 색의 뜻을 고정한다: `BAD` 잘못된 결과, `WARN` 원인, `INFO` 입력과 조회, `GOOD` 막은 결과, `PLAIN` 중간 단계, `MUTED` 상관없는 것.
- 칸 아래 문장은 결과를 쓴다. 전략 이름이 아니라 "회원이 두 통을 받는다"처럼 쓴다.
- 그림을 만든 스크립트는 작업 폴더의 `diagrams/`에 남긴다. 줄을 더할 때는 그 스크립트를 고쳐 전체를 다시 만든다. 스크립트가 없으면 전체 그림을 만드는 스크립트를 새로 쓴다.
- `save`는 글자가 상자를 넘치면 그 글자를 알리고 1로 끝난다. 통과해도 `rsvg-convert -w 1300 {파일}.svg -o {파일}.png`로 바꿔 눈으로 본다. `rsvg-convert`가 없으면 다른 변환 도구를 쓰고, 도구가 없으면 "미확인"이라고 적는다.
