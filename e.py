import requests
import time
import schedule
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET

# === حط بياناتك هنا ===
BOT_TOKEN = "8787042256:AAEQNJexIZmI55k0c2qFWSMR80bW51vNXD4"
CHANNEL_ID = "@Falconcenter12"
NEWS_API_KEY = "cbfd92467f4d40939ed867e3cadd10a6"
# ======================

sent_links = set()
sent_alerts = set()

def send_to_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": CHANNEL_ID, "text": text, "parse_mode": "Markdown"}, timeout=10)
    except Exception as e:
        print(f"خطأ في الإرسال: {e}")

def send_news():
    if NEWS_API_KEY == "حط_مفتاح_newsapi_هنا":
        print("حط مفتاح NewsAPI أول")
        return
    
    url = f"https://newsapi.org/v2/top-headlines?category=business&q=economy+OR+forex+OR+inflation+OR+oil+OR+fed&language=ar&pageSize=3&apiKey={NEWS_API_KEY}"
    try:
        r = requests.get(url, timeout=10).json()
        if r.get("status") != "ok":
            print(f"خطأ NewsAPI: {r.get('message')}")
            return
        
        for article in r["articles"]:
            link = article.get("url")
            if not link or link in sent_links:
                continue
            
            title = article.get("title", "")[:200]
            source_data = article.get("source", {})
            source = source_data.get("name", "Unknown")
            
            msg = f"📊 **خبر اقتصادي عاجل**\n\n**{title}**\n\nالمصدر: {source}\n{link}"
            send_to_telegram(msg)
            sent_links.add(link)
            time.sleep(2)
    except Exception as e:
        print(f"خطأ في جلب الأخبار: {e}")

def check_economic_calendar():
    try:
        url = "https://www.investing.com/rss/news_14.rss"
        r = requests.get(url, timeout=10)
        root = ET.fromstring(r.content)
        
        now = datetime.now()
        alert_time = now + timedelta(minutes=30)
        
        for item in root.findall(".//item")[:10]:
            title = item.find("title").text
            pub_date = item.find("pubDate").text
            
            event_time = datetime.strptime(pub_date, "%a, %d %b %Y %H:%M:%S %Z") + timedelta(hours=3)
            
            if alert_time.strftime("%H:%M") == event_time.strftime("%H:%M"):
                if title not in sent_alerts:
                    msg = f"⏰ **تنبيه خبر بعد 30 دقيقة**\n\n🔴 {title}\nالوقت: {event_time.strftime('%H:%M')}"
                    send_to_telegram(msg)
                    sent_alerts.add(title)
    except Exception as e:
        print(f"خطأ في التقويم: {e}")

schedule.every(30).minutes.do(check_economic_calendar)
schedule.every(1).hours.do(send_news)

print("البوت شغال... اضغط Ctrl+C للإيقاف")
send_news()

while True:
    schedule.run_pending()
    time.sleep(60)
