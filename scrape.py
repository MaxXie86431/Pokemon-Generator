import csv
import re
from bs4 import BeautifulSoup
import undetected_chromedriver as uc
import os
import requests
from selenium.common.exceptions import TimeoutException

USER_DATA_DIR = os.path.expanduser("~/test_profile")
os.makedirs(USER_DATA_DIR, exist_ok=True)

#config to not be bot flagged
options = uc.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--start-maximized")
options.add_argument(f"--user-data-dir={USER_DATA_DIR}")

driver = uc.Chrome(options=options)
driver.set_page_load_timeout(30)

csv_file = "pokemon_data.csv"
os.makedirs("images", exist_ok=True)

# CSV setup and load existing Pokémon
existing_names = set()
last_name = None
if os.path.exists(csv_file):
    with open(csv_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        if rows:
            last_name = rows[-1]["Name"]
        for row in rows:
            existing_names.add(row["Name"])
else:
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Type 1", "Type 2", "Description", "Image Path"])

# list of all pokemon
driver.get("https://bulbapedia.bulbagarden.net/wiki/List_of_Pokémon_by_National_Pokédex_number")
soup = BeautifulSoup(driver.page_source, "html.parser")

pokemon_links = []
for table in soup.select("table.roundy"):
    for a in table.select("a"):
        href = a.get("href")
        if href and "/wiki/" in href and "Pok%C3%A9mon" in href:
            pokemon_links.append("https://bulbapedia.bulbagarden.net" + href)
pokemon_links = list(dict.fromkeys(pokemon_links))
print(f"Total pokemon links found: {len(pokemon_links)}")

# if last_name exists, skip links up to it
if last_name:
    start_index = 0
    for i, url in enumerate(pokemon_links):
        if last_name.replace(" ", "_") in url:
            start_index = i + 1
            break
    pokemon_links = pokemon_links[start_index:]
    print(f"Resuming from {last_name}, {len(pokemon_links)} Pokémon left to scrape.")

def clean_type(t):
    return t if t not in ["—", "Unknown"] else "None"

for url in pokemon_links:
    try:
        try:
            driver.get(url)
        except TimeoutException:
            print(f"Timeout skip for {url}")
            continue

        soup = BeautifulSoup(driver.page_source, "html.parser")

        # name
        #parse by css selectors
        name_tag = soup.select_one(
            "#mw-content-text > div.mw-content-ltr.mw-parser-output > table.roundy.infobox > tbody > tr:nth-child(1) > td > table > tbody > tr:nth-child(1) > td > table > tbody > tr > td:nth-child(1) > big > big > b"
        )
        if not name_tag:
            print(f"Skipping {url}, name not found")
            continue
        name = name_tag.get_text(strip=True)
        if name in existing_names:
            print(f"{name} already in CSV, skipping...")
            continue
        print(f"Scraping {name}...")

        # types
        type_tr = soup.select(
            "#mw-content-text > div.mw-content-ltr.mw-parser-output > table.roundy.infobox > tbody > tr:nth-child(2) > td:nth-child(1) > table > tbody > tr:nth-child(1) > td:nth-child(1) > table > tbody > tr"
        )
        if not type_tr:
            type1, type2 = "None", "None"
        else:
            type_links = type_tr[0].find_all("b")
            types = [b.get_text(strip=True) for b in type_links]
            type1 = clean_type(types[0]) if len(types) > 0 else "None"
            type2 = clean_type(types[1]) if len(types) > 1 else "None"

        # description (first sentence) under biology heading
        span = soup.find("span", id="Biology")
        paragraph = span.find_next("p") if span else None
        if paragraph:
            text = paragraph.get_text(separator=" ", strip=True)
            match = re.match(r"^(.*?[.;])", text)
            first_sentence = match.group(1) if match else text
            words = first_sentence.split()
            description = " ".join(words[3:]).rstrip(".;")
        else:
            description = ""

        # image
        img_tag = soup.select_one("table.infobox img")
        if img_tag and img_tag.get("src"):
            img_url = img_tag["src"]
            safe_name = name.replace(" ", "_")
            image_path = f"images/{safe_name}.png"
            if not os.path.exists(image_path):
                try:
                    response = requests.get(img_url, timeout=20)
                    with open(image_path, "wb") as f:
                        f.write(response.content)
                except Exception as e:
                    print(f"Failed for {name}: {e}")
                    image_path = ""
        else:
            image_path = ""

        # write row immediately
        with open(csv_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([name, type1, type2, description, image_path])
        existing_names.add(name)

    except Exception as e:
        print(f"Error: {url}: {e}")
        continue

print(f"Scraping done, saved to {csv_file}")
driver.quit()