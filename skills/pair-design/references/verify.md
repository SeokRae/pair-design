# 확인하는 법

어느 방법이든 같은 입력으로 두 번 돌린다. 한 번은 전략 없이, 한 번은 전략을 넣고 돌린다. 스크립트와 결과는 작업 폴더의 `verify/`에 둔다.

## SQL

- **노트에서 꺼내** 실행한다. 따로 쓴 사본을 시험하지 않는다.
- 대상 DB에 맞춘다. 새 설계는 쓰려는 DB 제품의 임시 컨테이너(PostgreSQL이면 `docker run -d --rm -e POSTGRES_PASSWORD=pw postgres:17`)를 쓰고, 끝나면 멈춘다.
- Docker가 없으면 SQL을 실행한 것처럼 쓰지 않는다. "미확인"이라고 적고, 무엇을 하면 확인되는지 쓴다.
- 이미 만든 시스템은 그 시스템이 쓰는 DB 제품으로 시험한다. 다른 제품으로 시험했으면 그렇게 적는다. 잠금과 격리 수준은 제품마다 다르다. 운영과 스테이징 DB에는 접속하지 않는다.
- 동시 요청, 다시 실행, 경계 날짜, 끝수를 넣는다.

## 시뮬레이션

시간을 실제로 기다리지 않고, 숫자로 흘려보낸다. 표준 라이브러리만 쓰고 40줄을 넘기지 않는다. 넘으면 상황을 더 작게 자른다.

예: 외부 한도가 초당 20건인데 빨리 하려고 처리기를 늘린다. 한 건은 0.1초 걸린다.

```python
import heapq

LIMIT, JOBS, TOOK = 20, 1200, 0.1


def run(workers, paced):
    free = [(0.0, w) for w in range(workers)]
    heapq.heapify(free)
    sent, rejected, second, used = 0, 0, 0, 0
    while sent < JOBS:
        at, worker = heapq.heappop(free)
        if int(at) != second:
            second, used = int(at), 0
        if used < LIMIT:
            used, sent, at = used + 1, sent + 1, at + TOOK
        elif paced:
            at = second + 1.0
        else:
            rejected, at = rejected + 1, at + TOOK
        heapq.heappush(free, (round(at, 6), worker))
    return round(max(free)[0]), rejected


for workers in (4, 8):
    for paced in (False, True):
        seconds, rejected = run(workers, paced)
        print(f'처리기 {workers}개, 속도 조절 {"있음" if paced else "없음"}: {seconds}초, 거절 {rejected}건')
```

결과: 처리기를 4개에서 8개로 늘려도 끝나는 때는 둘 다 약 60초다. 속도 조절이 없으면 거절만 1,180건에서 3,540건으로 늘고, 있으면 0건이다.

- 결과에는 **사용자가 겪는 값**을 넣는다. 예: 끝난 시각, 늦어진 시간, 거절된 건수.
- 가정한 숫자를 스크립트 맨 위에 모은다. 숫자를 바꿔도 결론이 같은지 한 번 더 본다. 결론이 뒤집히면, 뒤집히는 값을 노트에 적는다.
- 시뮬레이션은 우리가 넣은 규칙만 보여 준다. 실제 시스템을 시험한 것처럼 쓰지 않는다.

## 계산

- 식과 넣은 값을 함께 적는다. 합이 맞아야 하는 것은 합도 적는다.
- 경우의 수가 적으면 표본을 고르지 않고 전부 돌린다. 예: 한 달의 모든 날짜.

## 실행하지 않는 것

사람의 절차, 권한, 알림은 `열기 전에 확인할 시험`에 한 줄로 적는다. "미확인"이라고 표시하고, 무엇을 하면 확인되는지 쓴다.
