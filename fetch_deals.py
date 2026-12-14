import os
import json
import requests
from datetime import datetime, timezone, timedelta

API_TOKEN = os.environ.get("TP_API_TOKEN", "")
MARKER = "820590"

ROUTES = [
    {"code": "TYO", "name": "โตเกียว (ญี่ปุ่น)", "category": "ตั๋วเครื่องบิน"},
    {"code": "OSA", "name": "โอซาก้า (ญี่ปุ่น)", "category": "ตั๋วเครื่องบิน"},
    {"code": "SEL", "name": "โซล (เกาหลีใต้)", "category": "ตั๋วเครื่องบิน"},
    {"code": "TPE", "name": "ไทเป (ไต้หวัน)", "category": "ตั๋วเครื่องบิน"},
    {"code": "HKG", "name": "ฮ่องกง", "category": "ตั๋วเครื่องบิน"},
    {"code": "SIN", "name": "สิงคโปร์", "category": "ตั๋วเครื่องบิน"},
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
    deals = []
    for route in ROUTES:
        try:
            flight = fetch_cheapest_flight(route["code"])
            if not flight:
                continue

            raw_link = flight.get("link", "")
            sep = "&" if "?" in raw_link else "?"
            affiliate_url = f"https://www.aviasales.com{raw_link}{sep}marker={MARKER}"

            dep_date = flight.get("departure_at", "")[:10]
            ret_date = flight.get("return_at", "")[:10]
            date_text = f"ไป {dep_date}" + (f" - กลับ {ret_date}" if ret_date else " (เที่ยวเดียว)")
            price = flight.get("price", 0)
            airline = flight.get("airline", "")

            deals.append({
                "id": f"bkk-{route['code'].lower()}",
                "category": route["category"],
                "routeOrPlace": f"กรุงเทพฯ (BKK) ↔ {route['name']}",
                "title": f"ตั๋วเริ่มต้น {price:,} บาท ({airline})",
                "detail": f"ช่วงเดินทาง: {date_text
