APP_PROMOS = [
    {
        "id": "agoda-jp",
        "category": "โรงแรม",
        "routeOrPlace": "Agoda - ญี่ปุ่น / เอเชีย",
        "title": "ดีลที่พักลดราคาและโค้ดส่วนลดประจำเดือน",
        "detail": "เช็กโปรโมชันที่พักราคาพิเศษและโค้ดลดเพิ่มหน้าชำระเงิน",
        "highlight": "โปรที่พัก",
        "raw_url": "https://www.agoda.com/deals",
    },
    {
        "id": "klook-sale",
        "category": "บัตรเที่ยว & eSIM",
        "routeOrPlace": "Klook - กิจกรรมและบัตรเข้าสถานที่",
        "title": "ดีลบัตรสวนสนุก รถไฟ และซิมท่องเที่ยว",
        "detail": "รวมโปรโมชันบัตรเที่ยวและโค้ดส่วนลดตามฤดูกาล",
        "highlight": "ดีลกิจกรรม",
        "raw_url": "https://www.klook.com/th/",
    },
]


def convert_partner_links(promo_list):
    url = "https://api.travelpayouts.com/links/v1/create"
    headers = {
        "X-Access-Token": API_TOKEN,
        "Content-Type": "application/json",
    }
    payload = {
        "trs": 615456,
        "marker": 820590,
        "shorten": True,
        "links": [{"url": item["raw_url"], "sub_id": item["id"]} for item in promo_list],
    }

    res = requests.post(url, headers=headers, json=payload, timeout=15)
    res.raise_for_status()
    data = res.json()

    converted_map = {}
    for link_obj in data.get("result", {}).get("links", []):
        if link_obj.get("code") == "success" and link_obj.get("partner_url"):
            converted_map[link_obj["url"]] = link_obj["partner_url"]

    results = []
    for item in promo_list:
        partner_url = converted_map.get(item["raw_url"])
        if partner_url:
            results.append({
                "id": item["id"],
                "category": item["category"],
                "routeOrPlace": item["routeOrPlace"],
                "title": item["title"],
                "detail": item["detail"],
                "highlight": item["highlight"],
                "url": partner_url,
            })
    return results
