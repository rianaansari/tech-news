import schedule
import time

def start_scheduler(job, interval_minutes=10):
    
    schedule.every(interval_minutes).minutes.do(job)

    print(f"Timing has started. Every {interval_minutes} minute")
    job() 

    while True:
        schedule.run_pending()
        time.sleep(1)
