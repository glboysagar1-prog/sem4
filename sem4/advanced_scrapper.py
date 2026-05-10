import asyncio
import os
import re
import requests
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy

async def scrap_gtu_sem4_human():
    # Target directories
    save_dir = "sem4/study_material"
    youtube_dir = "sem4/youtube_links"
    os.makedirs(save_dir, exist_ok=True)
    os.makedirs(youtube_dir, exist_ok=True)

    # Targeted high-value portals
    targets = [
        "https://visionpapers.info/gtu-be-computer-engineering-sem-4-study-material/",
        "https://ayanmemon296.github.io/GTU-Study-Mates/Sem4/index.html",
        "https://www.gtumaterial.com/",
        "https://gturanker.org/papers/BE/07/4/",
        "https://gtustudy.in/computer-engineering-sem-4-old-paper/",
    ]

    # Browser Configuration for "Human-like" behavior
    browser_conf = BrowserConfig(
        headless=True,
        java_script_enabled=True,
        # Adding a common user agent to avoid being blocked as a bot
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    # Run configuration to handle dynamic content
    run_conf = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        # Wait for the page to fully settle (handles some JS redirects)
        wait_until="networkidle",
        # If a site has a "Wait 10 seconds" timer, this gives it time to load
        page_timeout=60000
    )

    visited_urls = set()

    async with AsyncWebCrawler(config=browser_conf) as crawler:

        async def interactive_dive(url, depth=0, max_depth=3):
            if url in visited_urls or depth > max_depth:
                return
            visited_urls.add(url)

            prefix = "🚀" if depth == 0 else "🔍"
            print(f"{prefix} Human-like Navigation (Depth {depth}): {url}")

            try:
                # 1. Navigate to page and let JS execute
                result = await crawler.arun(url=url, config=run_conf)

                if not result.success:
                    print(f"❌ Navigation failed for {url}")
                    return

                # Extract all links using markdown for high coverage
                content = result.markdown
                links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)

                if not links:
                    return

                for title, link in links:
                    title_lower = title.lower()
                    link_lower = link.lower()

                    # ⛔ STOP: Block non-degree / non-CE content
                    negative_keywords = ['12th', 'hsc', 'school', 'gujcet', 'board', 'mechanical', 'civil', 'electrical', 'chemical']
                    if any(kw in title_lower for kw in negative_keywords) or any(kw in link_lower for kw in negative_keywords):
                        continue

                    # ✅ VALIDATE: Is this Sem 4 CE related?
                    # Subject codes for 2018-19 and 2025-26
                    sem4_codes = ['3140702', '3140705', '3140707', '3140708', '3140709', '3140005', 'be04000221']
                    is_code_match = any(code in link_lower or code in title_lower for code in sem4_codes)

                    has_sem4 = any(kw in title_lower for kw in ['sem 4', 'semester 4', 'sem4']) or \
                               any(kw in link_lower for kw in ['sem4', '/4/'])
                    has_ce = any(kw in title_lower for kw in ['computer', 'ce', 'engineering']) or \
                             any(kw in link_lower for kw in ['computer', 'ce', 'engineering'])

                    if is_code_match or (has_sem4 and has_ce):
                        # TYPE A: Direct Download
                        if link_lower.endswith('.pdf') or link_lower.endswith('.docx'):
                            print(f"📥 Downloading File: {title}")
                            try:
                                filename = link.split('/')[-1].split('?')[0]
                                if not filename: filename = f"file_{hash(link)}.pdf"
                                r = requests.get(link, timeout=15)
                                with open(os.path.join(save_dir, filename), 'wb') as f:
                                    f.write(r.content)
                            except Exception as e:
                                print(f"❌ File error {link}: {e}")

                        # TYPE B: YouTube Links
                        elif "youtube.com" in link_lower or "youtu.be" in link_lower:
                            print(f"📹 Saving Video: {title}")
                            with open(os.path.join(youtube_dir, "links.txt"), "a", encoding="utf-8") as f:
                                f.write(f"{title} | {link}\n")

                        # TYPE C: The "Material Page" (Recursive Dive)
                        elif depth < max_depth:
                            # Only dive into trusted GTU-related domains
                            if any(domain in link for domain in ["visionpapers.info", "gtustudy.in", "gtumaterial.com", "gturanker.org", "github.io"]):
                                # We dive if it's a "download" page or a subject page
                                if any(kw in link_lower for kw in ['download', 'notes', 'paper', 'syllabus', 'solution']):
                                    await interactive_dive(link, depth + 1, max_depth)

            except Exception as e:
                print(f"❌ Critical Error navigating {url}: {e}")

        # Start the process
        for target in targets:
            await interactive_dive(target)

if __name__ == "__main__":
    asyncio.run(scrap_gtu_sem4_human())
