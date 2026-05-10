import asyncio
import os
import random
import sqlite3
import json
import logging
from enum import Enum, auto
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import httpx
from playwright.async_api import async_playwright, Page, Browser, BrowserContext

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("crawler.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CrawlerState(Enum):
    HOMEPAGE = auto()
    CE_SECTION = auto()
    SEM4_SECTION = auto()
    SUBJECT_PAGE = auto()
    RESOURCE_PAGE = auto()
    DOWNLOAD_PAGE = auto()
    DOWNLOAD_COMPLETE = auto()
    ERROR_RECOVERY = auto()

# Setup SQLite Database for Metadata
DB_FILE = "metadata.db"
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            subject TEXT,
            semester TEXT,
            branch TEXT,
            resource_type TEXT,
            source_website TEXT,
            download_url TEXT UNIQUE,
            local_path TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_metadata(metadata: dict):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR IGNORE INTO resources 
            (title, subject, semester, branch, resource_type, source_website, download_url, local_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            metadata.get("title", ""),
            metadata.get("subject", ""),
            metadata.get("semester", "4"),
            metadata.get("branch", "Computer Engineering"),
            metadata.get("resource_type", ""),
            metadata.get("source_website", ""),
            metadata.get("download_url", ""),
            metadata.get("local_path", "")
        ))
        conn.commit()
    except Exception as e:
        logger.error(f"DB Save Error: {e}")
    finally:
        conn.close()

# Human-like interaction helpers
async def human_delay(min_ms=1000, max_ms=4000):
    await asyncio.sleep(random.uniform(min_ms, max_ms) / 1000.0)

async def human_scroll(page: Page):
    scroll_amount = random.randint(300, 800)
    await page.mouse.wheel(0, scroll_amount)
    await human_delay(500, 1500)

async def human_mouse_move(page: Page):
    width = page.viewport_size['width']
    height = page.viewport_size['height']
    await page.mouse.move(random.randint(0, width), random.randint(0, height))
    await human_delay(200, 600)

# Ollama Reasoning
async def analyze_page_with_ollama(text_content: str, current_url: str) -> dict:
    """
    Use local Ollama (Llama3/Qwen/Gemma) to decide what to do next based on page text.
    In a real scenario, you'd extract specific links. For speed, we use heuristics heavily
    and use Ollama for complex decisions.
    """
    prompt = f"""
    You are an autonomous educational resource collection agent for GTU Semester 4 Computer Engineering.
    Current URL: {current_url}
    
    Given the text content of the page, identify if it contains Sem 4 Computer Engineering subjects
    (like ADA, OS, OOPJ, COA, DBMS) and if there are download links for materials.
    
    Return ONLY a JSON object with this structure:
    {{"is_relevant": true/false, "subjects_found": ["OS", "DBMS"], "has_downloads": true/false}}
    
    Text snippet: {text_content[:2000]}
    """
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "gemma", # or "qwen" / "llama3" depending on local availability
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"
                }
            )
            if response.status_code == 200:
                return json.loads(response.json().get("response", "{}"))
    except Exception as e:
        logger.warning(f"Ollama inference failed: {e}")
    
    return {"is_relevant": False, "subjects_found": [], "has_downloads": False}

class GTUAgent:
    def __init__(self):
        self.state = CrawlerState.HOMEPAGE
        self.visited_urls = set()
        self.base_dir = "materials/sem4"
        self.subjects = ["ADA", "DBMS", "OS", "OOPJ", "COA", "PYTHON", "PAPERS", "LAB_MANUALS", "OTHER"]
        
        for sub in self.subjects:
            os.makedirs(os.path.join(self.base_dir, sub), exist_ok=True)
            
        self.target_websites = [
            "https://gtustudy.in",
            "https://gtuhelper.in",
            "https://ayanmemon296.github.io/GTU-Study-Mates/",
            "https://darshan.ac.in/gtu-study-material",
            "https://gturanker.org"
        ]

    def _determine_subject(self, text: str) -> str:
        text = text.upper()
        if "ADA" in text or "ALGORITHM" in text: return "ADA"
        if "OS" in text or "OPERATING SYSTEM" in text: return "OS"
        if "OOPJ" in text or "JAVA" in text: return "OOPJ"
        if "COA" in text or "ARCHITECTURE" in text: return "COA"
        if "DBMS" in text or "DATABASE" in text: return "DBMS"
        if "PYTHON" in text: return "PYTHON"
        if "PAPER" in text: return "PAPERS"
        if "MANUAL" in text or "PRACTICAL" in text: return "LAB_MANUALS"
        return "OTHER"

    async def run(self):
        init_db()
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=False, # Set to True for production
                args=["--disable-blink-features=AutomationControlled"]
            )
            
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 800}
            )
            
            for target in self.target_websites:
                logger.info(f"Starting journey at: {target}")
                page = await context.new_page()
                try:
                    await self.process_page(page, target, CrawlerState.HOMEPAGE, depth=0)
                except Exception as e:
                    logger.error(f"Journey failed for {target}: {e}")
                    self.state = CrawlerState.ERROR_RECOVERY
                finally:
                    await page.close()

            await browser.close()

    async def process_page(self, page: Page, url: str, state: CrawlerState, depth: int):
        if url in self.visited_urls or depth > 3:
            return
        self.visited_urls.add(url)
        self.state = state
        
        logger.info(f"State: {self.state.name} | Depth: {depth} | URL: {url}")

        try:
            # Human-like Navigation
            await human_delay()
            response = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
            
            if not response or not response.ok:
                logger.warning(f"Failed to load {url} (Status: {response.status if response else 'Unknown'})")
                return

            await human_delay(2000, 4000)
            await human_mouse_move(page)
            await human_scroll(page)
            await human_delay(1000, 2000)

            html_content = await page.content()
            soup = BeautifulSoup(html_content, 'html.parser')

            # Extract links
            links = soup.find_all('a', href=True)
            domain = urlparse(url).netloc
            
            # Identify Direct Downloads First
            for a_tag in links:
                href = a_tag['href']
                text = a_tag.get_text(strip=True).lower()
                absolute_url = urljoin(url, href)
                
                # Check if it's a download link
                if any(ext in href.lower() for ext in ['.pdf', '.ppt', '.pptx', '.doc', '.docx', '.zip', '.rar']) or \
                   'drive.google.com' in href:
                   
                    if 'sem' in text and '4' not in text:
                        continue # Skip other semesters if explicitly mentioned

                    self.state = CrawlerState.DOWNLOAD_PAGE
                    await self.download_resource(absolute_url, text, url)
                    continue

            # Determine next states for navigation
            for a_tag in links:
                href = a_tag['href']
                text = a_tag.get_text(strip=True).lower()
                absolute_url = urljoin(url, href)
                
                if domain not in absolute_url and "github.io" not in absolute_url:
                    continue # Skip external non-download links
                    
                # Heuristics for Navigation
                next_state = None
                
                if 'computer' in text or 'ce' in text.split():
                    next_state = CrawlerState.CE_SECTION
                elif 'sem 4' in text or 'semester 4' in text or 'sem4' in text:
                    next_state = CrawlerState.SEM4_SECTION
                elif any(sub.lower() in text for sub in ["operating system", "os", "algorithm", "ada", "dbms", "database", "oopj", "java"]):
                    next_state = CrawlerState.SUBJECT_PAGE
                elif 'material' in text or 'notes' in text or 'paper' in text:
                    next_state = CrawlerState.RESOURCE_PAGE

                if next_state:
                    await self.process_page(page, absolute_url, next_state, depth + 1)
                    
        except Exception as e:
            logger.error(f"Error processing {url}: {e}")
            self.state = CrawlerState.ERROR_RECOVERY

    async def download_resource(self, download_url: str, title: str, source_page: str):
        if download_url in self.visited_urls:
            return
        self.visited_urls.add(download_url)
        
        logger.info(f"Downloading resource: {title} from {download_url}")
        
        subject = self._determine_subject(title + " " + download_url)
        file_ext = ".pdf"
        for ext in [".pdf", ".ppt", ".pptx", ".doc", ".docx", ".zip", ".rar"]:
            if ext in download_url.lower():
                file_ext = ext
                break
                
        safe_title = "".join([c for c in title if c.isalpha() or c.isdigit() or c==' ']).rstrip()
        if not safe_title:
            safe_title = f"resource_{random.randint(1000,9999)}"
            
        filename = f"{safe_title.replace(' ', '_')}{file_ext}"
        local_path = os.path.join(self.base_dir, subject, filename)
        
        if os.path.exists(local_path):
            logger.info("File already exists, skipping.")
            return

        if 'drive.google.com' in download_url:
            # We can't direct download GDrive links easily without API/Gdown, so save as text
            local_path = os.path.join(self.base_dir, subject, f"{safe_title.replace(' ', '_')}_link.txt")
            with open(local_path, "w") as f:
                f.write(download_url)
            self.state = CrawlerState.DOWNLOAD_COMPLETE
        else:
            try:
                # Use httpx for downloading file
                async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                    response = await client.get(download_url)
                    if response.status_code == 200:
                        with open(local_path, "wb") as f:
                            f.write(response.content)
                        self.state = CrawlerState.DOWNLOAD_COMPLETE
                    else:
                        logger.warning(f"Download failed with status: {response.status_code}")
            except Exception as e:
                logger.error(f"Download error: {e}")

        # Save metadata
        save_metadata({
            "title": title or "Unknown",
            "subject": subject,
            "resource_type": file_ext.replace(".", "").upper(),
            "source_website": source_page,
            "download_url": download_url,
            "local_path": local_path
        })
        
        await human_delay(1500, 3000)

if __name__ == "__main__":
    agent = GTUAgent()
    asyncio.run(agent.run())
