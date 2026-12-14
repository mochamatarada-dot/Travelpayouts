import os
import json
import requests
from datetime import datetime, timezone, timedelta

API_TOKEN = os.environ.get("TP_API_TOKEN", "")
MARKER = "820590"

ROUTES = [
    {"code": "TYO", "name": "โตเกียว (ญี่ปุ่น)"},
    {"code": "OSA", "name": "โอซาก้า (ญี่ปุ่น)"},
    {"code": "SEL", "name": "โซล (เกาหลีใต้)"},
    {"code": "TPE", "name": "ไทเป (ไต้หวัน)"},
    {"code": "HKG", "name": "ฮ่องกง"},
    {"code": "SIN", "name": "สิงคโปร์"},
]

PARTNER_APPS = [
    {
        "id": "app-klook",
        "category": "บัตรเที่ยว",
        "routeOrPlace": "Klook - บัตรเที่ยวและกิจกรรม",
        "title": "ดีลบัตรสวนสนุก บัตรรถไฟ และพาสเดินทาง",
        "detail": "จองล่วงหน้าไม่ต้องต่อแถว เช็กโค้ดส่วนลดและโปรประจำเดือน",
        "highlight": "ดีลยอดนิยม",
        "url": "https://klook.tp.st/3oMLt9N4",
    },
    {
        "id": "app-kkday",
        "category": "บัตรเที่ยว",
        "routeOrPlace": "KKday - ทัวร์และบัตรเข้าสถานที่",
        "title": "โปรทัวร์วันเดียว บัตรเข้าชม และบริการท่องเที่ยว",
        "detail": "รวมแพ็กเกจเที่ยวเอเชียและยุโรปพร้อมส่วนลดพิเศษสำหรับจองออนไลน์",
        "highlight": "โปรออนไลน์",
        "url": "https://kkday.tp.st/jt8sKkbD",
    },
    {
        "id": "app-airalo",
        "category": "eSIM",
        "routeOrPlace": "Airalo - eSIM ต่างประเทศ",
        "title": "เน็ตต่างประเทศ eSIM ติดตั้งง่ายไม่ต้องเปลี่ยนซิม",
        "detail": "รองรับกว่า 200 ประเทศ เลือกแพ็กเกจรายวันหรือตามปริมาณเน็ตได้ทันที",
        "highlight": "พร้อมใช้ทันที",
        "url": "https://airalo.tp.st/U51BuNaC",
    },
    {
        "id": "app-gettransfer",
        "category": "รถรับส่ง",
        "routeOrPlace": "GetTransfer - รถรับส่งสนามบิน",
        "title": "จองรถรับส่งสนามบินและเช่ารถพร้อมคนขับล่วงหน้า",
        "detail": "เปรียบเทียบราคารถแต่ละรุ่นได้ล่วงหน้า เหมาะสำหรับเดินทางเป็นกลุ่มหรือมีสัมภาระ",
        "highlight": "จองล่วงหน้า",
        "url": "https://gettransfer.tp.st/Yx4GoRJo",
    },
]


def fetch_cheapest_flight(destination_code):
    url = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"
    params = {
        "origin": "BKK",
        "destination": destination_code,
        "currency": "thb",
        "sorting": "price",
        "direct": "false",
        "limit": 1,
        "token": API_TOKEN,
    }
    res = requests.get(url, params=params, timeout=15)
    res.raise_for_status()
    data = res.json()
    if data.get("success") and data.get("data"):
        return data["data"][0]
    return None


def build_deals():
    flight_deals = []
    for route in ROUTES:
        try:
            flight = fetch_cheapest_flight(route["code"])
            if not flight:
                continue

            raw_link = flight.get("link", "")
            sep = "&" if "?" in raw_link else "?"
            affiliate_url = f"https://www.aviasales.com{raw_link}{sep}marker={MARKER}"

            dep = flight.get("departure_at", "")[:10]
            ret = flight.get("return_at", "")[:10]
            if ret:
                date_text = f"ไป {dep} - กลับ {ret}"
            else:
                date_text = f"ไป {dep} (เที่ยวเดียว)"

            price = flight.get("price", 0)
            airline = flight.get("airline", "")

            flight_deals.append({
                "id": f"bkk-{route['code'].lower()}",
                "category": "ตั๋วเครื่องบิน",
                "routeOrPlace": f"กรุงเทพฯ (BKK) - {route['name']}",
                "title": f"ตั๋วเริ่มต้น {price:,} บาท ({airline})",
                "detail": f"ช่วงเดินทาง: {date_text} กดเช็กราคาล่าสุดได้เลย",
                "highlight": f"เริ่มต้น ฿{price:,}",
                "url": affiliate_url,
            })
        except Exception as e:
            print(f"Error {route['code']}: {e}")

    all_deals = flight_deals + PARTNER_APPS

    bkk_tz = timezone(timedelta(hours=7))
    now_str = datetime.now(bkk_tz).strftime("%Y-%m-%d %H:%M ICT")
    output = {
        "updated_at": now_str,
        "deals": all_deals,
    }

    with open("deals.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(all_deals)} deals to deals.json")


if __name__ == "__main__":
    if not API_TOKEN:
        raise ValueError("Missing TP_API_TOKEN")
    build_deals()
