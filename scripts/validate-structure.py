#!/usr/bin/env python3
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / 'skills' / 'pair-design'
errors = []


def check(condition, message):
    if not condition:
        errors.append(message)


def load_json(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8'))


plugin = load_json('.claude-plugin/plugin.json')
market = load_json('.claude-plugin/marketplace.json')
entry = market['plugins'][0]
versions = {plugin.get('version'), market['metadata'].get('version'), entry.get('version')}
check(len(versions) == 1 and None not in versions, f'버전 3곳이 다르거나 없음: {versions}')
check(plugin.get('name') == entry.get('name') == 'pair-design', '플러그인 이름이 pair-design이 아님')

names = sorted(p.name for p in (ROOT / 'skills').iterdir() if p.is_dir())
check(plugin.get('skills') == [f'./skills/{n}' for n in names], f'plugin.json skills와 폴더가 다름: {names}')

skill = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
check(len(skill.splitlines()) <= 110, f'SKILL.md가 110줄을 넘음: {len(skill.splitlines())}줄')
check(re.search(r'^name: pair-design$', skill, re.M), 'SKILL.md의 name이 pair-design이 아님')
for ref in sorted(set(re.findall(r'references/[a-z-]+\.md', skill))):
    check((SKILL / ref).is_file(), f'SKILL.md가 가리키는 파일 없음: {ref}')
for rel in sorted(set(re.findall(r'\$\{CLAUDE_SKILL_DIR\}/(scripts/[a-z_]+\.py)', skill))):
    check((SKILL / rel).is_file(), f'SKILL.md가 가리키는 스크립트 없음: {rel}')

for path in sorted(SKILL.rglob('*.md')):
    text = path.read_text(encoding='utf-8')
    check(not re.search('[\u2014\u00b7]', text), f'em dash나 중간점: {path.relative_to(ROOT)}')

local = {p.stem for p in (SKILL / 'scripts').glob('*.py')}
scripts = sorted((SKILL / 'scripts').glob('*.py'))
for path in scripts:
    for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
        if isinstance(node, ast.Import):
            modules = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [node.module]
        else:
            continue
        for module in modules:
            top = module.split('.')[0]
            check(top in sys.stdlib_module_names or top in local, f'표준 라이브러리가 아닌 import: {path.name} {module}')

for md in sorted(ROOT.rglob('*.md')):
    for target in re.findall(r'\]\(([^)\s]+)\)', md.read_text(encoding='utf-8')):
        if not target.startswith(('#', 'http')):
            check((md.parent / target.split('#')[0]).exists(), f'링크 대상 없음: {md.relative_to(ROOT)} {target}')

cases = sorted(p.parent for p in (ROOT / 'evals').glob('*/prompt.md'))
check(len(cases) == 5, f'대화 시험이 5개가 아님: {len(cases)}')
for case in cases:
    check(list((case / 'graders').glob('*.md')), f'grader 없음: {case.name}')

if errors:
    print(f'✖ 구조 검사 실패 ({len(errors)}건)')
    for error in errors:
        print(f'  - {error}')
    sys.exit(1)
print(f'✔ 구조 검사 통과 (스킬 {len(names)}개, 스크립트 {len(scripts)}개, 시험 {len(cases)}개)')
