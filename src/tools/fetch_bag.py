"""공공데이터포털 '전국종량제봉투가격표준데이터'(PK 15025538)를 받아 src/data/bag.json으로 저장."""
import json, os, sys, time, urllib.request, urllib.parse

PK = '15025538'
BASE = 'https://www.data.go.kr'
UA = {'User-Agent': 'Mozilla/5.0', 'Referer': f'{BASE}/data/{PK}/standard.do', 'X-Requested-With': 'XMLHttpRequest'}
OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'bag.json')
KEYS = [
    'CTPRVN_NM', 'SIGNGU_NM', 'WEIGHTED_ENVLP_TYPE', 'WEIGHTED_ENVLP_MTHD',
    'WEIGHTED_ENVLP_PRPOS', 'WEIGHTED_ENVLP_TRGET',
    'PRICE_1', 'PRICE_1_HALF', 'PRICE_2', 'PRICE_2_HALF', 'PRICE_3', 'PRICE_5',
    'PRICE_10', 'PRICE_20', 'PRICE_30', 'PRICE_50', 'PRICE_60', 'PRICE_75',
    'PRICE_100', 'PRICE_120', 'PRICE_125',
    'CHRG_DEPT_NM', 'PHONE_NUMBER', 'REFERENCE_DATE', 'INSTT_NM',
]


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            print('retry', i, e, file=sys.stderr)
            time.sleep(5 * (i + 1))
    raise SystemExit('data.go.kr 접속 실패')


def main():
    h = get(f'{BASE}/download/columList.json?pk={PK}&ext=JSON')
    total, cols, svc = h['totalCount'], h['tableVO']['colNmList'], h['tableVO']['svcTableNm']
    rows, per = [], 5000
    for page in range(1, (total + per - 1) // per + 1):
        q = [('colNmList', c) for c in cols] + [('totalCount', total), ('svcTableNm', svc), ('perPage', per), ('page', page)]
        data = get(f'{BASE}/download/standard.json?publicDataPk={PK}&' + urllib.parse.urlencode(q))
        rows += [[str(r.get(k) or '').strip() for k in KEYS] for r in data]
    print('rows', len(rows), 'of', total)
    if len(rows) < total * 0.9 or len(rows) < 200:
        raise SystemExit('받은 행 수가 너무 적어 저장하지 않음')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({'keys': KEYS, 'rows': rows}, open(OUT, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
