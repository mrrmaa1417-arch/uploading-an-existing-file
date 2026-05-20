from flask import Flask, request
from openai import OpenAI
import requests
import os
import json

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

@app.route("/", methods=["GET"])
def home():
    return "Bot is running"

@app.route("/test", methods=["GET"])
def test():
    return {"status": "ok"}

@app.route("/tradingview", methods=["POST"])
def tradingview_alert():
    data = request.get_json(silent=True)

    if data:
        raw_text = json.dumps(data, ensure_ascii=False, indent=2)
        symbol = data.get("symbol", "UNKNOWN")
        price = data.get("price", "UNKNOWN")
        interval = data.get("interval", "UNKNOWN")
        signal = data.get("signal", "UNKNOWN")
        trend = data.get("trend", "UNKNOWN")
        time = data.get("time", "UNKNOWN")
    else:
        raw_text = request.data.decode("utf-8", errors="ignore")
        symbol = "UNKNOWN"
        price = "UNKNOWN"
        interval = "UNKNOWN"
        signal = raw_text
        trend = "UNKNOWN"
        time = "UNKNOWN"

    prompt = f"""
أنت محلل تداول عقود آجلة. حلل تنبيه TradingView التالي باختصار ووضوح.
لا تعطي ضمان ربح، ولا تقول ادخل بكل رأس المال.

بيانات التنبيه:
{raw_text}

المطلوب بالضبط:
1- القرار: شراء / بيع / انتظر
2- قوة الصفقة من 10
3- سبب القرار
4- منطقة الدخول المناسبة
5- وقف الخسارة
6- الهدف الأول والهدف الثاني
7- هل الصفقة مناسبة للعقود أم خطيرة؟
8- ملاحظة مختصرة عن المخاطرة

اكتب بالعربي وبشكل مرتب.
"""

    try:
        response = client.responses.create(
            model="gpt-5.5",
            input=prompt
        )
        ai_analysis = response.output_text
    except Exception as e:
        ai_analysis = f"""
تعذر تشغيل تحليل OpenAI.

السبب:
{str(e)}

لكن وصل تنبيه TradingView بنجاح.
"""

    message = f"""
🚨 TradingView + AI

العملة: {symbol}
السعر: {price}
الفريم: {interval}
الإشارة: {signal}
الترند: {trend}
الوقت: {time}

{ai_analysis}
"""

    telegram_response = requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
        json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message
        }
    )

    return {
        "status": "ok",
        "telegram_status": telegram_response.status_code
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)