import argparse
import json
import subprocess
import sys
import time

TABS = """(()=>{const o=[];app.workspace.iterateAllLeaves(l=>{const s=l.getViewState();
if(s.type==='excalidraw')o.push(s.state?.file||l.view?.file?.path||'')});return JSON.stringify(o)})()"""

RENDER = """(()=>{let v;app.workspace.iterateAllLeaves(l=>{if(l.view.getViewType()==='markdown'&&l.view.file?.path===%s)v=l.view});
if(!v)return JSON.stringify(null);const r=v.previewMode.renderer;r.parseSync();
const h=r.sections.map(x=>{const d=document.createElement('div');d.innerHTML=x.html||'';return d});
const heads=h.filter(d=>/^H[1-6]$/.test(d.firstElementChild?.tagName||'')).map(d=>d.textContent.trim());
const code=h.filter(d=>d.querySelector('pre code')).map(d=>d.textContent);
const tables=h.filter(d=>d.querySelector('table')).map(d=>d.textContent);
return JSON.stringify({heading:%s.filter(x=>!heads.includes(x)),code:%s.filter(x=>!code.some(c=>c.includes(x))),
table:%s.filter(x=>!tables.some(c=>c.includes(x)))})})()"""


def obsidian(*args):
    try:
        done = subprocess.run(['obsidian', *args], capture_output=True, text=True, timeout=8)
    except FileNotFoundError:
        sys.exit('obsidian 명령이 없음')
    except subprocess.TimeoutExpired:
        sys.exit('Obsidian이 8초 안에 답하지 않음')
    return done.stdout.strip()


def evaluate(code):
    out = obsidian('eval', f'code={code}')
    line = next((x for x in reversed(out.splitlines()) if x.startswith('=> ')), None)
    if line is None:
        sys.exit(f'Obsidian 실행 오류: {out[-300:]}')
    return json.loads(line[3:])


def tabs(files):
    opened = evaluate(TABS)
    hit = [p for p in opened if any(p.endswith(f) for f in files)]
    if hit:
        sys.exit('열려 있는 그림: ' + ', '.join(hit))
    print(f'고칠 그림은 열려 있지 않음 (열린 그림 {len(opened)}개)')


def render(note, wanted):
    obsidian('open', f'path={note}')
    code = RENDER % tuple(json.dumps(x, ensure_ascii=False) for x in (note, *wanted.values()))
    missing = None
    for _ in range(5):
        time.sleep(1)
        missing = evaluate(code)
        if missing is not None and not any(missing.values()):
            print('Obsidian이 만든 HTML에 모두 있음 (화면은 따로 확인)')
            return
    sys.exit('노트가 열리지 않음' if missing is None else f'HTML에 없음: {json.dumps(missing, ensure_ascii=False)}')


parser = argparse.ArgumentParser()
commands = parser.add_subparsers(dest='command', required=True)
commands.add_parser('tabs').add_argument('files', nargs='+')
checker = commands.add_parser('render')
checker.add_argument('note')
for name in ('heading', 'code', 'table'):
    checker.add_argument(f'--{name}', action='append', default=[])
args = parser.parse_args()
if args.command == 'tabs':
    tabs(args.files)
else:
    render(args.note, {k: getattr(args, k) for k in ('heading', 'code', 'table')})
