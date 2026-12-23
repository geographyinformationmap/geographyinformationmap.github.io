"""events.json을 읽어 index.html, sitemap.xml, robots.txt를 만든다.
실행: python3 tools/build.py   (저장소 맨 위에서)
검색엔진 소유 확인 값은 tools/verify.json에 넣는다."""
import html, json, os, re

BASE = 'https://geographyinformationmap.github.io/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
e = html.escape
d = json.load(open(P('events.json'), encoding='utf-8'))
v = json.load(open(P('tools', 'verify.json'), encoding='utf-8'))
s = open(P('tools', 'template.html'), encoding='utf-8').read()

# 자료 검사: 틀린 자료로 사이트를 덮어쓰지 않는다
ST = {'plan': '개최 예정', 'live': '진행 중', 'held': '개최됨', 'fail': '무산', 'off': '연기·취소', 'push': '소집 추진 중'}
assert len(d['schools']) >= 30, '학교 수가 줄었습니다'
assert len({x['id'] for x in d['schools']}) == len(d['schools']), 'id가 겹칩니다'
for x in d['schools']:
    assert 33 < x['lat'] < 39 and 124 < x['lon'] < 132, x['id']
    for ev in x['events']:
        assert ev['status'] in ST and ev['src'], x['id']
        assert ev['status'] == 'push' or ev['start'], x['id']
        assert not ev.get('n') or ev.get('nl'), x['id']
        t = ev.get('vote')
        assert not t or len(t) == 2 or (len(t) == 4 and t[0] == sum(t[1:])), x['id']


def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)


desc = '전국 대학 학생총회 현황을 지도로 봅니다. 서울대, 고려대, 연세대, 부산대 등 학교별 날짜, 참석 인원, 정족수, 표결 결과, 유튜브 중계를 출처와 함께 확인하세요.'
ld = {'@context': 'https://schema.org', '@type': 'Dataset', 'name': '전국 학생총회 지도', 'description': desc, 'url': BASE,
      'dateModified': d['asofISO'], 'inLanguage': 'ko', 'keywords': ['학생총회', '전체학생총회', '대학 학생총회 일정', '정족수'],
      'isAccessibleForFree': True, 'spatialCoverage': '대한민국'}
s = re.sub(r'<meta name="claude:search"[^>]*>\n', '', s)
r('<title>전국 학생총회 지도</title>', f'''<title>전국 학생총회 지도 | 대학별 일정, 참석 인원, 결과</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{BASE}">
<meta name="robots" content="index,follow">
''' + (f'<meta name="naver-site-verification" content="{e(v["naver"])}">\n' if v['naver'] else '')
  + (f'<meta name="google-site-verification" content="{e(v["google"])}">\n' if v['google'] else '')
  + f'''<meta property="og:type" content="website">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="전국 학생총회 지도">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{BASE}">
<meta property="og:image" content="{BASE}og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%2306262c'/%3E%3Ccircle cx='16' cy='16' r='9' fill='%23ff7f61'/%3E%3C/svg%3E">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('<', chr(92) + 'u003c')}</script>''')
r('https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js', 'd3.min.js')
r('https://cdn.jsdelivr.net/npm/topojson-client@3.1.0/dist/topojson-client.min.js', 'topojson-client.min.js')
r("URL0='https://claude.ai/artifact/NrzXgtrLEynzsRWasM4ToB'", f"URL0='{BASE}'")
# 열어 둔 화면도 5분마다 새 자료를 확인해 그 자리에서 바꾼다
r("  setInterval(()=>{if(sel){lead();draw()}", """  setInterval(async()=>{try{const n=await fetch('events.json?t='+Date.now(),{cache:'no-store'}).then(r=>r.json());if(n.asofISO===D.asofISO)return;
    const on=$('card').className;D=n;S=n.schools;if(sel){sel=S.find(s=>s.id===sel.id);if(sel){detail();card();$('card').className=on}else close()}render();quorum();$('log').innerHTML=n.log.map(l=>`<li>${esc(l.t)}: ${esc(l.x)}</li>`).join('')}catch{}},300000);
  setInterval(()=>{if(sel){lead();draw()}""")
L = []
for x in d['schools']:
    for ev in x['events']:
        t = [ST[ev['status']], ev['when'], ev.get('place'), f"{ev['n']:,}명 {ev['nl']}" if ev.get('n') else None,
             f"정족수 {ev['q']:,}명" if ev.get('q') else None, ev.get('result')]
        L.append(f"<li><b>{e(x['name'])} 학생총회</b> {e(', '.join(i for i in t if i))}</li>")
r('<div id="lists"></div>', '<div id="lists"><h3>대학별 학생총회</h3><ul class="in">' + ''.join(L) + '</ul></div>')
r('자료를 불러오는 중입니다.', f"{e(d['asof'])} 자료 기준.")
# 의견 투표와 댓글: tools/api.json에 서버 주소가 있을 때만 켠다
api = json.load(open(P('tools', 'api.json'), encoding='utf-8')) if os.path.exists(P('tools', 'api.json')) else {}
if api.get('url'):
    r('function render(){const ok', "window.SG={get S(){return S}};\nfunction render(){const ok")
    r("  $('back').onclick=close;", "  window.SG.cur=s.id;document.dispatchEvent(new CustomEvent('sg',{detail:s.id}));$('back').onclick=close;")
    if not api.get('preview'): r('이 지도는 안건에 대한 찬반 의견을 담지 않습니다.', '지도 자체는 안건에 대한 찬반 입장을 두지 않습니다. 학생 의견 조사는 참여한 사람의 의견을 모은 비공식 조사이며 총회 표결과 관계가 없습니다. <a href="privacy.html">개인정보 처리방침</a>')
    # preview가 참이면 주소 끝에 ?test를 붙인 사람에게만 보인다
    load = 'if(location.search==="?test")' if api.get('preview') else ''
    r('</body></html>', f'<script>window.SG_API={json.dumps(api["url"])};{load}document.body.append(Object.assign(document.createElement("script"),{{src:"vote.js"}}))</script></body></html>')
open(P('index.html'), 'w', encoding='utf-8').write(s)
open(P('robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /tools/\n\nSitemap: {BASE}sitemap.xml\n')
open(P('sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                  f'<url><loc>{BASE}</loc><lastmod>{d["asofISO"]}</lastmod></url></urlset>\n')
print('완료:', len(d['schools']), '곳,', len(L), '건,', d['asof'])
