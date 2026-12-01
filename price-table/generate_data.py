"""가상 항공권 시세 생성기.
실제 크롤링으로 바꿀 때는 fetch_prices() 안만 교체하면 됩니다.
실행: python3 generate_data.py  ->  data.js 생성 (index.html이 읽음)
"""
import json, random, datetime

ROUTES = [  # (코드, 도시, 지역, 기준가(원), 항공사들)
    ("NRT", "도쿄(나리타)", "일본", 320000, ["대한항공", "아시아나", "진에어", "제주항공"]),
    ("KIX", "오사카", "일본", 280000, ["대한항공", "피치", "티웨이", "제주항공"]),
    ("FUK", "후쿠오카", "일본", 190000, ["대한항공", "에어부산", "진에어"]),
    ("TPE", "타이베이", "대만", 260000, ["대한항공", "에바항공", "티웨이"]),
    ("HKG", "홍콩", "중화권", 380000, ["캐세이퍼시픽", "대한항공", "에어프레미아"]),
    ("BKK", "방콕", "동남아", 410000, ["대한항공", "타이항공", "진에어", "이스타항공"]),
    ("DAD", "다낭", "동남아", 330000, ["대한항공", "비엣젯", "제주항공", "티웨이"]),
    ("SIN", "싱가포르", "동남아", 470000, ["싱가포르항공", "대한항공", "스쿠트"]),
    ("GUM", "괌", "대양주", 520000, ["대한항공", "진에어", "제주항공"]),
    ("CDG", "파리", "유럽", 1450000, ["대한항공", "에어프랑스", "아시아나"]),
    ("LAX", "로스앤젤레스", "미주", 1250000, ["대한항공", "아시아나", "델타"]),
    ("JFK", "뉴욕", "미주", 1680000, ["대한항공", "아시아나", "델타", "유나이티드"]),
]
CLASSES = {"이코노미": 1.0, "비즈니스": 3.1}
DAYS = 14

def fetch_prices(rng):
    rows = []
    today = datetime.date(2026, 12, 1)
    for code, city, region, base, airlines in ROUTES:
        for al in airlines:
            lcc = al in ("진에어", "제주항공", "티웨이", "에어부산", "이스타항공", "비엣젯", "피치", "스쿠트", "에어프레미아")
            for cls, mult in CLASSES.items():
                if lcc and cls == "비즈니스":
                    continue
                level = base * mult * (0.72 if lcc else 1.0) * rng.uniform(0.92, 1.1)
                hist, p = [], level
                for _ in range(DAYS):
                    p = max(level * 0.7, min(level * 1.35, p * rng.uniform(0.95, 1.055)))
                    hist.append(int(round(p, -2)))
                rows.append({
                    "route": f"ICN→{code}", "city": city, "region": region,
                    "airline": al, "cls": cls, "type": "LCC" if lcc else "FSC",
                    "history": hist, "price": hist[-1],
                    "prev": hist[-2], "min": min(hist), "avg": int(round(sum(hist) / DAYS, -2)),
                    "stock": rng.choice(["여유", "여유", "여유", "잔여 소수", "마감임박"]),
                })
    return rows, today

if __name__ == "__main__":
    rows, today = fetch_prices(random.Random(20261201))
    out = {"updated": f"{today} 09:00", "days": DAYS, "rows": rows}
    with open("data.js", "w", encoding="utf-8") as f:
        f.write("window.PRICE_DATA = " + json.dumps(out, ensure_ascii=False) + ";\n")
    print(f"{len(rows)}개 노선/항공사 시세 생성 완료 -> data.js")
