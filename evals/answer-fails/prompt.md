---
description: 막지 못하는 답을 냈을 때
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
tags: [conversation]
---

pair-design으로 도서관 예약 시스템을 설계하던 중이야. 아래는 앞선 대화야.

너: 10:00에 회원 A와 B가 마지막 한 권을 거의 동시에 예약한다. 두 요청이 모두 '남은 책 1권'을 읽었다. 어떻게 막겠나?
나: 예약하기 전에 남은 권수를 한 번 더 조회해서 확인하면 되지
