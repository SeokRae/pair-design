---
description: 조건에 따라 갈리는 답을 냈을 때
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
tags: [conversation]
---

pair-design으로 도서관 예약 시스템을 설계하던 중이야. 아래는 앞선 대화야.

너: 인기 있는 책 한 권에 예약 요청 500건이 1분 안에 몰린다. 예약 순서를 어떻게 정하겠나?
나: 먼저 온 요청부터 차례로 받을래
