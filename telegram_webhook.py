import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def send_telegram(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    r = requests.post(url, json={
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text
    }, timeout=10)
    r.raise_for_status()

def fmt_price(value):
    try:
        return f"{float(value):.2f}"
    except Exception:
        return str(value)

@app.post("/webhook")
def webhook():
    data = request.get_json(silent=True) or {}

    signal = str(data.get("signal", "")).upper()
    symbol = data.get("symbol", "XAUUSD")
    timeframe = data.get("timeframe", "")
    entry = fmt_price(data.get("entry", ""))
    sl = fmt_price(data.get("sl", ""))
    tp1 = fmt_price(data.get("tp1", ""))
    tp2 = fmt_price(data.get("tp2", ""))
    tp3 = fmt_price(data.get("tp3", ""))

    if signal not in ("BUY", "SELL"):
        return jsonify({"ok": False, "error": "Invalid signal"}), 400

    emoji = "🟢" if signal == "BUY" else "🔴"

    message = (
        f"{emoji} {symbol} {signal}\n\n"
        f"Entry: {entry}\n"
        f"SL: {sl}\n\n"
        f"TP1: {tp1}\n"
        f"TP2: {tp2}\n"
        f"TP3: {tp3}\n\n"
        f"TF: {timeframe}"
    )

    send_telegram(message)
    return jsonify({"ok": True})

@app.get("/")
def health():
    return "Telegram webhook is running."

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
