import os,re,json,html
SRC=os.path.join(os.path.dirname(__file__),'..','index.html')
OUT=os.path.join(os.path.dirname(__file__),'..','dist')
DOM='https://dongyesanso.com'
s=open(SRC,encoding='utf-8').read()
calcs=re.findall(r"\{id:'([a-z\-]+)',name:'([^']+)',vol:'[^']*',desc:'([^']+)'",s)

# Extract FAQ items per calculator from src/index.html for FAQPage JSON-LD
FAQS={}
blocks=re.split(r"(?=\{id:'[a-z\-]+',name:')",s)
for blk in blocks:
    m=re.match(r"\{id:'([a-z\-]+)'",blk)
    if not m: continue
    fm=re.search(r"faq:\[(.*?)\]\}",blk,re.S)
    if fm:
        pairs=re.findall(r"\['([^']+)','([^']+)'\]",fm.group(1))
        if pairs: FAQS[m.group(1)]=pairs

def make_ld(pid,title,desc):
    path='/' if pid=='home' else f'/{pid}/'
    url=DOM+path
    items=[]
    if pid=='home':
        items.append({"@context":"https://schema.org","@type":"WebSite","name":"돈계산소","url":DOM+"/","description":desc,"inLanguage":"ko"})
    elif pid in dict((i,n) for i,n,_ in calcs):
        cname=dict((i,n) for i,n,_ in calcs)[pid]
        items.append({"@context":"https://schema.org","@type":"SoftwareApplication","name":cname,"applicationCategory":"FinanceApplication","operatingSystem":"All","offers":{"@type":"Offer","price":"0","priceCurrency":"KRW"},"url":url,"description":desc,"inLanguage":"ko"})
        items.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"돈계산소","item":DOM+"/"},{"@type":"ListItem","position":2,"name":cname,"item":url}]})
        if pid in FAQS:
            items.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQS[pid]]})
    return ''.join(f'\n<script type="application/ld+json">{json.dumps(x,ensure_ascii=False,separators=(",",":"))}</script>' for x in items)

pages=[('home','돈계산소 | 퇴직금·실업급여·취득세·전기요금·종량제봉투·대형폐기물 2027','퇴직금, 실업급여, 부가세, 4대보험, 취득세, 전기요금, 주식 물타기, 대형폐기물, 전국 종량제봉투 가격까지. 2027년 최신 요율과 공식 공공데이터로 바로 확인하는 무료 생활 돈 계산기 모음.','')]
for i,n,d in calcs: pages.append((i,f'{n} | 돈계산소' if i=='english-address' else f'{n} 2027 | 돈계산소',f'{d}. 해외직구·해외배송 입력 칸에 맞게 나눠 복사하는 무료 {n}.' if i=='english-address' else f'{d}. 2027년 기준 최신 요율로 바로 계산하는 무료 {n}.',''))
static={
'about':('소개','돈계산소 소개','<h1>돈계산소 소개</h1><div class="page"><p>돈계산소는 사장님, 알바생, 직장인이 자주 궁금해하는 돈 계산을 숫자만 넣으면 바로 해주는 무료 계산기 모음이에요.</p><p>작은 가게를 운영하며 배달앱 수수료, 알바 주휴수당, 부가세를 직접 계산해 보던 경험에서 시작했어요. 모든 계산기는 고용노동부, 국세청, 행정안전부, 한국전력공사, 국민건강보험공단 등에서 공개한 법령과 요율을 바탕으로 만들고, 요율이 바뀌면 업데이트해요.</p><h2>꼭 알아두세요</h2><p>계산 결과는 참고용 추정치예요. 실제 금액은 개인 상황과 회사 규정, 법령 개정에 따라 달라질 수 있으니 중요한 결정 전에는 해당 기관에 꼭 확인하세요.</p></div>'),
'privacy':('개인정보처리방침','돈계산소 개인정보처리방침','<h1>개인정보처리방침</h1><div class="page"><p>돈계산소(이하 "사이트")는 회원가입이 없고, 계산기에 입력한 숫자는 이용자의 브라우저 안에서만 계산되며 서버로 전송되거나 저장되지 않아요.</p><h2>광고와 쿠키</h2><p>사이트는 운영비 마련을 위해 Google 애드센스 광고를 게재할 수 있어요. Google을 포함한 제3자 광고 업체는 쿠키를 사용해 이용자의 이전 방문 기록을 바탕으로 광고를 보여줄 수 있어요. 이용자는 <a href="https://www.google.com/settings/ads">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있어요. 자세한 내용은 <a href="https://policies.google.com/technologies/ads">Google 광고 정책</a>을 참고하세요.</p><h2>방문 통계</h2><p>사이트 개선을 위해 방문자 수와 같은 익명 통계를 수집할 수 있어요. 개인을 식별하는 정보는 수집하지 않아요.</p><h2>문의</h2><p>개인정보 관련 문의는 <a href="/contact/">문의 페이지</a>를 이용해 주세요.</p><p>시행일: 2026년 12월 18일</p></div>'),
'terms':('이용약관','돈계산소 이용약관','<h1>이용약관</h1><div class="page"><h2>서비스 내용</h2><p>돈계산소는 생활 돈 계산기와 공공데이터 기반 지역 정보를 무료로 제공하는 참고용 정보 사이트예요.</p><h2>계산 결과의 성격</h2><p>모든 계산 결과는 공개된 법령과 발표 자료를 바탕으로 한 참고용 추정치이며, 실제 금액과 다를 수 있어요. 중요한 결정 전에는 고용노동부, 국세청 등 해당 기관에 확인하세요. 법령 원문은 <a href="https://www.law.go.kr">국가법령정보센터</a>에서 확인할 수 있어요.</p><h2>책임의 한계</h2><p>사이트 정보의 오류나 누락으로 생긴 손해에 대해 운영자는 법령이 정한 범위 안에서만 책임을 져요. 요율과 수수료는 바뀔 수 있으며, 각 페이지의 기준일을 함께 확인해 주세요.</p><h2>문의</h2><p>오류 제보는 <a href="/contact/">문의 페이지</a>를 이용해 주세요.</p><p>시행일: 2026년 12월 27일</p></div>'),
'contact':('문의','돈계산소 문의','<h1>문의</h1><div class="page"><p>계산이 틀렸거나, 있었으면 하는 계산기가 있으면 알려주세요. 확인 후 고칠게요.</p><p>이메일: <b>luckyball645@gmail.com</b></p></div>'),
}
def make_nav(pid=''):
    on_all = ' on' if pid == 'home' else ''
    on_guide = ' on' if str(pid).startswith('guide') else ''
    items = [
        ('/', f'class="{on_all.strip()}"', '전체'),
        ('/waste/', 'class="waste-pill"', '대형폐기물'),
        ('/bag/', 'class="waste-pill"', '종량제봉투'),
        ('/guide/', f'class="guide-pill{on_guide}"', '안내 글'),
        ('/english-address/', f'class="{"on" if pid == "english-address" else ""}"', '영문 주소'),
        ('/severance/', f'class="{"on" if pid == "severance" else ""}"', '퇴직금'),
        ('/unemployment/', f'class="{"on" if pid == "unemployment" else ""}"', '실업급여'),
        ('/acquisition-tax/', f'class="{"on" if pid == "acquisition-tax" else ""}"', '취득세'),
    ]
    return ''.join(f'<a href="{h}" {c}>{lab}</a>' for h, c, lab in items)

def page(pid,title,desc,body=''):
    path='/' if pid=='home' else f'/{pid}/'
    ld=make_ld(pid,title,desc)
    t=s.replace('<title>돈계산소</title>',f'<title>{html.escape(title)}</title>\n<meta name="description" content="{html.escape(desc)}">\n<link rel="canonical" href="{DOM}{path}">\n<meta property="og:title" content="{html.escape(title)}">\n<meta property="og:description" content="{html.escape(desc)}">\n<meta property="og:url" content="{DOM}{path}">\n<meta property="og:type" content="website">\n<script>window.STATIC=1</script>\n<meta name="naver-site-verification" content="6a10b8687931f345eca0e11bb38165df274e3210">{ld}',1)
    t=re.sub(r'<meta name="claude:search"[^>]*>\n','',t)
    t=t.replace('<body>',f'<body data-page="{pid}">',1)
    t=t.replace('<a class="logo" href="./" id="logo">','<a class="logo" href="/" id="logo">',1)
    t=t.replace('<nav class="scroll" id="nav"></nav>',f'<nav class="scroll" id="nav">{make_nav(pid)}</nav>',1)
    if body: t=t.replace('<main class="wrap" id="app"></main>',f'<main class="wrap" id="app">{body}</main>')
    t=t.replace(' · 미리보기 버전','')
    t=t.replace('<p>요율 기준일:','<nav><a href="/about/">소개</a><a href="/privacy/">개인정보처리방침</a><a href="/terms/">이용약관</a><a href="/contact/">문의</a></nav><p>요율 기준일:')
    d=os.path.join(OUT,'' if pid=='home' else pid);os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(t)
    return path

GUIDE_PAGES=[('guide', '돈 계산 안내 글', '<h1>돈 계산 안내 글</h1><div class="page"><p>계산기 숫자 뒤에 있는 조건과 자주 틀리는 점을 쉬운 말로 정리했어요.</p><ul><li><a href="/guide/severance-mistakes/">퇴직금 계산할 때 자주 틀리는 것</a></li><li><a href="/guide/juhyu-conditions/">주휴수당 받는 조건</a></li><li><a href="/guide/unemployment-180/">실업급여 180일, 실제로는 몇 개월 일해야 할까</a></li><li><a href="/guide/vat-general-simple/">일반과세자와 간이과세자, 부가세 계산이 다른 이유</a></li><li><a href="/guide/insurance-meal/">식대 20만 원이 4대보험료를 줄이는 이유</a></li><li><a href="/guide/annual-leave-promotion/">안 쓴 연차, 무조건 돈으로 받을 수 있을까</a></li><li><a href="/guide/freelance-33/">3.3% 떼고 받으면 세금이 끝난 걸까</a></li><li><a href="/guide/loan-repayment/">원리금균등과 원금균등, 어느 쪽이 유리할까</a></li><li><a href="/guide/dsr-ltv/">DSR과 LTV, 대출 한도는 어느 쪽으로 정해질까</a></li><li><a href="/guide/electricity-tier/">전기요금 누진제, 구간을 넘으면 전체에 높은 요금이 붙을까</a></li><li><a href="/guide/english-address-howto/">영문 주소 쓰는 법, 동·호수부터 해외직구 칸까지</a></li></ul></div>'), ('guide/severance-mistakes', '퇴직금 계산할 때 자주 틀리는 것', '<h1>퇴직금 계산할 때 자주 틀리는 것</h1><div class="page"><p>퇴직금은 월급에 근속연수를 곱한 금액이 아니에요. 퇴사 전 3개월 임금으로 구한 1일 평균임금에 30일과 재직연수를 곱해요. 그래서 마지막 3개월에 상여금이나 연차수당이 있었는지가 금액을 바꿉니다.</p><p>자주 틀리는 점은 세 가지예요. 첫째, 1년 미만이면 퇴직금이 없어요. 같은 곳에서 365일 이상, 4주 평균 주 15시간 이상 일해야 해요. 둘째, 알바나 5인 미만 사업장도 조건을 채우면 받을 수 있어요. 셋째, 퇴직금은 세금을 떼고 입금되고, 만 55세 미만은 원칙적으로 IRP 계좌로 받아요.</p><p>지급 기한은 퇴직일로부터 14일 이내예요. 합의 없이 늦어지면 고용노동부(1350)에 상담할 수 있어요. 내 금액이 궁금하면 아래 계산기에 입사일과 퇴사일, 최근 3개월 급여를 넣어 보세요.</p><p><a href="/severance/">→ 퇴직금 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/juhyu-conditions', '주휴수당 받는 조건', '<h1>주휴수당 받는 조건</h1><div class="page"><p>주휴수당은 주 15시간 이상 일하고 정해진 근무일을 모두 출근하면 받아요. 5인 미만 사업장도 줘야 해요. 금액은 (주 근무시간÷40)×8×시급으로, 주 40시간을 넘으면 8시간분이 상한이에요.</p><p>지각이나 조퇴는 결근이 아니어서 주휴수당이 사라지지 않아요. 반대로 무단결근으로 하루를 빠지면 그 주 주휴수당은 발생하지 않아요. 주 15시간을 살짝 넘기는 일정이라면 근무시간 기록을 남겨 두는 게 좋아요.</p><p>예를 들어 시급 10,700원으로 주 20시간 일하면 주휴수당은 42,800원이에요. 내 일정으로 계산해 보세요.</p><p><a href="/juhyu/">→ 주휴수당 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/unemployment-180', '실업급여 180일, 실제로는 몇 개월 일해야 할까', '<h1>실업급여 180일, 실제로는 몇 개월 일해야 할까</h1><div class="page"><p>실업급여는 퇴사 전 18개월 동안 고용보험 피보험 단위기간이 180일 이상이어야 해요. 이 180일은 달력 날짜가 아니라 보수 지급의 기초가 된 날을 세는 거라, 주 5일 근무하면 주휴일까지 포함해 주 6일씩 쌓여요.</p><p>그래서 보통 약 7개월 정도 일해야 180일이 채워져요. 자발적 퇴사는 원칙적으로 받을 수 없지만 임금 체불이나 왕복 3시간 이상 출퇴근 같은 정당한 사유가 인정되면 예외가 있어요.</p><p>받는 날수는 나이와 가입기간에 따라 120일에서 270일까지 달라져요. 내 조건으로 총액을 계산해 보세요.</p><p><a href="/unemployment/">→ 실업급여 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/vat-general-simple', '일반과세자와 간이과세자, 부가세 계산이 다른 이유', '<h1>일반과세자와 간이과세자, 부가세 계산이 다른 이유</h1><div class="page"><p>일반과세자는 매출세액에서 매입세액을 빼서 부가세를 내요. 물건을 사 올 때 낸 부가세를 돌려받는 구조예요. 간이과세자는 매출에 업종별 부가가치율과 10%를 곱하는 간편한 방식을 써요.</p><p>간이과세자 기준은 직전 연 매출 1억 400만 원 미만이에요. 매출이 4,800만 원 미만이면 납부는 면제되지만 신고는 꼭 해야 해요. 신고 시기는 일반과세자가 연 2회, 간이과세자가 연 1회예요.</p><p>내 매출과 매입을 넣으면 예상 납부액을 바로 확인할 수 있어요.</p><p><a href="/vat/">→ 부가세 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/insurance-meal', '식대 20만 원이 4대보험료를 줄이는 이유', '<h1>식대 20만 원이 4대보험료를 줄이는 이유</h1><div class="page"><p>4대보험료는 월급 전체가 아니라 보수월액을 기준으로 매겨져요. 식대나 자가운전보조금 같은 비과세 급여는 보수월액에서 빠지기 때문에, 같은 월급이라도 비과세 항목이 있으면 보험료가 줄어요.</p><p>2027년 국민연금은 근로자와 회사가 각 5%씩 내요. 건강보험과 장기요양, 고용보험까지 합치면 월급 300만 원 기준 근로자 부담은 약 31만 5,000원이에요. 산재보험료는 회사가 전액 부담해 월급에서 빠지지 않아요.</p><p>비과세 금액을 바꿔 넣으며 보험료가 얼마나 달라지는지 확인해 보세요.</p><p><a href="/insurance/">→ 4대보험 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/annual-leave-promotion', '안 쓴 연차, 무조건 돈으로 받을 수 있을까', '<h1>안 쓴 연차, 무조건 돈으로 받을 수 있을까</h1><div class="page"><p>연차는 입사 1년 미만이면 매달 개근할 때 1일씩, 1년 이상 80% 이상 출근하면 15일이 생겨요. 3년차부터는 2년마다 1일씩 늘어 최대 25일까지예요.</p><p>안 쓴 연차는 원칙적으로 수당으로 받지만, 회사가 법령에 따라 적법한 사용 촉진 절차를 진행했다면 수당 지급 의무가 면제될 수 있어요. 촉진 통보를 받았다면 기한 안에 사용 계획을 내는 게 중요해요.</p><p>입사일을 넣으면 올해 연차 개수와 수당 예상액을 확인할 수 있어요.</p><p><a href="/annual-leave/">→ 연차 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/freelance-33', '3.3% 떼고 받으면 세금이 끝난 걸까', '<h1>3.3% 떼고 받으면 세금이 끝난 걸까</h1><div class="page"><p>프리랜서 대금에서 떼는 3.3%는 소득세 3%와 지방소득세 0.3%를 미리 낸 원천징수예요. 세금이 끝난 게 아니라 다음 해 5월 종합소득세 신고 때 실제 세금과 비교해 정산해요.</p><p>소득이 적거나 경비가 많으면 미리 낸 세금을 돌려받는 경우가 많아요. 반대로 소득이 많으면 추가로 낼 수도 있어요. 계약서 형식이 3.3%여도 실제로 출퇴근하며 지휘감독을 받으면 근로자로 인정돼 주휴수당이나 퇴직금 대상이 될 수 있어요.</p><p>받을 금액을 넣으면 떼이는 세금과 실수령액을 바로 확인할 수 있어요.</p><p><a href="/freelance/">→ 3.3% 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/loan-repayment', '원리금균등과 원금균등, 어느 쪽이 유리할까', '<h1>원리금균등과 원금균등, 어느 쪽이 유리할까</h1><div class="page"><p>원리금균등은 매달 같은 금액을 갚아 계획 세우기 편하지만 초반에는 이자 비중이 커요. 원금균등은 원금을 똑같이 나눠 갚아서 총 이자가 가장 적지만 첫 달 부담이 커요.</p><p>예를 들어 1억 원을 연 4%로 30년 빌리면 원리금균등 월 상환액은 약 47만 7,000원이에요. 만기일시는 매달 이자만 내서 부담은 작지만 마지막에 원금을 한 번에 갚아야 해요. 중도상환 계획이 있다면 수수료 면제 시점도 함께 봐야 해요.</p><p>금액과 금리, 기간을 바꿔 넣으며 세 방식을 비교해 보세요.</p><p><a href="/loan/">→ 대출이자 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/dsr-ltv', 'DSR과 LTV, 대출 한도는 어느 쪽으로 정해질까', '<h1>DSR과 LTV, 대출 한도는 어느 쪽으로 정해질까</h1><div class="page"><p>LTV는 집값 대비 빌릴 수 있는 비율이고, DSR은 연소득 대비 연간 원리금 상환액 비율이에요. 실제 대출 한도는 둘 중 더 적은 쪽으로 정해져요. 집값이 비싸도 소득이 낮으면 DSR에서 막힐 수 있어요.</p><p>스트레스 DSR은 한도 심사 때만 실제 금리에 가산금리를 더해 보수적으로 계산해요. 실제 내는 이자가 오르는 건 아니에요. 규제지역 여부와 생애최초 여부에 따라 LTV 비율도 달라져요.</p><p>연소득과 기존 대출을 넣으면 내 DSR과 최대 한도를 확인할 수 있어요.</p><p><a href="/dsr/">→ DSR 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/electricity-tier', '전기요금 누진제, 구간을 넘으면 전체에 높은 요금이 붙을까', '<h1>전기요금 누진제, 구간을 넘으면 전체에 높은 요금이 붙을까</h1><div class="page"><p>전기요금 누진제는 구간을 넘는 사용량에만 높은 단가가 붙어요. 기타 계절 기준 200kWh까지는 1단계, 200에서 400kWh 사이는 2단계, 그 이상은 3단계 단가예요. 여름철(7~8월)에는 구간이 300·450kWh로 완화돼요.</p><p>요금에는 기본요금과 전력량요금 외에 기후환경요금, 연료비조정단가가 붙고, 마지막에 부가세 10%와 전력산업기반기금 2.7%가 더해져요. 아파트(고압)와 단독주택(저압)은 단가가 달라요.</p><p>이번 달 사용량을 넣으면 예상 요금을 단계별로 확인할 수 있어요.</p><p><a href="/electricity/">→ 전기요금 계산기로 바로 계산하기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 실제 금액과 조건은 개인 상황과 기관 기준에 따라 달라질 수 있어요. (2026-12-27 작성)</p></div>'), ('guide/english-address-howto', '영문 주소 쓰는 법, 동·호수부터 해외직구 칸까지', '<h1>영문 주소 쓰는 법, 동·호수부터 해외직구 칸까지</h1><div class="page"><p>영문 주소는 한글과 순서가 반대예요. 한글은 시·도부터 큰 단위 순서로 쓰지만, 영문은 호수·동 같은 작은 단위부터 써요. 예를 들어 서울특별시 강남구 테헤란로 123, 101동 1203호는 1203-ho, 101-dong, 123, Teheran-ro, Gangnam-gu, Seoul 순서가 돼요.</p><p>해외직구 사이트 입력 칸은 보통 이렇게 나눠요. Address 1에는 동·호수와 도로명·건물번호까지, Address 2에는 건물명 같은 나머지 상세주소, City에는 시·군 이름, State/Province에는 도 이름, ZIP/Postal Code에는 5자리 우편번호를 넣어요. 서울·부산 같은 광역시는 City와 State에 같은 이름을 넣으면 돼요.</p><p>자주 틀리는 점은 세 가지예요. 첫째, 동·호수를 빼먹으면 배송 기사가 집을 찾기 어려워요. 둘째, 우편번호를 안 넣으면 배송이 늦어지거나 반송될 수 있어요. 셋째, 도로명 영문 표기는 공식 주소 데이터와 다를 수 있어서, 여권이나 계약서 같은 중요한 서류는 행정안전부 주소정보누리집(juso.go.kr)에서 공식 영문주소를 확인하는 게 좋아요.</p><p>내 주소를 넣으면 동·호수까지 붙여 칸별로 복사할 수 있게 나눠 드려요.</p><p><a href="/english-address/">→ 영문 주소 변환기로 바로 바꾸기</a> · <a href="/guide/">안내 글 목록</a></p><p class="cap">이 글은 일반적인 안내예요. 공식 영문주소는 주소정보누리집(juso.go.kr)에서 확인할 수 있어요. (2026-12-27 작성)</p></div>')]
urls=[page(*p) for p in pages]+[page(k,t+' | 돈계산소',t,b) for k,t,b in GUIDE_PAGES]+[page(k,v[1]+' | 돈계산소',v[1],v[2]) for k,v in static.items()]
# 브랜드 404 페이지 (GitHub Pages가 없는 주소에서 보여줌, sitemap에는 넣지 않음)
_t=s.replace('<title>돈계산소</title>','<title>페이지를 찾을 수 없어요 | 돈계산소</title>\n<meta name="robots" content="noindex">\n<script>window.STATIC=1</script>',1)
_t=_t.replace('<body>','<body data-page="404">',1)
_t=_t.replace('<a class="logo" href="./" id="logo">','<a class="logo" href="/" id="logo">',1)
_t=_t.replace('<nav class="scroll" id="nav"></nav>',f'<nav class="scroll" id="nav">{make_nav("404")}</nav>',1)
_t=_t.replace('<main class="wrap" id="app"></main>','<main class="wrap" id="app"><h1>페이지를 찾을 수 없어요</h1><div class="page"><p>주소가 바뀌었거나 없어진 페이지예요.</p><p><a href="/">돈계산소 홈으로 가기</a> · <a href="/waste/">대형폐기물 수수료</a> · <a href="/bag/">종량제봉투 가격</a> · <a href="/guide/">안내 글</a></p></div></main>')
_t=_t.replace(' · 미리보기 버전','')
_t=_t.replace('<p>요율 기준일:','<nav><a href="/about/">소개</a><a href="/privacy/">개인정보처리방침</a><a href="/terms/">이용약관</a><a href="/contact/">문의</a></nav><p>요율 기준일:')
open(os.path.join(OUT,'404.html'),'w',encoding='utf-8').write(_t)
open(os.path.join(OUT,'sitemap.xml'),'w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{DOM}{u}</loc></url>\n' for u in urls)+'</urlset>\n')
open(os.path.join(OUT,'robots.txt'),'w',encoding='utf-8').write(f'User-agent: *\nAllow: /\nSitemap: {DOM}/sitemap.xml\n')
open(os.path.join(OUT,'CNAME'),'w',encoding='utf-8').write('dongyesanso.com\n')
open(os.path.join(OUT,'ads.txt'),'w',encoding='utf-8').write('google.com, pub-1072332630095582, DIRECT, f08c47fec0942fa0\n')
print(len(urls),'pages',f'(FAQ schema: {len(FAQS)} calcs)')
# 대형폐기물(/waste/) 및 종량제봉투(/bag/) 페이지도 같이 만들고 sitemap에 넣기
import subprocess,sys
if os.path.exists(os.path.join(os.path.dirname(__file__),'..','data','waste.json')):
    subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),'build_waste.py'),OUT],check=True)
if os.path.exists(os.path.join(os.path.dirname(__file__),'..','data','bag.json')):
    subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),'build_bag.py'),OUT],check=True)
