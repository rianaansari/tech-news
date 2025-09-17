import re
import time
import requests
from bs4 import BeautifulSoup

TECH_URL = "https://digiato.com/topic/tech"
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

def extract_hot_links(tech_html: str, limit=5):
    
    soup = BeautifulSoup(tech_html, "html.parser")

    links = []
    for a in soup.find_all("a", class_="miniCard__title", href=True):
        href = a["href"]
        if href.startswith("https://digiato.com/"):
            links.append(href)
        if len(links) >= limit:
            break

    return links



def get_article_meta(url: str) -> dict:
    
    html = get_html(url)
    soup = BeautifulSoup(html, "html.parser")

    title = None
    h1 = soup.find("h1")
    if h1:
        title = h1.get_text(strip=True)
        
    summary = None
    md = soup.find("meta", attrs={"name": "description"})
    if md and md.get("content"):
        summary = md["content"]
    if not summary:
        p = soup.find("p")
        if p:
            summary = p.get_text(" ", strip=True)

    published = None
    pub = soup.find("meta", attrs={"property": "article:published_time"})
    if pub and pub.get("content"):
        published = pub["content"]

    return {
        "title": title or "",
        "link": url,
        "summary": summary or "",
        "published": published
    }

def crawl_digiato_hot(limit=5):
    tech_html = get_html(TECH_URL)
    links = extract_hot_links(tech_html, limit=limit)

    items = []
    for link in links:
        try:
            items.append(get_article_meta(link))
        except Exception:
            continue
        if len(items) == limit:
            break

    return items

# تست
# if __name__ == "__main__":
#     news = crawl_digiato_hot(limit=5)
#     for i, it in enumerate(news, 1):
#         print(f"{i}) {it['title']}\n   {it['link']}\n   {it['summary']}\n   تاریخ انتشار: {it['published']}\n")
