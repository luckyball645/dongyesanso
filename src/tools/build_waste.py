"""대형폐기물 수수료 페이지 생성기.

src/data/waste.json(공공데이터포털 표준데이터)으로
  /waste/                 전국 지역 목록
  /waste/<지역>/          시군구별 품목 수수료 표
  /waste/item/<품목>/     품목별 전국 비교
를 만들고, 출력 폴더의 sitemap.xml에서 /waste/ 주소를 새로 바꿔 넣는다.

사용: python3 build_waste.py [출력폴더]   (기본: src/dist)
"""
import os, re, sys, json, html, statistics, datetime
from collections import defaultdict, OrderedDict
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'index.html')
DATA = os.path.join(HERE, '..', 'data', 'waste.json')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist')
DOM = 'https://dongyesanso.com'
CHANGED = set()
E = html.escape

SHORT = OrderedDict([
    ('서울특별시', '서울'), ('부산광역시', '부산'), ('대구광역시', '대구'), ('인천광역시', '인천'),
    ('대전광역시', '대전'), ('울산광역시', '울산'), ('세종특별자치시', '세종'), ('경기도', '경기'),
    ('강원특별자치도', '강원'), ('충청북도', '충북'), ('충청남도', '충남'), ('전북특별자치도', '전북'),
    ('전남광주통합특별시', '전남광주'), ('전라남도', '전남'), ('경상북도', '경북'), ('경상남도', '경남'),
    ('제주특별자치도', '제주'),
])
# 품목 페이지: (주소·제목에 쓸 이름, 같은 품목으로 볼 이름들)
ITEMS = [
    ('침대', ['침대', '침대틀', '침대프레임']), ('매트리스', ['매트리스', '침대매트리스']),
    ('소파', ['소파', '쇼파']), ('냉장고', ['냉장고']), ('김치냉장고', ['김치냉장고']),
    ('세탁기', ['세탁기']), ('에어컨', ['에어컨']), ('텔레비전', ['텔레비전', 'TV', '티브이']),
    ('장롱', ['장롱', '옷장']), ('책상', ['책상']), ('의자', ['의자']), ('식탁', ['식탁']),
    ('서랍장', ['서랍장']), ('화장대', ['화장대']), ('신발장', ['신발장']), ('책장', ['책장']),
    ('장식장', ['장식장']), ('피아노', ['피아노']), ('자전거', ['자전거']), ('싱크대', ['싱크대', '씽크대']),
    ('욕조', ['욕조']), ('변기', ['변기']), ('세면대', ['세면대']), ('수족관', ['수족관', '어항']),
    ('컴퓨터', ['컴퓨터']), ('공기청정기', ['공기청정기']), ('선풍기', ['선풍기']), ('정수기', ['정수기']),
    ('식기세척기', ['식기세척기']), ('안마의자', ['안마의자']), ('전기장판', ['전기장판']),
    ('이불', ['이불']), ('유모차', ['유모차']), ('거울', ['거울']), ('운동기구', ['운동기구']),
    ('러닝머신', ['러닝머신', '런닝머신']), ('가스오븐레인지', ['가스오븐레인지', '가스오븐렌지']),
    ('카펫', ['카펫', '카페트']), ('항아리', ['항아리']), ('화분', ['화분']),
]
SUMMARY = ['침대', '매트리스', '소파', '장롱', '냉장고', '세탁기', '책상']


def norm(n):
    return re.sub(r'\(.*?\)|\s', '', n)


def obj(w):
    c = ord(w[-1]) - 0xAC00
    return w + ('을' if 0 <= c < 11172 and c % 28 else '를')


def won(f):
    f = int(f or 0)
    return '무료' if f == 0 else f'{f:,}원'


def rng(fees):
    lo, hi = min(fees), max(fees)
    return won(lo) if lo == hi else f'{won(lo)} ~ {won(hi)}'


tpl = open(SRC, encoding='utf-8').read()
# 지역별 데이터 페이지는 애드센스 코드 제거 (자동 갱신 때 되살아나지 않게 원본에서 제거)
tpl = re.sub(r'<script async src=\"https://pagead2\.googlesyndication\.com[^\"]*\"[^>]*></script>\n?', '', tpl)
tpl = tpl.replace('<div class="ad">${S?\'\':\'광고 자리 (애드센스 승인 후)\'}</div>', '')


def build_nav_html():
    # 대표 메뉴 8개를 한 줄로 미리 채워 넣는다 (원본 index.html과 동일 구성)
    return (
        '<a href="/" class="">전체</a>'
        '<a href="/waste/" class="waste-pill on">대형폐기물</a>'
        '<a href="/bag/" class="waste-pill">종량제봉투</a>'
        '<a href="/guide/" class="guide-pill">안내 글</a>'
        '<a href="/english-address/" class="">영문 주소</a>'
        '<a href="/severance/" class="">퇴직금</a>'
        '<a href="/unemployment/" class="">실업급여</a>'
        '<a href="/acquisition-tax/" class="">취득세</a>'
    )


NAV_HTML = build_nav_html()


def page(path, title, desc, body):
    crumbs = [{"@type": "ListItem", "position": 1, "name": "돈계산소", "item": f"{DOM}/"},
              {"@type": "ListItem", "position": 2, "name": "대형폐기물 수수료", "item": f"{DOM}/waste/"}]
    if path != '/waste/':
        crumbs.append({"@type": "ListItem", "position": 3, "name": title.split(' | ')[0], "item": f"{DOM}{quote(path)}"})
    ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}, ensure_ascii=False, separators=(',', ':'))
    t = tpl.replace('<title>돈계산소</title>',
        f'<title>{E(title)}</title>\n<meta name="description" content="{E(desc)}">\n'
        f'<link rel="canonical" href="{DOM}{quote(path)}">\n<meta property="og:title" content="{E(title)}">\n'
        f'<meta property="og:description" content="{E(desc)}">\n<meta property="og:url" content="{DOM}{quote(path)}">\n'
        f'<meta property="og:type" content="website">\n<script>window.STATIC=1</script>\n'
        f'<meta name="naver-site-verification" content="6a10b8687931f345eca0e11bb38165df274e3210">\n'
        f'<script type="application/ld+json">{ld}</script>\n'
        f'<style>.tbl td:nth-child(2){{color:var(--mute);font-size:14px}}.tbl th{{font-size:13px;color:var(--mute)}}'
        f'.chips{{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 18px}}.chips a{{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:5px 12px;font-size:14px;text-decoration:none}}'
        f'.chips a:hover{{border-color:var(--acc)}}.crumb{{font-size:14px;color:var(--mute);margin-bottom:8px}}.crumb a{{color:var(--mute)}}'
        f'#q{{max-width:420px}}</style>', 1)
    t = re.sub(r'<meta name="claude:search"[^>]*>\n', '', t)
    t = t.replace('<body>', '<body data-page="waste">', 1)
    t = t.replace('<a class="logo" href="./" id="logo">', '<a class="logo" href="/" id="logo">', 1)
    t = t.replace('<nav class="scroll" id="nav"></nav>', f'<nav class="scroll" id="nav">{NAV_HTML}</nav>', 1)
    t = t.replace('<main class="wrap" id="app"></main>', f'<main class="wrap" id="app">{body}</main>')
    t = t.replace(' · 미리보기 버전', '')
    t = t.replace('<p>요율 기준일:', '<nav><a href="/about/">소개</a><a href="/privacy/">개인정보처리방침</a><a href="/terms/">이용약관</a><a href="/contact/">문의</a></nav><p>요율 기준일:')
    d = os.path.join(OUT, *path.strip('/').split('/'))
    os.makedirs(d, exist_ok=True)
    _f = os.path.join(d, 'index.html')
    _old = open(_f, encoding='utf-8', newline='').read().replace('\r\n', '\n') if os.path.exists(_f) else None
    if _old != t:
        CHANGED.add(path)
    open(_f, 'w', encoding='utf-8', newline='\n').write(t)
    return path


FILTER_JS = ('<script>(()=>{const q=document.getElementById("q");if(!q)return;q.addEventListener("input",()=>{'
             'const v=q.value.replace(/\\s/g,"");document.querySelectorAll("[data-k]").forEach(e=>{'
             'e.hidden=v&&!e.dataset.k.includes(v)});document.querySelectorAll("[data-g]").forEach(g=>{'
             'g.hidden=!g.querySelector("[data-k]:not([hidden])")})})})()</script>')

HOW = ('<h2>대형폐기물 버리는 순서</h2><ol class="how">'
       '<li>구청·시청 홈페이지나 대형폐기물 신고 앱에서 품목을 골라 배출 신고를 해요.</li>'
       '<li>안내된 수수료를 내면 신고번호(또는 납부필증)가 나와요. 동 주민센터나 판매소에서 스티커를 사는 곳도 있어요.</li>'
       '<li>신고번호를 종이에 적거나 스티커를 물건에 잘 보이게 붙여요.</li>'
       '<li>정해진 날짜에 집 앞이나 지정 장소에 내놓으면 수거해 가요.</li></ol>'
       '<div class="note"><b>무료로 버리는 방법</b> · 냉장고, 세탁기, 에어컨, TV 같은 대형 가전은 '
       '<a href="https://15990903.or.kr">폐가전제품 무료 방문수거(1599-0903)</a>를 신청하면 수수료 없이 가져가요. '
       '신청 조건은 해당 사이트에서 확인하세요.</div>')


def main():
    d = json.load(open(DATA, encoding='utf-8'))
    K = {k: i for i, k in enumerate(d['keys'])}
    regions = OrderedDict()
    for r in d['rows']:
        sido, sgg = r[K['CTPV_NM']], r[K['SGG_NM']]
        regions.setdefault((sido, sgg), []).append(r)
    order = {s: i for i, s in enumerate(SHORT)}
    keys = sorted(regions, key=lambda k: (order.get(k[0], 99), k[1]))

    def slug(k):
        sido, sgg = k
        s = SHORT.get(sido, sido)
        return s if sgg in ('', '없음') else f'{s}-{sgg}'

    def label(k):
        sido, sgg = k
        return sido if sgg in ('', '없음') else f'{sido} {sgg}'

    def short_label(k):
        sido, sgg = k
        return SHORT.get(sido, sido) if sgg in ('', '없음') else sgg

    def mid_label(k):
        sido, sgg = k
        s = SHORT.get(sido, sido)
        return s if sgg in ('', '없음') else f'{s} {sgg}'

    alias = {}
    for name, names in ITEMS:
        for n in names:
            alias[norm(n)] = name
    by_item = defaultdict(lambda: defaultdict(list))  # item -> region -> rows
    for k in keys:
        for r in regions[k]:
            it = alias.get(norm(r[K['LAR_WAS_NM']]))
            if it:
                by_item[it][k].append(r)
    items = [n for n, _ in ITEMS if len(by_item[n]) >= 10]

    urls = []
    # 시군구 페이지
    for k in keys:
        rows = regions[k]
        sl, lab, sh = slug(k), label(k), short_label(k)
        dates = sorted({r[K['CRTR_YMD']] for r in rows if r[K['CRTR_YMD']]})
        date = dates[-1] if dates else ''
        inst = next((r[K['MNG_INST_NM']] for r in rows if r[K['MNG_INST_NM']]), '') or next((r[K['INSTT_NM']] for r in rows), '')
        summ = []
        for it in SUMMARY:
            rs = by_item[it].get(k)
            if rs:
                summ.append(f'{it} {rng([int(x[K["FEE"]] or 0) for x in rs])}')
        groups = OrderedDict()
        for r in sorted(rows, key=lambda r: (r[K['LAR_WAS_SE_NM']] or '기타', r[K['LAR_WAS_NM']])):
            groups.setdefault(r[K['LAR_WAS_SE_NM']] or '기타', []).append(r)
        tables = ''
        for g, rs in groups.items():
            tr = ''.join(
                f'<tr data-k="{E(norm(r[K["LAR_WAS_NM"]] + r[K["LAR_WAS_SPCFCT"]]))}"><td>{E(r[K["LAR_WAS_NM"]])}</td>'
                f'<td>{E(r[K["LAR_WAS_SPCFCT"]])}</td><td>{won(r[K["FEE"]])}</td></tr>' for r in rs)
            tables += f'<section data-g><h2>{E(g)} ({len(rs)})</h2><table class="tbl"><tr><th>품목</th><th>규격</th><th>수수료</th></tr>{tr}</table></section>'
        chips = ''.join(f'<a href="/waste/item/{quote(it)}/">{it}</a>' for it in SUMMARY if by_item[it].get(k))
        lead = (f'{E(lab)}에서 대형폐기물을 버릴 때 내는 수수료를 품목별로 정리했어요. 품목 {len(rows):,}개'
                + (f', 대표 품목은 규격에 따라 {E(", ".join(summ))}이에요.' if summ else '이에요.'))
        body = (f'<div class="crumb"><a href="/waste/">대형폐기물 수수료</a> › {E(lab)}</div>'
                f'<h1>{E(sh)} 대형폐기물 수수료</h1><p class="lead">{lead}</p>'
                f'<label>품목 찾기<input id="q" placeholder="예: 침대, 냉장고, 소파" autocomplete="off"></label>'
                + (f'<div class="chips">{chips}</div>' if chips else '')
                + tables + f'<div class="note"><b>{E(sh)} 종량제봉투 가격도 찾으시나요?</b> · <a href="/bag/{quote(sl)}/">{E(lab)} 종량제봉투 5L·10L·20L·50L 가격표 바로 보기 →</a></div>' + HOW
                + f'<p class="cap">출처: 공공데이터포털 「전국대형폐기물수거수수료정보표준데이터」 · 관리기관 {E(inst)} · 데이터 기준일 {E(date)}. '
                  f'수수료는 바뀔 수 있으니 신고할 때 구청·시청 안내를 꼭 확인하세요.</p>' + FILTER_JS)
        title = f'{sh} 대형폐기물 수수료 · 스티커 가격 ({lab}) | 돈계산소'
        desc = f'{lab} 대형폐기물 수수료 품목별 정리. ' + (', '.join(summ[:4]) + '. ' if summ else '') + '버리는 방법과 무료 수거까지.'
        urls.append(page(f'/waste/{sl}/', title, desc, body))

    # 품목 페이지
    for it in items:
        reg = by_item[it]
        mins = [min(int(x[K['FEE']] or 0) for x in rs) for rs in reg.values()]
        med = statistics.median(mins)
        tr = ''.join(
            f'<tr data-k="{E(norm(label(k)))}"><td><a href="/waste/{quote(slug(k))}/">{E(mid_label(k))}</a>'
            f'<br><small class="cap">{E(" · ".join(dict.fromkeys(x[K["LAR_WAS_SPCFCT"]] for x in reg[k] if x[K["LAR_WAS_SPCFCT"]]))[:70])}</small></td>'
            f'<td>{rng([int(x[K["FEE"]] or 0) for x in reg[k]])}</td></tr>'
            for k in keys if k in reg)
        others = ''.join(f'<a href="/waste/item/{quote(o)}/">{o}</a>' for o in items if o != it)
        body = (f'<div class="crumb"><a href="/waste/">대형폐기물 수수료</a> › {it}</div>'
                f'<h1>{it} 버리는 비용</h1><p class="lead">{obj(it)} 대형폐기물로 버릴 때 내는 수수료를 전국 {len(reg)}개 시군구 기준으로 비교했어요. '
                f'지역마다 크기·규격에 따라 다르고, 가장 작은 규격 기준으로 {won(min(mins))}부터 {won(max(mins))}까지, 중간값은 {won(int(med))}이에요.</p>'
                f'<label>지역 찾기<input id="q" placeholder="예: 청주, 관악구" autocomplete="off"></label>'
                f'<section data-g><table class="tbl"><tr><th>지역 · 규격</th><th>수수료</th></tr>{tr}</table></section>'
                + HOW + f'<h2>다른 품목</h2><div class="chips">{others}</div>'
                + '<p class="cap">출처: 공공데이터포털 「전국대형폐기물수거수수료정보표준데이터」. 자료를 낸 시군구만 나와요. '
                  '수수료는 바뀔 수 있으니 신고할 때 구청·시청 안내를 꼭 확인하세요.</p>' + FILTER_JS)
        title = f'{it} 버리는 비용 · 대형폐기물 스티커 가격 지역별 비교 | 돈계산소'
        desc = f'{it} 대형폐기물 수수료를 전국 {len(reg)}개 시군구 비교. 보통 {won(int(med))} 안팎, 지역·규격별 금액과 버리는 방법.'
        urls.append(page(f'/waste/item/{it}/', title, desc, body))

    # 목록 페이지
    by_sido = OrderedDict()
    for k in keys:
        by_sido.setdefault(k[0], []).append(k)
    secs = ''.join(
        f'<section data-g><h2>{E(s)}</h2><div class="chips">'
        + ''.join(f'<a data-k="{E(norm(label(k)))}" href="/waste/{quote(slug(k))}/">{E(short_label(k))}</a>' for k in ks)
        + '</div></section>' for s, ks in by_sido.items())
    chips = ''.join(f'<a href="/waste/item/{quote(it)}/">{it}</a>' for it in items)
    total = sum(len(v) for v in regions.values())
    body = ('<h1>대형폐기물 수수료 조회</h1>'
            f'<p class="lead">침대, 소파, 냉장고 같은 대형폐기물을 버릴 때 내는 수수료(스티커 가격)를 전국 {len(keys)}개 시군구, '
            f'품목 {total:,}개로 정리했어요. 사는 곳을 고르면 품목별 금액이 바로 나와요.</p>'
            '<label>지역 찾기<input id="q" placeholder="예: 청주, 관악구, 제주" autocomplete="off"></label>'
            + secs + f'<h2>품목별 전국 비교</h2><div class="chips">{chips}</div>' + HOW
            + '<p class="cap">출처: 공공데이터포털 「전국대형폐기물수거수수료정보표준데이터」. 자료를 낸 시군구만 나오며, 매달 자동으로 새 자료를 확인해요. '
              '목록에 없는 지역은 구청·시청 홈페이지에서 확인하세요.</p>' + FILTER_JS)
    urls.insert(0, page('/waste/', '대형폐기물 수수료 조회 · 스티커 가격 전국 시군구별 | 돈계산소',
                        f'전국 {len(keys)}개 시군구 대형폐기물 수수료를 품목별로. 침대, 소파, 냉장고 버리는 비용과 버리는 방법, 무료 수거까지.', body))

    # sitemap: 기존 /waste/ 주소를 지우고 새로 넣기
    sm = os.path.join(OUT, 'sitemap.xml')
    if os.path.exists(sm):
        x = open(sm, encoding='utf-8').read()
        _old_dates = dict(re.findall(r'<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>', x))
        _root_sm = os.path.join(HERE, '..', '..', 'sitemap.xml')
        if os.path.exists(_root_sm):
            for _u, _d in re.findall(r'<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>', open(_root_sm, encoding='utf-8').read()):
                _old_dates.setdefault(_u, _d)
        _today = datetime.date.today().isoformat()
        def _lm(u):
            return _today if u in CHANGED or DOM + quote(u) not in _old_dates else _old_dates[DOM + quote(u)]
        x = re.sub(r'<url><loc>[^<]*/waste/[^<]*</loc>(<lastmod>[^<]*</lastmod>)?</url>\n', '', x)
        x = x.replace('</urlset>', ''.join(f'<url><loc>{DOM}{quote(u)}</loc><lastmod>{_lm(u)}</lastmod></url>\n' for u in urls) + '</urlset>')
        open(sm, 'w', encoding='utf-8', newline='\n').write(x)
    print(len(urls), 'waste pages', f'({len(keys)} regions, {len(items)} items)')


main()
