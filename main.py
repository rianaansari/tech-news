from zoomit3 import crawl_zoomit_tech_latest
from digiato import crawl_digiato_hot
from saver import save_to_csv, load_news
from bot import send_new_news_from_csv
from scheduler import start_scheduler
import sentry_sdk

sentry_sdk.init(
    dsn="https://63a4fd50ef02f4331ffefa67461657c1@o4510153687105536.ingest.us.sentry.io/4510153710632960",
    # Add data like request headers and IP for users,
    # see https://docs.sentry.io/platforms/python/data-management/data-collected/ for more info
    send_default_pii=True,
)


def job():

    news = crawl_zoomit_tech_latest(limit=5)
    news2 = crawl_digiato_hot(limit=5)
    save_to_csv(news + news2, "zoomit_tech.csv")
    send_new_news_from_csv("zoomit_tech.csv")

if __name__ == "__main__":
    start_scheduler(job, interval_minutes=10)