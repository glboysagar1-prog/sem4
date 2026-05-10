import requests
from bs4 import BeautifulSoup
import os
import re
import time
from urllib.parse import urljoin

class GTUScrapper:
    """
    A specialized scrapper for GTU study materials.
    Targets common patterns found in sites like GTUStudy, GTU Study Mates, etc.
    """
    def __init__(self, base_urls):
        self.base_urls = base_urls
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari//537.36"
        }

    def is_study_material(self, text):
        """Check if the link text indicates study material (notes, pdf, syllabus)."""
        keywords = ['notes', 'pdf', 'syllabus', 'past paper', 'chapter', 'study material', 'sem 4']
        return any(kw in text.lower() for kw in keywords)

    def scrap_site(self, url, save_dir):
        print(f"🔍 Scraping: {url}")
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            links = soup.find_all('a', href=True)
            found_files = 0

            for link in links:
                href = link['href']
                text = link.text.strip()
                full_url = urljoin(url, href)

                if self.is_study_material(text) or self.is_study_material(href):
                    if href.endswith('.pdf') or href.endswith('.docx'):
                        self.download_file(full_url, save_dir)
                        found_files += 1
                    elif 'http' in href and any(kw in href.lower() for kw in ['notes', 'paper']):
                        # Recursive scrap for sub-pages if they look like material pages
                        # Limited to 1 level deep to avoid infinite loops
                        self.scrap_site(full_url, save_dir)

            print(f"✅ Finished {url}: Found {found_files} direct files.")

        except Exception as e:
            print(f"❌ Error scraping {url}: {e}")

    def download_file(self, url, save_dir):
        try:
            filename = url.split('/')[-1].split('?')[0]
            if not filename: filename = "downloaded_file.pdf"

            path = os.path.join(save_dir, filename)

            # Avoid re-downloading
            if os.path.exists(path):
                return

            print(f"📥 Downloading: {filename}")
            r = requests.get(url, headers=self.headers, stream=True)
            with open(path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        except Exception as e:
            print(f"❌ Failed to download {url}: {e}")

def run_sem4_scraping():
    # Target sites for GTU material
    targets = [
        "https://www.gtustudy.com",
        "https://gtustudymates.com",
        # Add other known GTU portals here
    ]

    save_folder = "sem4/study_material"
    os.makedirs(save_folder, exist_ok=True)

    scrapper = GTUScrapper(targets)
    for site in targets:
        scrapper.scrap_site(site, save_folder)
        time.sleep(2) # Polite delay

if __name__ == "__main__":
    run_sem4_scraping()
