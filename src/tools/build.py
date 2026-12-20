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
for i,n,d in calcs: pages.append((i,f'{n} 2027 | 돈계산소',f'{d}. 2027년 기준 최신 요율로 바로 계산하는 무료 {n}.',''))
static={
'about':('소개','돈계산소 소개','<h1>돈계산소 소개</h1><div class="page"><p>돈계산소는 사장님, 알바생, 직장인이 자주 궁금해하는 돈 계산을 숫자만 넣으면 바로 해주는 무료 계산기 모음이에요.</p><p>작은 가게를 운영하며 배달앱 수수료, 알바 주휴수당, 부가세를 직접 계산해 보던 경험에서 시작했어요. 모든 계산기는 고용노동부, 국세청, 행정안전부, 한국전력공사, 국민건강보험공단 등에서 공개한 법령과 요율을 바탕으로 만들고, 요율이 바뀌면 업데이트해요.</p><h2>꼭 알아두세요</h2><p>계산 결과는 참고용 추정치예요. 실제 금액은 개인 상황과 회사 규정, 법령 개정에 따라 달라질 수 있으니 중요한 결정 전에는 해당 기관에 꼭 확인하세요.</p></div>'),
'privacy':('개인정보처리방침','돈계산소 개인정보처리방침','<h1>개인정보처리방침</h1><div class="page"><p>돈계산소(이하 "사이트")는 회원가입이 없고, 계산기에 입력한 숫자는 이용자의 브라우저 안에서만 계산되며 서버로 전송되거나 저장되지 않아요.</p><h2>광고와 쿠키</h2><p>사이트는 운영비 마련을 위해 Google 애드센스 광고를 게재할 수 있어요. Google을 포함한 제3자 광고 업체는 쿠키를 사용해 이용자의 이전 방문 기록을 바탕으로 광고를 보여줄 수 있어요. 이용자는 <a href="https://www.google.com/settings/ads">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있어요. 자세한 내용은 <a href="https://policies.google.com/technologies/ads">Google 광고 정책</a>을 참고하세요.</p><h2>방문 통계</h2><p>사이트 개선을 위해 방문자 수와 같은 익명 통계를 수집할 수 있어요. 개인을 식별하는 정보는 수집하지 않아요.</p><h2>문의</h2><p>개인정보 관련 문의는 <a href="/contact/">문의 페이지</a>를 이용해 주세요.</p><p>시행일: 2026년 12월 18일</p></div>'),
'contact':('문의','돈계산소 문의','<h1>문의</h1><div class="page"><p>계산이 틀렸거나, 있었으면 하는 계산기가 있으면 알려주세요. 확인 후 고칠게요.</p><p>이메일: <b>luckyball645@gmail.com</b></p></div>'),
}
def page(pid,title,desc,body=''):
    path='/' if pid=='home' else f'/{pid}/'
    ld=make_ld(pid,title,desc)
    t=s.replace('<title>돈계산소</title>',f'<title>{html.escape(title)}</title>\n<meta name="description" content="{html.escape(desc)}">\n<link rel="canonical" href="{DOM}{path}">\n<meta property="og:title" content="{html.escape(title)}">\n<meta property="og:description" content="{html.escape(desc)}">\n<meta property="og:url" content="{DOM}{path}">\n<meta property="og:type" content="website">\n<script>window.STATIC=1</script>\n<meta name="naver-site-verification" content="6a10b8687931f345eca0e11bb38165df274e3210">{ld}',1)
    t=re.sub(r'<meta name="claude:search"[^>]*>\n','',t)
    t=t.replace('<body>',f'<body data-page="{pid}">',1)
    if body: t=t.replace('<main class="wrap" id="app"></main>',f'<main class="wrap" id="app">{body}</main>')
    t=t.replace(' · 미리보기 버전','')
    t=t.replace('<p>요율 기준일:','<nav><a href="/about/">소개</a><a href="/privacy/">개인정보처리방침</a><a href="/contact/">문의</a></nav><p>요율 기준일:')
    d=os.path.join(OUT,'' if pid=='home' else pid);os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(t)
    return path
urls=[page(*p) for p in pages]+[page(k,v[1]+' | 돈계산소',v[1],v[2]) for k,v in static.items()]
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
