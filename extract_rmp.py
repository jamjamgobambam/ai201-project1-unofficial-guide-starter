from pathlib import Path
import re

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

SOURCES = {
    # Rate My Professors sources
    "rmp_mark_hauschild.txt": "https://www.ratemyprofessors.com/professor/1927206",
    "rmp_uday_chakraborty.txt": "https://www.ratemyprofessors.com/professor/1624566",
    "rmp_robert_lovelace.txt": "https://www.ratemyprofessors.com/professor/816902",
    "rmp_henry_kang.txt": "https://www.ratemyprofessors.com/professor/517905",
    "rmp_wenjie_he.txt": "https://www.ratemyprofessors.com/professor/2531472",
    "rmp_sanjiv_bhatia.txt": "https://www.ratemyprofessors.com/professor/599642",
    "rmp_steve_riegerix.txt": "https://www.ratemyprofessors.com/professor/2276329",
    "rmp_badri_adhikari.txt": "https://www.ratemyprofessors.com/professor/2591608",
    "rmp_ankit_chaudhary.txt": "https://www.ratemyprofessors.com/professor/2532113",
    "rmp_sharlee_climer.txt": "https://www.ratemyprofessors.com/professor/2919937",
}

OUT_DIR = Path("documents")
OUT_DIR.mkdir(exist_ok=True)

def click_load_more_until_done(page):
    """Click any visible RMP load-more buttons until the page stops exposing them."""
    button_names = ["Load More Ratings", "Load More", "Show More"]

    while True:
        clicked = False

        for name in button_names:
            locator = page.get_by_role("button", name=re.compile(name, re.IGNORECASE))
            try:
                if locator.count() > 0:
                    button = locator.first
                    if button.is_visible():
                        button.click(timeout=3000)
                        page.wait_for_timeout(1500)
                        clicked = True
                        break
            except PlaywrightTimeoutError:
                pass

        if not clicked:
            break


def clean_text(text):
    lines = []
    previous_blank = False

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            if not previous_blank:
                lines.append("")
            previous_blank = True
            continue

        previous_blank = False

        if line == "Advertisement":
            continue
        if line.startswith("Page Title:"):
            continue
        if line.startswith("URL:"):
            continue
        if line.startswith("Recent events:"):
            continue
        if line.startswith("Snapshot:"):
            continue

        lines.append(line)

    return "\n".join(lines).strip()


def extract_page_text(page):
    try:
        panel = page.get_by_role("tabpanel").first
        if panel.count() > 0 and panel.is_visible():
            return panel.inner_text(timeout=10000)
    except PlaywrightTimeoutError:
        pass

    try:
        main = page.locator("main")
        if main.count() > 0:
            return main.inner_text(timeout=10000)
    except PlaywrightTimeoutError:
        pass

    return page.locator("body").inner_text(timeout=10000)


def fetch_document_text(page, url):
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(2000)

    if "/professor/" in url:
        click_load_more_until_done(page)
        page.wait_for_timeout(1000)

    title = page.title().strip()
    body_text = extract_page_text(page)
    cleaned_text = clean_text(body_text)

    return f"{title}\nURL: {url}\n\n{cleaned_text}\n"


def write_documents():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        for name, url in SOURCES.items():
            document_text = fetch_document_text(page, url)
            output_path = OUT_DIR / name
            output_path.write_text(document_text, encoding="utf-8")
            print(f"Wrote {output_path}")

        context.close()
        browser.close()


if __name__ == "__main__":
    write_documents()