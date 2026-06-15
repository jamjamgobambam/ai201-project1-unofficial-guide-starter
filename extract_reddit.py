from pathlib import Path
import time
from datetime import datetime

from playwright.sync_api import Error as PlaywrightError, TimeoutError as PlaywrightTimeoutError, sync_playwright

OUT_DIR = Path("documents")
OUT_DIR.mkdir(exist_ok=True)

USER_AGENT = "script:ai201-unofficial-guide:v1.0 (student project by /u/anonymous)"

SOURCES = {
    # Reddit sources
    "reddit_computer_science_dept_so_bad.txt": "https://www.reddit.com/r/UMSL/comments/1798ldx/computer_science_dept_is_so_bad/",
    "reddit_how_is_computer_science_department.txt": "https://www.reddit.com/r/UMSL/comments/13b6t1k/how_is_the_computer_science_department/",
    "reddit_computer_science_students_program.txt": "https://www.reddit.com/r/UMSL/comments/c7jvwn/computer_science_students_how_do_you_feel_about/",
    "reddit_admitted_ms_cs.txt": "https://www.reddit.com/r/UMSL/comments/twxfkf/admitted_to_umsl_for_ms_in_cs/",
    }


def make_json_url(url):
    """Convert a Reddit thread URL into its public JSON version."""
    base = url.rstrip("/")
    return f"{base}/.json?raw_json=1"


def make_old_reddit_url(url):
    """Convert a Reddit thread URL into its old Reddit HTML version."""
    return url.replace("https://www.reddit.com/", "https://old.reddit.com/")


def fetch_page_text(page, url):
    """Fetch Reddit content in a real browser session and return text for parsing."""
    for target_url in (url, make_old_reddit_url(url), make_json_url(url)):
        try:
            page.goto(target_url, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)

            main = page.locator("main")
            if main.count() > 0:
                body_text = main.inner_text(timeout=10000)
            else:
                body_text = page.locator("body").inner_text(timeout=10000)

            if body_text.strip():
                return body_text

        except PlaywrightTimeoutError:
            continue
        except PlaywrightError:
            continue

    return None


def clean_body(text):
    """Normalize Reddit text and remove deleted or removed markers."""
    if not text:
        return ""
    text = text.strip()

    if text in ("[deleted]", "[removed]"):
        return ""
    return text


def format_timestamp(created_utc):
    """
    Convert a Unix timestamp to a formatted date string (YYYY-MM-DD).
    Returns "Unknown" if the timestamp is invalid or cannot be processed.
    """
    if not created_utc:
        return "Unknown"
    try:
        return datetime.fromtimestamp(created_utc).strftime("%Y-%m-%d")
    except (OSError, OverflowError, ValueError):
        return "Unknown"

def extract_title(page, fallback_url):
    """Pull a readable title from the loaded Reddit page."""
    for selector in ["h1", "title"]:
        try:
            locator = page.locator(selector)
            if locator.count() > 0:
                text = locator.first.inner_text(timeout=5000).strip()
                if text:
                    return text
        except PlaywrightTimeoutError:
            continue
        except PlaywrightError:
            continue

    return fallback_url.rstrip("/").split("/")[-1]


def format_reddit_document(source_url, page_text, title):
    """Format the rendered Reddit page into a plain-text document."""
    cleaned_text = clean_body(page_text)

    return (
        "Source: Reddit\n"
        f"Thread Title: {title}\n"
        f"URL: {source_url}\n\n"
        f"{cleaned_text}\n"
    )


def write_documents():
    """Fetch Reddit thread data and write formatted documents to disk."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(user_agent=USER_AGENT)
        page = context.new_page()

        for filename, url in SOURCES.items():
            print(f"Fetching {url}")

            raw_text = fetch_page_text(page, url)

            if not raw_text:
                print(f"Skipping {filename}; no data returned.")
                continue

            title = extract_title(page, url)
            document_text = format_reddit_document(url, raw_text, title)

            output_path = OUT_DIR / filename
            output_path.write_text(document_text, encoding="utf-8")

            print(f"Wrote {output_path}")

            # Slow down so we are not rapidly hitting Reddit.
            time.sleep(3)

        context.close()
        browser.close()


if __name__ == "__main__":
    write_documents()
