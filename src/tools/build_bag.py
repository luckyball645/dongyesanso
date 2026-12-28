"""전국 종량제봉투 가격 페이지 생성기.

src/data/bag.json(공공데이터포털 전국종량제봉투가격표준데이터)으로
  /bag/                  전국 지역 목록
  /bag/<지역>/            시군구별 종량제봉투 용량별 가격표
  /bag/size/<용량>/       주요 용량별 전국 비교 (20L, 10L, 50L, 음식물 등)
를 만들고, 출력 폴더의 sitemap.xml에서 /bag/ 주소를 새로 바꿔 넣는다.

사용: python build_bag.py [출력폴더]   (기본: src/dist)
"""
import os, re, sys, json, html, statistics, datetime
from collections import OrderedDict
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'index.html')
DATA = os.path.join(HERE, '..', 'data', 'bag.json')
WASTE_DATA = os.path.join(HERE, '..', 'data', 'waste.json')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist')
DOM = 'https://dongyesanso.com'
CHANGED = set()
E = html.escape

SIDO_ALIAS = {'강원도': '강원특별자치도', '전라북도': '전북특별자치도'}
SHORT = OrderedDict([
    ('서울특별시', '서울'), ('부산광역시', '부산'), ('대구광역시', '대구'), ('인천광역시', '인천'),
    ('광주광역시', '광주'), ('대전광역시', '대전'), ('울산광역시', '울산'), ('세종특별자치시', '세종'),
    ('경기도', '경기'), ('강원특별자치도', '강원'), ('충청북도', '충북'), ('충청남도', '충남'),
    ('전북특별자치도', '전북'), ('전남광주통합특별시', '전남광주'), ('전라남도', '전남'),
    ('경상북도', '경북'), ('경상남도', '경남'), ('제주특별자치도', '제주'),
])

SIZES = [
    ('PRICE_1', '1L'), ('PRICE_1_HALF', '1.5L'), ('PRICE_2', '2L'), ('PRICE_2_HALF', '2.5L'),
    ('PRICE_3', '3L'), ('PRICE_5', '5L'), ('PRICE_10', '10L'), ('PRICE_20', '20L'),
    ('PRICE_30', '30L'), ('PRICE_50', '50L'), ('PRICE_60', '60L'), ('PRICE_75', '75L'),
    ('PRICE_100', '100L'), ('PRICE_120', '120L'), ('PRICE_125', '125L'),
]

# 전국 비교 페이지 정의: (slug, 제목, 짧은라벨, 용도필터, 종류필터, 가격컬럼)
COMPARISONS = [
    ('20l', '생활쓰레기 20L 종량제봉투 가격', '생활 20L', '생활쓰레기', '규격봉투', 'PRICE_20'),
    ('10l', '생활쓰레기 10L 종량제봉투 가격', '생활 10L', '생활쓰레기', '규격봉투', 'PRICE_10'),
    ('50l', '생활쓰레기 50L 종량제봉투 가격', '생활 50L', '생활쓰레기', '규격봉투', 'PRICE_50'),
    ('75l', '생활쓰레기 75L 종량제봉투 가격', '생활 75L', '생활쓰레기', '규격봉투', 'PRICE_75'),
    ('5l', '생활쓰레기 5L 종량제봉투 가격', '생활 5L', '생활쓰레기', '규격봉투', 'PRICE_5'),
    ('reuse-20l', '재사용 종량제봉투 20L 가격', '재사용 20L', '생활쓰레기', '재사용규격봉투', 'PRICE_20'),
    ('food-2l', '음식물쓰레기 2L 봉투 가격', '음식물 2L', '음식물쓰레기', None, 'PRICE_2'),
    ('food-3l', '음식물쓰레기 3L 봉투 가격', '음식물 3L', '음식물쓰레기', None, 'PRICE_3'),
    ('food-5l', '음식물쓰레기 5L 봉투 가격', '음식물 5L', '음식물쓰레기', None, 'PRICE_5'),
    ('food-10l', '음식물쓰레기 10L 봉투 가격', '음식물 10L', '음식물쓰레기', None, 'PRICE_10'),
]

BAG_FAQ = [
    ('이사 가면 전에 살던 동네 종량제봉투를 그대로 써도 되나요?',
     '원칙적으로 다른 지자체 봉투는 수거하지 않아요. 다만 전입신고할 때 주민센터에서 전입자용 인증 스티커를 받거나, 일부 지자체는 기존 봉투를 소진할 수 있게 허용하므로 관할 주민센터에 확인하세요.'),
    ('종량제봉투 가격은 지역마다 왜 다른가요?',
     '쓰레기 처리·소각·매립 비용과 재정 여건이 지자체마다 달라서, 각 시·군·구 조례로 판매 가격을 따로 정하기 때문이에요.'),
    ('재사용 종량제봉투는 일반 봉투와 가격이 같나요?',
     '대부분의 지자체에서 마트·슈퍼에서 장바구니 겸용으로 파는 재사용 종량제봉투(주로 10L·20L)는 같은 용량의 일반 규격봉투와 가격이 같아요.'),
]

FILTER_JS = ('<script>(()=>{const q=document.getElementById("q");if(!q)return;q.addEventListener("input",()=>{'
             'const v=q.value.replace(/\\s/g,"").toLowerCase();document.querySelectorAll("[data-k]").forEach(e=>{'
             'e.hidden=v&&!e.dataset.k.toLowerCase().includes(v)});document.querySelectorAll("[data-g]").forEach(g=>{'
             'g.hidden=!g.querySelector("[data-k]:not([hidden])")})})})()</script>')

HOW = ('<section class="how-box"><h2>종량제봉투 이용 안내</h2><ul class="how">'
       '<li>종량제봉투는 거주하는 시·군·구 마트, 편의점, 슈퍼마켓 등 지정 판매소에서 구입할 수 있어요.</li>'
       '<li>생활쓰레기·음식물쓰레기·불연성 마대(PP포대)는 용도에 맞게 분리해서 배출해야 해요.</li>'
       '<li>가격이 표시되지 않은 용량은 해당 지역에서 판매하지 않거나 공공데이터에 등록되지 않은 항목이에요.</li>'
       '<li>침대·소파·냉장고처럼 봉투에 들어가지 않는 큰 물건은 <a href="/waste/">대형폐기물 수수료 조회</a>에서 확인하세요.</li>'
       '</ul></section>')

tpl = open(SRC, encoding='utf-8').read()
# 지역별 데이터 페이지는 애드센스 코드 제거 (자동 갱신 때 되살아나지 않게 원본에서 제거)
tpl = re.sub(r'<script async src=\"https://pagead2\.googlesyndication\.com[^\"]*\"[^>]*></script>\n?', '', tpl)
tpl = tpl.replace('<div class="ad">${S?\'\':\'광고 자리 (애드센스 승인 후)\'}</div>', '')


def build_nav_html():
    # 대표 메뉴 8개를 한 줄로 미리 채워 넣는다 (원본 index.html과 동일 구성)
    return (
        '<a href="/" class="">전체</a>'
        '<a href="/waste/" class="waste-pill">대형폐기물</a>'
        '<a href="/bag/" class="waste-pill on">종량제봉투</a>'
        '<a href="/guide/" class="guide-pill">안내 글</a>'
        '<a href="/english-address/" class="">영문 주소</a>'
        '<a href="/severance/" class="">퇴직금</a>'
        '<a href="/unemployment/" class="">실업급여</a>'
        '<a href="/acquisition-tax/" class="">취득세</a>'
    )


NAV_HTML = build_nav_html()


def norm(s):
    return re.sub(r'\(.*?\)|\s', '', s or '')


def pval(x):
    try:
        v = int(float(x))
        return v if v > 0 else 0
    except Exception:
        return 0


def won(f):
    return f'{int(f):,}원'


def faq_html(items):
    return ('<section style="margin-top:26px"><h2>자주 묻는 질문</h2><div class="faq-list">'
            + ''.join(f'<details class="faq-item"{" open" if i == 0 else ""}><summary>{E(q)}</summary><p>{E(a)}</p></details>' for i, (q, a) in enumerate(items))
            + '</div></section>')


def page(path, title, desc, body, faq=None):
    crumbs = [{"@type": "ListItem", "position": 1, "name": "돈계산소", "item": f"{DOM}/"},
              {"@type": "ListItem", "position": 2, "name": "종량제봉투 가격", "item": f"{DOM}/bag/"}]
    if path != '/bag/':
        crumbs.append({"@type": "ListItem", "position": 3, "name": title.split(' | ')[0], "item": f"{DOM}{quote(path)}"})
    lds = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}]
    if faq:
        lds.append({"@context": "https://schema.org", "@type": "FAQPage",
                    "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    ld_tags = '\n'.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>' for x in lds)
    t = tpl.replace('<title>돈계산소</title>',
        f'<title>{E(title)}</title>\n<meta name="description" content="{E(desc)}">\n'
        f'<link rel="canonical" href="{DOM}{quote(path)}">\n<meta property="og:title" content="{E(title)}">\n'
        f'<meta property="og:description" content="{E(desc)}">\n<meta property="og:url" content="{DOM}{quote(path)}">\n'
        f'<meta property="og:type" content="website">\n<script>window.STATIC=1</script>\n'
        f'<meta name="naver-site-verification" content="6a10b8687931f345eca0e11bb38165df274e3210">\n'
        f'{ld_tags}\n'
        f'<style>.chips{{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 18px}}.chips a{{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:6px 13px;font-size:14px;text-decoration:none;font-weight:600}}'
        f'.chips a:hover{{border-color:var(--acc);color:var(--acc)}}#q{{max-width:440px}}'
        f'.kpi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin:0 0 20px}}'
        f'.kpi-card{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px 16px}}'
        f'.kpi-card span{{display:block;font-size:13px;color:var(--mute);font-weight:600}}'
        f'.kpi-card b{{display:block;font-size:22px;color:var(--acc);margin-top:3px;font-variant-numeric:tabular-nums}}'
        f'.bag-tbl-wrap{{overflow-x:auto;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:6px 14px;margin:10px 0 18px}}'
        f'.bag-tbl{{margin:0;font-size:14.5px}}.bag-tbl th,.bag-tbl td{{padding:10px 8px;white-space:nowrap}}.bag-tbl td:first-child{{white-space:normal}}'
        f'.cross-box{{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;background:var(--acc2);border:1px solid color-mix(in srgb,var(--acc) 25%,transparent);border-radius:14px;padding:16px 20px;margin:22px 0}}'
        f'.cross-box b{{display:block;font-size:16px}}.cross-box span{{font-size:14px;color:var(--mute)}}'
        f'.cross-box a{{background:var(--acc);color:#fff;padding:10px 16px;border-radius:10px;font-size:14px;font-weight:700;text-decoration:none;white-space:nowrap}}</style>', 1)
    t = re.sub(r'<meta name="claude:search"[^>]*>\n', '', t)
    t = t.replace('<body>', '<body data-page="bag">', 1)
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


def main():
    d = json.load(open(DATA, encoding='utf-8'))
    K = {k: i for i, k in enumerate(d['keys'])}

    # 기존 대형폐기물 지역 세트 (상호 연결용)
    waste_keys = set()
    if os.path.exists(WASTE_DATA):
        wd = json.load(open(WASTE_DATA, encoding='utf-8'))
        wk = {k: i for i, k in enumerate(wd['keys'])}
        for r in wd['rows']:
            sd = SIDO_ALIAS.get(r[wk['CTPV_NM']], r[wk['CTPV_NM']])
            waste_keys.add((sd, r[wk['SGG_NM']]))

    regions = OrderedDict()
    for r in d['rows']:
        # 모든 용량 가격이 0이면 건너뜀
        if not any(pval(r[K[col]]) > 0 for col, _ in SIZES):
            continue
        sido = SIDO_ALIAS.get(r[K['CTPRVN_NM']], r[K['CTPRVN_NM']])
        sgg = r[K['SIGNGU_NM']]
        if not sido:
            continue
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

    def find_rep(rs, prpos, btype, col):
        # 가정용 우선 검색
        cand = [r for r in rs if r[K['WEIGHTED_ENVLP_PRPOS']] == prpos and (btype is None or r[K['WEIGHTED_ENVLP_TYPE']] == btype) and pval(r[K[col]]) > 0]
        if not cand:
            return 0
        home = [r for r in cand if '가정' in r[K['WEIGHTED_ENVLP_TRGET']]]
        pick = home[0] if home else cand[0]
        return pval(pick[K[col]])

    urls = []
    comp_chips = ''.join(f'<a href="/bag/size/{sl}/">{E(short_t)}</a>' for sl, _, short_t, _, _, _ in COMPARISONS)

    # 1. 시군구별 페이지
    for k in keys:
        rs = regions[k]
        sl, lab, sh = slug(k), label(k), short_label(k)
        dates = sorted({r[K['REFERENCE_DATE']] for r in rs if r[K['REFERENCE_DATE']]})
        date = dates[-1] if dates else ''
        dept = next((r[K['CHRG_DEPT_NM']] for r in rs if r[K['CHRG_DEPT_NM']]), '')
        tel = next((r[K['PHONE_NUMBER']] for r in rs if r[K['PHONE_NUMBER']]), '')
        inst = next((r[K['INSTT_NM']] for r in rs if r[K['INSTT_NM']]), lab)

        # 대표 가격 KPI 추출
        kpis = []
        for k_lab, prp, bt, col in [
            ('생활쓰레기 10L', '생활쓰레기', '규격봉투', 'PRICE_10'),
            ('생활쓰레기 20L', '생활쓰레기', '규격봉투', 'PRICE_20'),
            ('생활쓰레기 50L', '생활쓰레기', '규격봉투', 'PRICE_50'),
            ('음식물 2L', '음식물쓰레기', None, 'PRICE_2'),
            ('음식물 5L', '음식물쓰레기', None, 'PRICE_5'),
        ]:
            v = find_rep(rs, prp, bt, col)
            if v:
                kpis.append((k_lab, v))
        if not kpis:
            for k_lab, prp, bt, col in [('생활 20L', '생활쓰레기', None, 'PRICE_20'), ('생활 10L', '생활쓰레기', None, 'PRICE_10')]:
                v = find_rep(rs, prp, bt, col)
                if v:
                    kpis.append((k_lab, v))

        kpi_html = ('<div class="kpi-grid">' + ''.join(f'<div class="kpi-card"><span>{E(a)}</span><b>{won(b)}</b></div>' for a, b in kpis[:4]) + '</div>') if kpis else ''
        summ_txt = ', '.join(f'{a} {won(b)}' for a, b in kpis[:3])

        # 용도별(생활쓰레기 / 음식물쓰레기) 표 생성
        groups = OrderedDict()
        for r in sorted(rs, key=lambda x: (0 if x[K['WEIGHTED_ENVLP_PRPOS']] == '생활쓰레기' else 1, x[K['WEIGHTED_ENVLP_TYPE']], x[K['WEIGHTED_ENVLP_TRGET']])):
            groups.setdefault(r[K['WEIGHTED_ENVLP_PRPOS']] or '기타', []).append(r)

        tables = ''
        for g, grs in groups.items():
            # 이 그룹에서 실제 가격이 1건 이상 존재하는 용량만 컬럼으로 표시
            used_sizes = [(col, sz) for col, sz in SIZES if any(pval(r[K[col]]) > 0 for r in grs)]
            if not used_sizes:
                continue
            th = '<tr><th>종류 · 대상 · 처리</th>' + ''.join(f'<th>{sz}</th>' for _, sz in used_sizes) + '</tr>'
            trs = ''
            for r in grs:
                info = f"<b>{E(r[K['WEIGHTED_ENVLP_TYPE']])}</b><br><small class='cap'>{E(r[K['WEIGHTED_ENVLP_TRGET']])} · {E(r[K['WEIGHTED_ENVLP_MTHD']])}</small>"
                tds = ''.join(f"<td>{won(pval(r[K[col]])) if pval(r[K[col]]) > 0 else '−'}</td>" for col, _ in used_sizes)
                trs += f'<tr><td>{info}</td>{tds}</tr>'
            tables += f'<section><h2>{E(g)} 봉투 가격</h2><div class="bag-tbl-wrap"><table class="bag-tbl">{th}{trs}</table></div></section>'

        # 같은 지역 대형폐기물 교차 링크
        if k in waste_keys:
            cross = (f'<div class="cross-box"><div><b>{E(sh)} 대형폐기물 수수료도 찾으시나요?</b>'
                     f'<span>침대·소파·냉장고 등 {E(lab)} 대형폐기물 스티커 가격 바로 보기</span></div>'
                     f'<a href="/waste/{quote(sl)}/">{E(sh)} 대형폐기물 보기 →</a></div>')
        else:
            cross = ('<div class="cross-box"><div><b>대형폐기물 수수료도 함께 확인하세요</b>'
                     '<span>전국 143개 시군구 침대·소파·냉장고 스티커 가격 비교</span></div>'
                     '<a href="/waste/">대형폐기물 조회 →</a></div>')

        lead = (f'{E(lab)}에서 판매하는 종량제봉투(쓰레기봉투) 가격을 용량별로 정리했어요.'
                + (f' 대표 가격은 {E(summ_txt)}이에요.' if summ_txt else ''))
        src_parts = [f'제공기관 {E(inst)}']
        if dept:
            src_parts.append(f'담당부서 {E(dept)}')
        if tel:
            src_parts.append(f'전화 {E(tel)}')
        if date:
            src_parts.append(f'데이터 기준일 {E(date)}')

        body = (f'<div class="crumb"><a href="/">돈계산소</a> › <a href="/bag/">종량제봉투 가격</a> › <span>{E(lab)}</span></div>'
                f'<h1>{E(sh)} 종량제봉투 가격</h1><p class="lead">{lead}</p>'
                + kpi_html + tables + cross
                + f'<h2>용량별 전국 가격 비교</h2><div class="chips">{comp_chips}</div>'
                + HOW
                + f'<p class="cap" style="margin-top:16px">출처: 공공데이터포털 「전국종량제봉투가격표준데이터」 · {" · ".join(src_parts)}. '
                  f'실제 판매 가격은 지자체 조례 개정에 따라 바뀔 수 있으니 주민센터·구청 안내를 꼭 확인하세요.</p>')
        title = f'{sh} 종량제봉투 가격 · 쓰레기봉투 10L·20L·50L ({lab}) | 돈계산소'
        desc = f'{lab} 종량제봉투 가격표. ' + (f'{summ_txt}. ' if summ_txt else '') + '생활쓰레기·음식물쓰레기·재사용 봉투 용량별 판매 가격 정리.'
        urls.append(page(f'/bag/{sl}/', title, desc, body))

    # 2. 용량별 전국 비교 페이지
    for c_slug, c_title, c_short, c_prp, c_type, c_col in COMPARISONS:
        entries = []
        for k in keys:
            v = find_rep(regions[k], c_prp, c_type, c_col)
            if v > 0:
                entries.append((k, v))
        if len(entries) < 10:
            continue
        vals = [v for _, v in entries]
        lo, hi, med = min(vals), max(vals), int(statistics.median(vals))
        lo_reg = mid_label(min(entries, key=lambda x: x[1])[0])
        hi_reg = mid_label(max(entries, key=lambda x: x[1])[0])
        tr = ''.join(
            f'<tr data-k="{E(norm(label(k)))}"><td><a href="/bag/{quote(slug(k))}/">{E(mid_label(k))}</a></td><td>{won(v)}</td></tr>'
            for k, v in sorted(entries, key=lambda x: (x[1], order.get(x[0][0], 99), x[0][1]))
        )
        other_chips = ''.join(f'<a href="/bag/size/{sl}/">{E(st)}</a>' for sl, _, st, _, _, _ in COMPARISONS if sl != c_slug)
        body = (f'<div class="crumb"><a href="/">돈계산소</a> › <a href="/bag/">종량제봉투 가격</a> › <span>{E(c_short)}</span></div>'
                f'<h1>{E(c_title)} 전국 비교</h1>'
                f'<p class="lead">전국 {len(entries)}개 시군구의 {E(c_title)}을 저렴한 순서대로 비교했어요. '
                f'최저 {won(lo)}({E(lo_reg)})부터 최고 {won(hi)}({E(hi_reg)})까지이며, 전국 중간값은 {won(med)}이에요.</p>'
                f'<div class="kpi-grid">'
                f'<div class="kpi-card"><span>전국 최저가</span><b>{won(lo)}</b></div>'
                f'<div class="kpi-card"><span>전국 중간값</span><b>{won(med)}</b></div>'
                f'<div class="kpi-card"><span>전국 최고가</span><b>{won(hi)}</b></div>'
                f'<div class="kpi-card"><span>비교 지역 수</span><b>{len(entries)}곳</b></div>'
                f'</div>'
                f'<label>지역 찾기<input id="q" placeholder="예: 강남구, 청주, 수원, 부산" autocomplete="off"></label>'
                f'<section data-g><div class="bag-tbl-wrap"><table class="bag-tbl"><tr><th>지역 (가격 낮은 순)</th><th>판매 가격</th></tr>{tr}</table></div></section>'
                f'<h2>다른 용량 전국 비교</h2><div class="chips">{other_chips}</div>'
                + HOW
                + '<p class="cap" style="margin-top:16px">출처: 공공데이터포털 「전국종량제봉투가격표준데이터」 (가정용 기준). '
                  '자료가 없는 지역은 표시되지 않으며 실제 가격은 관할 지자체 안내를 확인하세요.</p>' + FILTER_JS)
        title = f'{c_title} 전국 비교 · 시군구별 순위 | 돈계산소'
        desc = f'전국 {len(entries)}개 시군구 {c_title} 비교. 최저 {won(lo)}, 중간값 {won(med)}, 최고 {won(hi)}.'
        urls.append(page(f'/bag/size/{c_slug}/', title, desc, body))

    # 3. 전국 목록 페이지 (/bag/)
    by_sido = OrderedDict()
    for k in keys:
        by_sido.setdefault(k[0], []).append(k)
    secs = ''.join(
        f'<section data-g><h2>{E(s)} ({len(ks)})</h2><div class="chips">'
        + ''.join(f'<a data-k="{E(norm(label(k)))}" href="/bag/{quote(slug(k))}/">{E(short_label(k))}</a>' for k in ks)
        + '</div></section>' for s, ks in by_sido.items()
    )
    body = ('<div class="crumb"><a href="/">돈계산소</a> › <span>종량제봉투 가격</span></div>'
            '<h1>전국 종량제봉투 가격 조회</h1>'
            f'<p class="lead">전국 {len(keys)}개 시군구의 생활쓰레기·음식물쓰레기·재사용 종량제봉투 가격을 용량별로 정리했어요. '
            '사는 지역을 고르면 5L·10L·20L·50L·75L 판매 가격이 바로 나와요.</p>'
            '<label>지역 찾기<input id="q" placeholder="예: 강남구, 수원, 청주, 해운대" autocomplete="off"></label>'
            f'<h2>용량별 전국 가격 비교</h2><div class="chips">{comp_chips}</div>'
            + secs
            + '<div class="cross-box"><div><b>침대·소파·냉장고 버리는 비용도 찾으시나요?</b>'
              '<span>전국 143개 시군구 대형폐기물 스티커 가격과 무료 방문수거 안내</span></div>'
              '<a href="/waste/">대형폐기물 수수료 조회 →</a></div>'
            + HOW + faq_html(BAG_FAQ)
            + '<p class="cap" style="margin-top:16px">출처: 공공데이터포털 「전국종량제봉투가격표준데이터」. '
              '공공데이터에 등록된 시군구 기준으로 매달 자동 확인하며, 목록에 없거나 변경된 가격은 구청·시청 홈페이지에서 확인하세요.</p>' + FILTER_JS)
    urls.insert(0, page('/bag/', '전국 종량제봉투 가격 조회 · 쓰레기봉투 10L·20L·50L 시군구별 | 돈계산소',
                        f'전국 {len(keys)}개 시군구 종량제봉투(생활·음식물·재사용) 용량별 가격표와 20L·10L·50L 전국 비교.', body, faq=BAG_FAQ))

    # sitemap: 기존 /bag/ 주소를 지우고 새로 넣기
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
        x = re.sub(r'<url><loc>[^<]*/bag/[^<]*</loc>(<lastmod>[^<]*</lastmod>)?</url>\n', '', x)
        x = x.replace('</urlset>', ''.join(f'<url><loc>{DOM}{quote(u)}</loc><lastmod>{_lm(u)}</lastmod></url>\n' for u in urls) + '</urlset>')
        open(sm, 'w', encoding='utf-8', newline='\n').write(x)
    print(len(urls), 'bag pages', f'({len(keys)} regions, {len(urls) - len(keys) - 1} size comparisons)')


if __name__ == '__main__':
    main()
