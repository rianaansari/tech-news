import csv
import os

def save_to_csv(items, filename):

    file_exists = os.path.isfile(filename)

    existing_links = set()
    if file_exists:
        with open(filename, "r", encoding="utf-8") as fr:
            for row in csv.DictReader(fr):
                existing_links.add(row["link"])

    with open(filename, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "link", "summary", "published"])
        if not file_exists:
            writer.writeheader()

        new_count = 0
        for item in items:
            if item["link"] not in existing_links:
                writer.writerow(item)
                new_count += 1

def load_news(filename):
    
    if not os.path.isfile(filename):
        return []
    with open(filename, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

    print(f"✅ {new_count} NEW NEWS ADDED TO {filename}.")
