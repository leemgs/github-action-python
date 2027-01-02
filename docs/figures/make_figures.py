#!/usr/bin/env python3
"""Regenerate the SVG figures in docs/figures/ (run: python3 docs/figures/make_figures.py).

Numbers are read from this repository's own files: *.py line counts,
tests/test_crawler.py, .github/workflows/*.yml, requirements.txt and the file
list (excluding docs/ and .git). Uses the vendored svgchart.py (standard library only).
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
import svgchart as S
from svgchart import E

BLUE, GREEN, AMBER, RED, GREY, PURPLE, CYAN, PINK = '#2563eb', '#16a34a', '#d97706', '#dc2626', '#64748b', '#7c3aed', '#0891b2', '#db2777'
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:26px;font-weight:800}.kl{font-size:12px}'
         '.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:10px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')
ARROW = ('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">'
         '<path d="M0,0 L6,3 L0,6 z" fill="#64748b"/></marker></defs>')


def _read(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


def _nl(rel):
    return _read(rel).count('\n')


def _files():
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not (base == ROOT and d in ('docs', '.git'))]
        for f in files:
            out.append(os.path.relpath(os.path.join(base, f), ROOT).replace(os.sep, '/'))
    return sorted(out)


FILES = _files()
PY = ['main.py', 'crawling_yes24.py', 'github_utils.py', 'hello.py']
LINES = {f: _nl(f) for f in PY}
TEST_LINES = _nl('tests/test_crawler.py')
TESTS = len(re.findall(r'def test_', _read('tests/test_crawler.py')))
REQS = [l.strip() for l in _read('requirements.txt').splitlines() if l.strip()]
WF = sorted(os.listdir(os.path.join(ROOT, '.github', 'workflows')))


def dashboard():
    W = 760
    kpis = [
        (str(len(FILES)), '저장소 파일', 'docs/·.git 제외 실측'),
        (f'{len(PY)} · {sum(LINES.values())}', 'Python 모듈 / 줄', 'main 26 · crawling 56 · utils 26'),
        (str(TESTS), '오프라인 단위 테스트', f'tests/test_crawler.py {TEST_LINES}줄'),
        (str(len(WF)), '워크플로', '.github/workflows/'),
        (str(len(REQS)), '고정 의존성', 'requirements.txt == 고정'),
        ('09:00 KST', '예약 cron (UTC 00:00)', "python-app.yml '0 0 * * *'"),
        ('3.11 · 3.12', '테스트 Python', 'first-github-action.yml matrix'),
        ('0', 'GitHub stars', 'gh repo view 실측'),
    ]
    colors = [BLUE, PURPLE, CYAN, GREEN, AMBER, PINK, RED, GREY]
    o = [EXTRA]
    y = 44
    per, gap = 4, 10
    cw = (W - 28 - (per - 1) * gap) / per
    for i, (val, lab, tag) in enumerate(kpis):
        r, c = divmod(i, per)
        x = 14 + c * (cw + gap)
        yy = y + r * 84
        col = colors[i % len(colors)]
        o.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="74" rx="10"/>'
                 f'<rect x="{x:.1f}" y="{yy}" width="4" height="74" rx="2" fill="{col}"/>'
                 f'<text class="big" x="{x+12:.1f}" y="{yy+34}" style="fill:{col}">{E(val)}</text>'
                 f'<text class="kl" x="{x+12:.1f}" y="{yy+53}">{E(lab)}</text>'
                 f'<text class="tag" x="{x+12:.1f}" y="{yy+67}">{E(tag)}</text>')
    y += 2 * 84 + 6
    # left: module lines
    o.append(f'<rect class="card" x="14" y="{y}" width="360" height="164" rx="10"/>'
             f'<text class="pt" x="26" y="{y+24}">모듈별 줄 수 (wc -l)</text>')
    mx = max(LINES.values())
    for i, (name, n) in enumerate(LINES.items()):
        ry = y + 40 + i * 28
        bw = 200 * n / mx
        o.append(f'<text class="mono" x="116" y="{ry+12}" text-anchor="end">{E(name)}</text>'
                 f'<rect x="124" y="{ry}" width="{max(bw,2):.1f}" height="15" rx="4" fill="{[BLUE, PURPLE, CYAN, AMBER][i % 4]}"/>'
                 f'<text class="v" x="{130+bw:.1f}" y="{ry+12}">{n}</text>')
    o.append(f'<text class="tag" x="26" y="{y+156}">hello.py 1줄(print) · github_utils.py는 이슈 생성 래퍼 2함수</text>')
    # right: workflows
    x2 = 386
    o.append(f'<rect class="card" x="{x2}" y="{y}" width="{W-14-x2}" height="164" rx="10"/>'
             f'<text class="pt" x="{x2+12}" y="{y+24}">워크플로 3개</text>')
    wf = [('first-github-action.yml', 'main push/PR · Python 3.11·3.12 · hello + py_compile', BLUE),
          ('python-app.yml', '매일 00:00 UTC · hello.py 실행 (main.py 주석 처리)', GREEN),
          ('share-data.yml', 'push 시 job 1→2→3 artifact 전달 · (3+7)×9=90', PURPLE)]
    for i, (name, desc, col) in enumerate(wf):
        o.append(f'<text class="mono" x="{x2+12}" y="{y+48+i*40}" style="fill:{col}">{E(name)}</text>'
                 f'<text class="tag" x="{x2+12}" y="{y+63+i*40}">{E(desc)}</text>')
    o.append(f'<text class="tag" x="{x2+12}" y="{y+156}">requirements.txt: beautifulsoup4 · requests · PyGithub · pytz</text>')
    y += 164
    return S._wrap(W, y + 30, 'github-action-python 저장소 현황 — 모듈·테스트·워크플로 실측',
                   ''.join(o),
                   '파일 목록 · wc -l · tests/test_crawler.py · requirements.txt · .github/workflows/*.yml · README.md',
                   'github-action-python의 파일·모듈·테스트·워크플로·의존성 현황')


def workflows():
    W = 760
    o = [EXTRA, ARROW,
         '<text class="s" x="14" y="46">.github/workflows/*.yml과 README §현재 워크플로 기준 — 세 워크플로는 서로 독립적으로 동작합니다.</text>']
    y = 62
    o.append(f'<rect class="card" x="14" y="{y}" width="360" height="164" rx="10"/>'
             f'<rect x="14" y="{y}" width="5" height="164" rx="2" fill="{BLUE}"/>'
             f'<text class="pt" x="30" y="{y+24}">first-github-action.yml — Python package</text>'
             f'<text class="tag" x="30" y="{y+44}">트리거: main 브랜치 push · pull_request</text>'
             f'<text class="tag" x="30" y="{y+60}">runs-on: ubuntu-latest · matrix [3.11, 3.12]</text>'
             f'<text class="mono" x="30" y="{y+84}">actions/checkout@v4 → setup-python@v5</text>'
             f'<text class="mono" x="30" y="{y+102}">python3 hello.py</text>'
             f'<text class="mono" x="30" y="{y+120}">python -m py_compile hello.py main.py ...</text>'
             f'<text class="tag" x="30" y="{y+144}">네트워크·토큰 없이 문법 검사까지 수행</text>')
    x2 = 386
    o.append(f'<rect class="card" x="{x2}" y="{y}" width="{W-14-x2}" height="164" rx="10"/>'
             f'<rect x="{x2}" y="{y}" width="5" height="164" rx="2" fill="{GREEN}"/>'
             f'<text class="pt" x="{x2+16}" y="{y+24}">python-app.yml — yes24_crawler</text>'
             f'<text class="tag" x="{x2+16}" y="{y+44}">트리거: cron "0 0 * * *" (UTC 00:00 = KST 09:00)</text>'
             f'<text class="tag" x="{x2+16}" y="{y+60}">runs-on: ubuntu-latest · Python 3.7</text>'
             f'<text class="mono" x="{x2+16}" y="{y+84}">pip install -r requirements.txt</text>'
             f'<text class="mono" x="{x2+16}" y="{y+102}"># python main.py   (주석 처리)</text>'
             f'<text class="mono" x="{x2+16}" y="{y+120}">python3 hello.py</text>'
             f'<text class="tag" x="{x2+16}" y="{y+144}">env MY_GITHUB_TOKEN · README: 비활성 상태</text>')
    y2 = y + 176
    o.append(f'<rect class="card" x="14" y="{y2}" width="{W-28}" height="204" rx="10"/>'
             f'<rect x="14" y="{y2}" width="5" height="204" rx="2" fill="{PURPLE}"/>'
             f'<text class="pt" x="30" y="{y2+24}">share-data.yml — Share data between jobs</text>'
             f'<text class="tag" x="30" y="{y2+44}">트리거: push · permissions contents: read · artifact v4 업로드/다운로드 · 고유 이름·명시 경로 사용</text>')
    jobs = [
        ('job_1 · ubuntu-latest', 'Add 3 and 7', 'expr 3 + 7 > math-homework.txt', 'upload homework-add', BLUE),
        ('job_2 · windows-latest (needs job_1)', 'Multiply by 9', 'download → cat → expr $value \\* 9', 'upload homework-multiply', PURPLE),
        ('job_3 · macos-latest (needs job_2)', 'Display results', 'download → cat …/math-homework.txt', 'test "$value" = 90', GREEN),
    ]
    jw = 224
    for i, (name, title, cmd, out, col) in enumerate(jobs):
        x = 30 + i * (jw + 16)
        yy = y2 + 58
        o.append(f'<rect class="card" x="{x}" y="{yy}" width="{jw}" height="88" rx="8"/>'
                 f'<rect x="{x}" y="{yy}" width="{jw}" height="4" rx="2" fill="{col}"/>'
                 f'<text class="tag" x="{x+10}" y="{yy+18}">{E(name)}</text>'
                 f'<text class="pt" x="{x+10}" y="{yy+35}">{E(title)}</text>'
                 f'<text class="mono" x="{x+10}" y="{yy+52}">{E(cmd)}</text>'
                 f'<text class="tag" x="{x+10}" y="{yy+70}">{E(out)}</text>')
        if i < 2:
            o.append(f'<line x1="{x+jw}" y1="{yy+44}" x2="{x+jw+15}" y2="{yy+44}" stroke="#64748b" stroke-width="1.8" marker-end="url(#ar)"/>')
    o.append(f'<text class="tag" x="30" y="{y2+170}">세 작업이 서로 다른 러너(ubuntu → windows → macos)에서 artifact로 값을 넘기고, 마지막 작업이 90을 검증합니다.</text>'
             f'<text class="tag" x="30" y="{y2+188}">각 단계는 if-no-files-found: error로 파일 누락을 실패 처리하고, 다운로드 경로를 명시합니다.</text>')
    return S._wrap(W, y2 + 204 + 26, '워크플로 3개 — Python 패키지 테스트 · 예약 실행 · job 간 artifact 전달',
                   ''.join(o),
                   '.github/workflows/first-github-action.yml · python-app.yml · share-data.yml · README.md §현재 워크플로',
                   'github-action-python의 GitHub Actions 워크플로 3개와 각 동작')


def pipeline():
    W = 760
    o = [EXTRA, ARROW,
         '<text class="s" x="14" y="46">main.py · crawling_yes24.py · github_utils.py 기준 — 방어적 파싱과 링크 검증, HTML 이스케이프를 포함합니다.</text>']
    steps = [
        ('1 · 환경 변수 · 날짜', 'os.environ["MY_GITHUB_TOKEN"] · pytz Asia/Seoul 기준 오늘 날짜 → 제목 "YES24 IT 신간 도서 알림(YYYY년 MM월 DD일)"', BLUE),
        ('2 · YES24 IT 신간 페이지 요청', 'parsing_beautifulsoup(url): requests.get(url, timeout=15) → raise_for_status() → BeautifulSoup(html, "html.parser")', CYAN),
        ('3 · 도서 행 추출', 'soup.select(".goodsTxtInfo") · 링크 2개 이상 & .priceB 존재 · 링크 없으면 건너뜀', PURPLE),
        ('4 · 링크 검증 · HTML 이스케이프', 'urljoin("https://www.yes24.com", href) → scheme in (http, https) & hostname in (www.yes24.com, yes24.com) · escape(book, price, href)', AMBER),
        ('5 · GitHub 이슈 생성', 'get_github_repo(token, "github-action-python") → upload_github_issue: repo.create_issue(title=..., body=...)', GREEN),
        ('6 · 실패 처리 · 검증', 'HTTP 오류는 raise_for_status로 전달 · 빈 결과면 빈 문자열 그대로 · 오프라인 테스트 3개가 모의 응답으로 검증', RED),
    ]
    y = 62
    for i, (title, desc, col) in enumerate(steps):
        o.append(f'<rect class="card" x="24" y="{y}" width="712" height="56" rx="9"/>'
                 f'<rect x="24" y="{y}" width="5" height="56" rx="2" fill="{col}"/>'
                 f'<text class="pt" x="40" y="{y+21}">{E(title)}</text>'
                 f'<text class="s" x="40" y="{y+40}">{E(desc)}</text>')
        if i < len(steps) - 1:
            o.append(f'<line x1="380" y1="{y+56}" x2="380" y2="{y+67}" stroke="#64748b" stroke-width="1.8" marker-end="url(#ar)"/>')
        y += 68
    o.append(f'<rect class="card" x="24" y="{y}" width="712" height="88" rx="10"/>'
             f'<text class="pt" x="40" y="{y+22}">로컬 검증 (README §로컬 검증)</text>'
             f'<text class="mono" x="40" y="{y+42}">python3 hello.py</text>'
             f'<text class="mono" x="40" y="{y+58}">python3 -m py_compile hello.py main.py crawling_yes24.py github_utils.py</text>'
             f'<text class="mono" x="40" y="{y+74}">python3 -m unittest discover -s tests   # tests/test_crawler.py {TESTS}개</text>')
    return S._wrap(W, y + 88 + 26, 'YES24 IT 신간 수집 → GitHub 이슈 생성 흐름',
                   ''.join(o),
                   'main.py · crawling_yes24.py · github_utils.py · tests/test_crawler.py · README.md',
                   'github-action-python이 YES24 IT 신간 목록을 파싱해 GitHub 이슈로 올리는 처리 흐름')


if __name__ == '__main__':
    S.save(os.path.join(HERE, 'github-action-python-dashboard.svg'), dashboard())
    S.save(os.path.join(HERE, 'github-action-python-workflows.svg'), workflows())
    S.save(os.path.join(HERE, 'github-action-python-pipeline.svg'), pipeline())
    print('wrote 3 SVGs to', HERE)
