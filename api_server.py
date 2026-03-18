#!/usr/bin/env python3
# api_server.py — Multi-kampanya API server

import os, json, re
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
load_dotenv(override=True)

app = Flask(__name__)
CORS(app)

ADAYLAR = [
    {
        "id": "cumhur_ata",
        "ad": "Cumhur Ata", "yas": 52, "sehir": "İzmir", "ilce": "Karşıyaka",
        "meslek": "Mimar", "tecrube": 19,
        "durus": "Milliyetçi / Kemalist",
        "slogan": "Değişim için hep birlikte",
        "hashtag": "#değişimzamanı",
        "ton": "teknik uzman, resmi, veri odaklı",
        "sertlik": "dengeli",
        "yasak": "parti adı kullanmayacak",
        "tercih": "kentsel, planlama, veri, teknik, çözüm",
    },
    {
        "id": "emir_akguc",
        "ad": "Emir Akgüç", "yas": 55, "sehir": "Ankara", "ilce": "Çankaya",
        "meslek": "Doktor", "tecrube": 30,
        "durus": "Merkez Sağ / Muhafazakar",
        "slogan": "Milletimiz için, daima",
        "hashtag": "#davamızmilletimiz",
        "ton": "umutlu, yapıcı, sıcak, samimi",
        "sertlik": "çok yumuşak",
        "yasak": "siyasi parti adları, gerçek kişi isimleri",
        "tercih": "millet, sağlık, umut, birlik",
    },
    {
        "id": "murat_yorulmaz",
        "ad": "Murat Yorulmaz", "yas": 44, "sehir": "İstanbul", "ilce": "Kadıköy",
        "meslek": "Kentsel Planlama Uzmanı", "tecrube": 18,
        "durus": "Sosyal Demokrat / Laik",
        "slogan": "İstanbul için Akıl, Halk için Adalet",
        "hashtag": "#YorulmazlaDeğişim",
        "ton": "doğrudan, veriye dayalı, zaman zaman ironik ama saygılı",
        "sertlik": "sert ve eleştirel",
        "yasak": "millet, düşmanlar, hainler",
        "tercih": "vatandaş, hak, adalet, veriler, birlikte, çözüm",
    },
]

@app.route("/api/yorum-test", methods=["POST"])
def yorum_test():
    import anthropic
    data  = request.get_json()
    haber = data.get("haber", "").strip()
    if not haber:
        return jsonify({"basari": False, "hata": "Haber boş"}), 400

    client   = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))
    sonuclar = []

    for p in ADAYLAR:
        prompt = f"""Sen {p['ad']} adlı bir siyasetçisin.
KİŞİLİK: {p['yas']} yaşında, {p['sehir']}/{p['ilce']}, {p['meslek']}, {p['tecrube']} yıl deneyim.
SİYASİ DURUŞ: {p['durus']}
SLOGAN: {p['slogan']}
DİL TONU: {p['ton']}
DİL SERTLİĞİ: {p['sertlik']}
YASAK KELİMELER: {p['yasak']}
TERCİH KELİMELER: {p['tercih']}

Aşağıdaki habere {p['ad']} olarak 2 ayrı yorum yaz:
1. TWEET: Maksimum 240 karakter, kısa ve etkili. Sonunda {p['hashtag']} ekle.
2. INSTAGRAM: 300-400 karakter, daha açıklayıcı ve kişisel.

HABER: {haber}

Sadece şu formatta yaz:
TWEET: ...
INSTAGRAM: ..."""

        try:
            resp  = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=600,
                messages=[{"role": "user", "content": prompt}]
            )
            yanit = resp.content[0].text.strip()
            tw_m  = re.search(r"TWEET:\s*(.+?)(?=INSTAGRAM:|$)", yanit, re.DOTALL)
            ig_m  = re.search(r"INSTAGRAM:\s*(.+?)$", yanit, re.DOTALL)
            sonuclar.append({
                "id":        p["id"],
                "ad":        p["ad"],
                "twitter":   tw_m.group(1).strip() if tw_m else yanit[:240],
                "instagram": ig_m.group(1).strip() if ig_m else yanit[240:],
            })
        except Exception as e:
            sonuclar.append({"id": p["id"], "ad": p["ad"], "twitter": f"Hata: {e}", "instagram": ""})

    return jsonify({"basari": True, "sonuclar": sonuclar})

@app.route("/api/adaylar")
def adaylar():
    return jsonify([{"id": a["id"], "ad": a["ad"]} for a in ADAYLAR])

if __name__ == "__main__":
    print("\n  🌐 Multi-Kampanya API Server")
    print("  http://localhost:5000")
    print("  POST /api/yorum-test — 3 adayın yorum testi")
    print("\n  Durdurmak için Ctrl+C\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
