import re
import time
import requests
from bs4 import BeautifulSoup

TECH_URL = "https://www.zoomit.ir/tech/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"
}

def get_html(url, retries=3, timeout=15):
    for i in range(retries):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=timeout)
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            if i == retries - 1:
                raise
            time.sleep(1.2)

def slice_latest_section(tech_html: str) -> str:
    """
    بخش «آخرین مطالب» را از HTML صفحه tech جدا می‌کند.
    از متن‌های پایدار فارسی برای مرزبندی استفاده می‌کنیم.
    """
    start_idx = tech_html.find("آخرین مطالب")
    if start_idx == -1:
        # برخی روزها عنوان ممکن است کمی متفاوت باشد
        # یک بکاپ خیلی محافظه‌کار: از ابتدای صفحه
        start_idx = 0
    # پایان را با «مشاهده مطالب بیشتر» محدود می‌کنیم
    end_idx = tech_html.find("مشاهده مطالب بیشتر", start_idx)
    if end_idx == -1:
        end_idx = len(tech_html)
    return tech_html[start_idx:end_idx]

def extract_article_links(latest_html: str, limit=5):
    """
    لینک‌های مقاله را به ترتیب نمایش در همان بخش برمی‌گرداند.
    الگو: آدرس‌هایی که شناسه عددی دارند (۶ رقم یا بیشتر).
    PR/تبلیغ و ویدئو را حذف می‌کنیم.
    """
    # گرفتن hrefها
    hrefs = re.findall(r'href="(https?://www\.zoomit\.ir/[^"]+)"', latest_html)
    cleaned = []
    seen = set()
    for h in hrefs:
        if any(seg in h for seg in ["/pr/", "/video/"]):
            continue
        # فقط آدرس‌های مقاله که شناسه عددی دارند (مثل 447499-...)
        if re.search(r'/\d{5,}', h):
            if h not in seen:
                seen.add(h)
                cleaned.append(h)
        if len(cleaned) == limit:
            break
    return cleaned

def get_article_meta(url: str) -> dict:
    """
    عنوان، خلاصه کوتاه و (اگر شد) تاریخ انتشار را می‌خواند.
    - title: h1 یا og:title
    - summary: meta[name=description] یا اولین پاراگراف
    - published: meta[property=article:published_time] اگر وجود داشت
    """
    html = get_html(url)
    soup = BeautifulSoup(html, "html.parser")

    # عنوان
    title = None
    h1 = soup.find("h1")
    if h1:
        title = h1.get_text(strip=True)
    if not title:
        ogt = soup.find("meta", property="og:title")
        if ogt and ogt.get("content"):
            title = ogt["content"]

    # خلاصه
    summary = None
    md = soup.find("meta", attrs={"name": "description"})
    if md and md.get("content"):
        summary = md["content"]
    if not summary:
        # اولین پاراگراف معنی‌دار
        p = soup.find("p")
        if p:
            summary = p.get_text(" ", strip=True)

    # تاریخ انتشار (اختیاری)
    published = None
    pub = soup.find("meta", property="article:published_time")
    if pub and pub.get("content"):
        published = pub["content"]

    return {
        "title": title or "",
        "link": url,
        "summary": summary or "",
        "published": published
    }

def crawl_zoomit_tech_latest(limit=5):
    tech_html = get_html(TECH_URL)
    latest_html = slice_latest_section(tech_html)
    links = extract_article_links(latest_html, limit=limit)

    items = []
    for link in links:
        try:
            items.append(get_article_meta(link))
        except Exception:
            # اگر صفحه‌ای خطا داد، رد کن و برو بعدی
            continue
        if len(items) == limit:
            break

    # اگر به هر دلیلی کمتر از limit شد، fallback ساده:
    if len(items) < limit:
        # تمام لینک‌های موجود در latest_html را ادامه می‌دهیم
        more_links = extract_article_links(latest_html, limit=limit*2)
        for link in more_links:
            if link in [i["link"] for i in items]:
                continue
            try:
                items.append(get_article_meta(link))
            except Exception:
                continue
            if len(items) == limit:
                break
    return items[:limit]

# if __name__ == "__main__":
#     news = crawl_zoomit_tech_latest(limit=5)
#     for i, it in enumerate(news, 1):
#         print(f"{i}) {it['title']}\n   {it['link']}\n   {it['summary']}\n   تاریخ انتشار(ممکن است خالی باشد): {it['published']}\n")
