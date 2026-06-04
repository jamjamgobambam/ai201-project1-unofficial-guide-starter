#!/usr/bin/env python3
"""
Scrapes raw text from the OMSCS Unofficial Guide sources defined in planning.md.
Output files are saved to documents/ as <name>.txt.

Usage:
    python scraper.py              # scrape all sources
    python scraper.py --source 3  # scrape a single source by ID
"""

import re
import sys
import time
import json
import argparse
import requests
from bs4 import BeautifulSoup
from pathlib import Path

DOCUMENTS_DIR = Path(__file__).parent / "documents"
DELAY = 2  # seconds between requests to avoid rate-limiting

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

# Reddit needs its own user-agent string to avoid 429s
REDDIT_HEADERS = {
    "User-Agent": "OMSCS-Guide-Scraper/1.0 (academic research project)"
}

SOURCES = [
    {
        "id": 1,
        "name": "omscentral",
        "description": "OMS Reviews — Reviews for OMS Classes at Georgia Tech",
        "url": "https://www.omscentral.com",
        "type": "spa",
    },
    {
        "id": 2,
        "name": "omscs_rocks",
        "description": "omscs.rocks — Student-Run Sheet with course capacity data",
        "url": (
            "https://docs.google.com/spreadsheets/d/e/"
            "2PACX-1vRyHrRhH2V52bsYFEtm-8oJDaFOlyGYz6AKXm8WwsthN3fNP3KGkEx7O7D9Z"
            "HV3j2iKnzU2XHqoh4pQ/pubhtml"
        ),
        "type": "html",
    },
    {
        "id": 3,
        "name": "reddit_course_selection",
        "description": "Course & Specs Megathread — Selection, Choices & Registration",
        "url": "https://www.reddit.com/r/OMSCS/comments/1pyef5z/course_specs_megathread_selection_choices/",
        "type": "reddit",
    },
    {
        "id": 4,
        "name": "reddit_difficulty_2025",
        "description": "Courses Ranked by Difficulty Spring/Fall 2025",
        "url": "https://www.reddit.com/r/OMSCS/comments/1hsbc76/all_courses_ranked_by_difficulty_2025_springfall/",
        "type": "reddit",
    },
    {
        "id": 5,
        "name": "reddit_difficulty_summer_2025",
        "description": "Courses Ranked by Difficulty Summer 2025",
        "url": "https://www.reddit.com/r/OMSCS/comments/1k5k7av/all_courses_ranked_by_difficulty_2025_summer/",
        "type": "reddit",
    },
    {
        "id": 6,
        "name": "reddit_workload_distributions",
        "description": "Workload Distributions 2021–2024",
        "url": "https://www.reddit.com/r/OMSCS/comments/1dd0snd/all_courses_workload_distributions_table/",
        "type": "reddit",
    },
    {
        "id": 7,
        "name": "omshub",
        "description": "OMSHub — Wiki of Course Reviews and Ratings",
        "url": "https://www.omshub.org",
        "type": "spa",
    },
    {
        "id": 8,
        "name": "spec_machine_learning",
        "description": "Specialization in Machine Learning",
        "url": "https://omscs.gatech.edu/specialization-machine-learning",
        "type": "html",
    },
    {
        "id": 9,
        "name": "spec_artificial_intelligence",
        "description": "Specialization in Artificial Intelligence",
        "url": (
            "https://omscs.gatech.edu/specialization-artificial-intelligence"
            "-formerly-interactive-intelligence"
        ),
        "type": "html",
    },
    {
        "id": 10,
        "name": "spec_hci",
        "description": "Specialization in Human-Computer Interaction",
        "url": "https://omscs.gatech.edu/specialization-human-computer-interaction",
        "type": "html",
    },
    {
        "id": 11,
        "name": "spec_cpr",
        "description": "Specialization in Computational Perception and Robotics",
        "url": "https://omscs.gatech.edu/specialization-computational-perception-and-robotics",
        "type": "html",
    },
    {
        "id": 12,
        "name": "spec_computing_systems",
        "description": "Specialization in Computing Systems",
        "url": "https://omscs.gatech.edu/specialization-computing-systems",
        "type": "html",
    },
    {
        "id": 13,
        "name": "spec_computer_graphics",
        "description": "Specialization in Computer Graphics",
        "url": "https://omscs.gatech.edu/specialization-computer-graphics",
        "type": "html",
    },
]


def clean_text(text: str) -> str:
    """Collapse excess whitespace and blank lines."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def scrape_html(source: dict) -> str:
    """Fetch and extract visible text from a standard HTML page."""
    resp = requests.get(source["url"], headers=HEADERS, timeout=20)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")

    # Drop non-content tags
    for tag in soup(["script", "style", "nav", "footer", "aside", "noscript"]):
        tag.decompose()

    # For GA Tech pages, the main content is in the main/article element
    main = soup.find("main") or soup.find("article") or soup.find("body")
    text = main.get_text(separator="\n", strip=True) if main else soup.get_text(separator="\n", strip=True)

    header = f"SOURCE: {source['description']}\nURL: {source['url']}\n\n"
    return header + clean_text(text)


def scrape_reddit(source: dict) -> str:
    """Fetch a Reddit post and its comments using Reddit's JSON API."""
    json_url = source["url"].rstrip("/") + ".json?limit=500"
    resp = requests.get(json_url, headers=REDDIT_HEADERS, timeout=20)
    resp.raise_for_status()

    data = resp.json()
    lines = [
        f"SOURCE: {source['description']}",
        f"URL: {source['url']}",
        "",
    ]

    # data[0] = post, data[1] = comments
    post = data[0]["data"]["children"][0]["data"]
    lines.append(f"TITLE: {post['title']}")
    lines.append(f"Author: u/{post['author']} | Score: {post['score']} | "
                 f"Created: {post.get('created_utc', 'unknown')}")

    if post.get("selftext") and post["selftext"] not in ("[removed]", "[deleted]"):
        lines.append("")
        lines.append(post["selftext"])

    lines.append("")
    lines.append("=" * 60)
    lines.append("COMMENTS")
    lines.append("=" * 60)

    def extract_comments(children: list, depth: int = 0) -> None:
        for item in children:
            if item.get("kind") != "t1":
                continue
            d = item["data"]
            body = d.get("body", "")
            if body in ("[removed]", "[deleted]", ""):
                continue
            indent = "  " * depth
            lines.append(f"\n{indent}[u/{d['author']} | score: {d['score']}]")
            for line in body.splitlines():
                lines.append(f"{indent}{line}")
            replies = d.get("replies")
            if replies and isinstance(replies, dict):
                extract_comments(replies["data"]["children"], depth + 1)

    extract_comments(data[1]["data"]["children"])
    return clean_text("\n".join(lines))


def scrape_spa(source: dict) -> str:
    """
    Best-effort scrape of a JavaScript-rendered SPA.
    Only the server-rendered shell is captured; dynamic content requires Playwright.
    """
    resp = requests.get(source["url"], headers=HEADERS, timeout=20)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = clean_text(soup.get_text(separator="\n", strip=True))

    note = (
        f"[NOTE: {source['name']} ({source['url']}) is a JavaScript-rendered SPA.\n"
        "The text below is from the static HTML shell only. For full review data,\n"
        "run the Playwright-based scraper: python scraper_playwright.py]\n\n"
    )

    if len(text) < 300:
        return note + "(No meaningful static content found.)"

    header = f"SOURCE: {source['description']}\nURL: {source['url']}\n\n"
    return header + note + text


def scrape_source(source: dict) -> str:
    scrape_fn = {
        "html": scrape_html,
        "reddit": scrape_reddit,
        "spa": scrape_spa,
    }[source["type"]]
    return scrape_fn(source)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape OMSCS guide sources.")
    parser.add_argument(
        "--source",
        type=int,
        metavar="ID",
        help="Scrape only the source with this ID (1–13).",
    )
    args = parser.parse_args()

    DOCUMENTS_DIR.mkdir(exist_ok=True)

    sources_to_run = SOURCES
    if args.source:
        sources_to_run = [s for s in SOURCES if s["id"] == args.source]
        if not sources_to_run:
            print(f"No source with ID {args.source}. Valid IDs: 1–{len(SOURCES)}")
            sys.exit(1)

    errors = []
    for i, source in enumerate(sources_to_run):
        print(f"[{source['id']:>2}/{len(SOURCES)}] {source['name']} ... ", end="", flush=True)
        try:
            text = scrape_source(source)
            out_path = DOCUMENTS_DIR / f"{source['name']}.txt"
            out_path.write_text(text, encoding="utf-8")
            print(f"saved {len(text):,} chars -> documents/{out_path.name}")
        except requests.HTTPError as e:
            msg = f"HTTP {e.response.status_code}"
            print(f"FAILED ({msg})")
            errors.append((source["name"], msg))
        except Exception as e:
            print(f"FAILED ({e})")
            errors.append((source["name"], str(e)))

        # Respect rate limits — skip delay after the last item
        if i < len(sources_to_run) - 1:
            time.sleep(DELAY)

    print(f"\nDone. {len(sources_to_run) - len(errors)}/{len(sources_to_run)} sources saved to documents/")
    if errors:
        print("\nFailed sources:")
        for name, reason in errors:
            print(f"  - {name}: {reason}")


if __name__ == "__main__":
    main()
