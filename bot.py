import csv
import requests
import time
import os

BOT_TOKEN = "8355458269:AAHLAynPnjOG8CGZ2L9Zj-F-tMKy90hb9Zw"
CHAT_ID = "@technewsstart"

CSV_FILE = "zoomit_tech.csv"
SENT_FILE = "sent_links.txt"
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

def send_message(text: str):
    resp = requests.post(API_URL, data={
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }, timeout=10)
    if resp.status_code != 200:
        print("❌ERROR SENDING:", resp.text)
        
def load_sent_links():
    if not os.path.exists(SENT_FILE):
        return set()
    with open(SENT_FILE, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f if line.strip())

def save_sent_link(link: str):
    with open(SENT_FILE, "a", encoding="utf-8") as f:
        f.write(link + "\n")

def send_new_news_from_csv(filename=CSV_FILE):
    sent_links = load_sent_links()

    with open(filename, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))

    new_items = [item for item in reader if item["link"] not in sent_links]

    for item in new_items:
        msg = f"<b>{item['title']}</b>\n\n" \
              f"{item['summary']}\n\n" \
              f"<a href='{item['link']}'>مشاهده مطلب</a>\n\n" \
              f"{item['published']}"
        send_message(msg)
        save_sent_link(item["link"])
        print(f"✅SENT: {item['title']}")
        time.sleep(1.2)

    if not new_items:
        print("NO NEW NEWS TO SEND.")

if __name__ == "__main__":
    send_new_news_from_csv(CSV_FILE)
