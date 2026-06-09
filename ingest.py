import pdfplumber
from pathlib import Path
from typing import Optional
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter
import random


# ----------------
# Text Extraction
# ----------------
def _page_to_text(page) -> str:
    """
    Extracts text from a single pdfplumber page by sorting words on their
    (y, x) bounding-box position before joining them into lines.

    pdfplumber's default extract_text() reads text-objects in the order they
    appear in the PDF content stream, which causes multi-column layouts
    (e.g. RateMyProfessors review cards) to interleave characters from
    adjacent columns.  Sorting words by row-bucket then x-position gives
    correct left-to-right, top-to-bottom reading order regardless of layout.
    """
    words = page.extract_words(x_tolerance=3, y_tolerance=3)
    if not words:
        return ""

    # Bucket words into horizontal lines using an 8-point y tolerance —
    # generous enough to absorb slight baseline shifts within a real line.
    Y_BUCKET = 8
    buckets: dict[int, list] = {}
    for w in words:
        key = round(w["top"] / Y_BUCKET) * Y_BUCKET
        buckets.setdefault(key, []).append(w)

    lines = []
    for y_key in sorted(buckets):
        row = sorted(buckets[y_key], key=lambda w: w["x0"])
        lines.append(" ".join(w["text"] for w in row))
    return "\n".join(lines)


def extract_text_from_pdf(filepath: str) -> Optional[str]:
    """
    Safely opens a local PDF file and extracts all available text.
    
    Args:
        filepath: The path to the PDF document.
        
    Returns:
        A single string containing all raw text from the PDF, 
        or None if the file is unreadable.
    """
    path = Path(filepath)
    
    # 1. Validation check
    if not path.exists():
        print(f"[ERROR] File not found: {filepath}")
        return None
    if path.suffix.lower() != ".pdf":
        print(f"[ERROR] File is not a PDF: {filepath}")
        return None

    # 2. Extraction phase
    try:
        with pdfplumber.open(path) as pdf:
            pages_text = []
            
            # Iterate through every page in the document
            for page_num, page in enumerate(pdf.pages, start=1):
                text = _page_to_text(page)

                if text:
                    pages_text.append(text)
                else:
                    # Helpful debug info for pages that are purely images/scans
                    print(f"  [WARN] Page {page_num} in '{path.name}' contained no extractable text.")
            
            # Join all pages together with double newlines
            raw_text = "\n\n".join(pages_text)
            
            # Return the text if it's not entirely empty
            return raw_text if raw_text.strip() else None
            
    except Exception as e:
        print(f"[ERROR] Failed to read '{path.name}': {e}")
        return None


# ------------------------
# Pre-processing Markdown
# ------------------------

UNIVERSAL_PATTERNS: list[re.Pattern] = [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in [
    # ── Navigation / site chrome ──────────────────────────────────────────
    r"^skip to main content.*$",
    r"^r/\w+\s+search in r/\w+.*$",            
    r"^search in r/\w+.*$",
    r"^\s*\[\s*\+\s*\]\s*create\s*$",          
    r"^\s*create\s*$",
    r"^rate\s*$",                               
    r"^compare\s*$",                            
    r"^rate\s+compare\s*$",

    # ── Pagination / URL artifacts ────────────────────────────────────────
    r"^https?://\S.*$",                          # any line that is purely a URL (with or without page suffix)
    r"^\d{1,2}/\d{1,2}/\d{2,4},\s*\d{1,2}:\d{2}\s*(AM|PM).*$",

    # ── Reddit UI noise ───────────────────────────────────────────────────
    r"^archived post\..*$",
    r"^new comments cannot be posted.*$",
    r"^sort by:.*$",
    r"^\s*search comments\s*$",
    r"^[↑↓⊖]\s*\d+\s*[↑↓⊖]?\s*(\.\.\.)?$",
    r"^\s*\d+\s*(upvotes?|points?|comments?)\s*$",
    r"^\d{1,4}$",                                # bare vote-count numbers on their own line
    r"^\d{1,4}\s+\d{1,4}$",                     # "7 21" style upvote+comment count pairs
    r"^r/\w+\s*[•·]\s*\d+(?:mo|[ydhm])\s+ago.*$",  # "r/columbia • 3y ago" subreddit headers
    r"^\s*share\s*$",
    r"^\s*save\s*$",
    r"^\s*promoted\s*$",
    r"^.+\s*[•·]\s*promoted\s*$",               # "Username • Promoted" ad labels
    r"^(shop now|learn more|sign up|get started|buy now)\s+\S+\s*$",  # ad CTA fragments
    r"^\d+\s+repl(y|ies)\s*$",                  # "1 Reply" / "2 Replies" reply-count buttons

    # ── RMP structural / UI labels ────────────────────────────────────────
    r"^overall quality based\s*$",
    r"^on\s+\d+\s+ratings?\s*$",
    r"^rating\s+distribu.*$",
    r"^similar\s+professo.*$",
    r"^\d+\s+student\s+ratings?\s*$",
    r"^(awesome|great|good|ok|awful)\s+\d\s*$",   
    r"^\d+%\s*$",                                  
    r"^would\s+take\s+again\s*$",
    r"^level\s+of\s+difficulty\s*$",
    r"^all\s+courses\s*$",
    r"^\d+\.\d+\s*$",                              
    r"^/\s*5\s*$",                                 
    r"^az\s*$",
    r"^ot\s*$",
    
    # ── RMP per-review field labels ───────────────────────────────────────
    r"^for credit:\s*$",
    r"^attendance:\s*$",
    r"^would take again:\s*$",
    r"^grade:\s*$",
    r"^textbook:\s*$",

    # ── Legal & UI boilerplate ────────────────────────────────────────────
    r"^reddit rules\s+privacy policy.*$",         # full footer concatenated onto one line
    r"^reddit rules\s*$",
    r"^privacy policy\s*$",
    r"^user agreement\s*$",
    r"^your privacy choices\s*$",
    r"^accessibility\s*$",
    r"^reddit,?\s+inc\..*$",
    r"^© \d{4}.*$",
    r"^do not sell.*$",
    r"^help\s*$",
    r"^site guidelines\s*$",
    r"^terms\s*(&|and)\s*conditions\s*$",
    r"^copyright compliance policy\s*$",
    r"^ca notice at collection\s*$",
    r"^rate my professors.*$",
    r"^r\s*m\s*p\s*$",

    # ── "Helpful N  0" vote rows ──────────────────────────────────────────
    r"^helpful\s+[↑↓🖒🖓]?\s*\d+\s+[↑↓🖒🖓]?\s*\d+\s*$",
    r"^helpful\s+\d+\s*$",

    # ── Tag badges (ALL CAPS single-line labels) ──────────────────────────
    r"^[A-Z][A-Z\s/]{5,60}$",
]]

FIELD_LINE = re.compile(
    r"^(for credit|attendance|would take again|grade|textbook)\s*:\s*(.+)$",
    re.IGNORECASE,
)
LONE_RATING = re.compile(r"^\d+\.\d+\s*$")
MULTI_BLANK = re.compile(r"\n{3,}")


# ──────────────────────────────────────────────
# 2. Dynamic Pattern Builder
# ──────────────────────────────────────────────
def build_contextual_patterns(professor_name: str, department: str) -> list[re.Pattern]:
    """
    Compiles regex patterns dynamically based on the specific document being processed.
    """
    dynamic_patterns = []
    
    if professor_name:
        escaped_name = re.escape(professor_name)
        dynamic_patterns.append(re.compile(rf"^{escaped_name}\s*$", re.IGNORECASE))
        dynamic_patterns.append(re.compile(rf"^i'm\s+professor\s+{escaped_name}\s*$", re.IGNORECASE))
        
    if department:
        escaped_dept = re.escape(department)
        dynamic_patterns.append(re.compile(rf"^{escaped_dept}\s*$", re.IGNORECASE))
        if professor_name:
            dynamic_patterns.append(re.compile(rf"^{escaped_name}.*{escaped_dept}.*columbia.*$", re.IGNORECASE))

    # Catch universal school headers
    dynamic_patterns.append(re.compile(r"^columbia\s+university\s*$", re.IGNORECASE))

    return dynamic_patterns


# ──────────────────────────────────────────────
# 3. Public Helpers
# ──────────────────────────────────────────────
def is_boilerplate(line: str, active_patterns: list[re.Pattern]) -> bool:
    """Checks a line against the provided list of compiled patterns."""
    stripped = line.strip()
    if not stripped:
        return False
    for pat in active_patterns:
        if pat.fullmatch(stripped) or pat.match(stripped):
            return True
    return False

def reformat_field_line(line: str) -> Optional[str]:
    m = FIELD_LINE.match(line.strip())
    if m:
        label, value = m.group(1).strip().title(), m.group(2).strip()
        return f"**{label}:** {value}"
    return None


# ──────────────────────────────────────────────
# 4. Main Public Function
# ──────────────────────────────────────────────
def clean_to_markdown(
    raw_text: str, 
    source_hint: str = "", 
    professor_name: str = "", 
    department: str = ""
) -> str:
    """
    Cleans extracted text dynamically based on provided context.
    """
    if not raw_text or not raw_text.strip():
        return ""

    # Combine the universal patterns with the dynamically generated ones for this file
    active_patterns = UNIVERSAL_PATTERNS + build_contextual_patterns(professor_name, department)

    lines = raw_text.splitlines()
    cleaned: list[str] = []

    if source_hint:
        cleaned.append(f"# {source_hint.strip()}\n")

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            cleaned.append("")
            i += 1
            continue

        if is_boilerplate(stripped, active_patterns):
            # If this line is a "Promoted" marker, skip everything that follows
            # until the next real comment (username • timestamp).  This removes
            # ad body text that appears after the label without needing to know
            # anything about the specific ad content.
            if re.search(r"\bpromoted\b", stripped, re.IGNORECASE):
                i += 1
                _new_comment = re.compile(
                    r"^[A-Za-z0-9_]+(?:\s+OP)?\s*[•·]\s*\d+(?:mo|[ydhm])\s+ago",
                    re.IGNORECASE,
                )
                while i < len(lines) and not _new_comment.match(lines[i].strip()):
                    i += 1
            else:
                i += 1
            continue

        reformatted = reformat_field_line(stripped)
        if reformatted:
            cleaned.append(reformatted)
            i += 1
            continue

        # ── Detect inline "quality / difficulty / course" headers ───────
        if LONE_RATING.match(stripped):
            quality = stripped
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            difficulty = ""
            course = ""
            if j < len(lines) and LONE_RATING.match(lines[j].strip()):
                difficulty = lines[j].strip()
                k = j + 1
                while k < len(lines) and not lines[k].strip():
                    k += 1
                if k < len(lines) and re.match(r"^[A-Z]{2,8}\s*[A-Z]?\d{3,7}\s*\w*\b", lines[k].strip()):
                    course = lines[k].strip()
                    i = k + 1
                else:
                    i = j + 1
            else:
                i += 1

            parts = []
            if quality:
                parts.append(f"Quality: **{quality}**")
            if difficulty:
                parts.append(f"Difficulty: **{difficulty}**")
            if course:
                parts.append(f"Course: `{course}`")
            if parts:
                cleaned.append("### " + " · ".join(parts))
            continue

        # ── Reddit-style usernames + timestamps ─────────────────────────
        user_ts = re.match(
            r"^([A-Za-z0-9_]+(?:\s+OP)?)\s*[•·]\s*(\d+(?:mo|[ydhm])\s+ago)"
            r"(?:\s*[•·]\s*edited\s+\d+(?:mo|[ydhm])\s+ago)?\s*$",
            stripped, re.IGNORECASE,
        )
        if user_ts:
            user, ts = user_ts.group(1).strip(), user_ts.group(2).strip()
            cleaned.append(f"\n**{user}** *({ts})*")
            i += 1
            continue

        # ── Flair lines (e.g. "CC '23", "SEAS", "Admit:cake:") ─────────
        if re.match(
            r"^(CC|SEAS|SEAS'?\s*'\d{2}|GS|BC|barnard)\s*'?\d{0,2}$"
            r"|^[A-Za-z][A-Za-z\s]*:[a-z_]+:\s*$",   # shortcode-emoji flair e.g. "Admit:cake:"
            stripped, re.IGNORECASE,
        ):
            cleaned.append(f"*{stripped}*")
            i += 1
            continue

        cleaned.append(stripped)
        i += 1

    result = "\n".join(cleaned)
    result = MULTI_BLANK.sub("\n\n", result)
    return result.strip()

# ──────────────────────────────────────────────
# 5. Garble Detection
# ──────────────────────────────────────────────

# Matches a line that ends with 1–3 alphabetic characters preceded by whitespace.
# This is the structural fingerprint of a word cut at a PDF column boundary,
# e.g. "He was als", "credit. Very unforgivi[ng]", "Luckily, Pro[fessor]".
_TRUNCATED_ENDING = re.compile(r"\s([A-Za-z]{1,3})$")

# A standalone line that IS itself a short alphabetic fragment (e.g. "oon", "Az")
# meaning the fragment wrapped onto its own line rather than trailing a longer line.
_STANDALONE_FRAGMENT = re.compile(r"^[A-Za-z]{1,5}$")

# Short strings that are legitimate line-endings or standalone words — do not
# count these as truncation evidence even though they are 1–5 characters.
_COMMON_ENDINGS = frozenset({
    "a", "all", "an", "as", "at", "be", "by", "do", "he", "if", "in",
    "is", "it", "me", "my", "no", "of", "on", "or", "so", "to",
    "up", "us", "we", "the", "and", "but", "can", "did", "for",
    "get", "got", "had", "has", "her", "his", "how", "its", "may",
    "not", "now", "our", "out", "say", "she", "too", "was", "who",
    "you", "i", "ok", "yes", "good", "bad", "true",
})


def _is_garbled(text: str, threshold: float = 0.35) -> bool:
    """
    Returns True when ≥25 % of content lines show a truncation artifact —
    either a line that ENDS with a short non-word alpha fragment, or a line
    that IS entirely a short fragment (a wrapped continuation of a cut word).

    Why this works: RateMyProfessors PDFs are saved from a browser where
    review text sits inside narrow fixed-width cards.  Words that overflow
    the column edge are cut off — the characters are simply absent from the
    PDF.  The word-position extractor cannot recover them.  The result is a
    repeating pattern of truncated endings ("als", "h", "Ma") and standalone
    orphaned fragments ("oon", "Az") on their own lines.  A legitimate chunk
    of student-review text has almost none of these patterns.
    """
    # Only test plain content lines — skip markdown headers, bold labels,
    # and bullet points which have their own short endings for valid reasons.
    lines = [
        ln.strip() for ln in text.splitlines()
        if ln.strip()
        and not ln.strip().startswith(("#", "**", "*", "###", "-", ">"))
    ]
    if len(lines) < 3:
        return False

    def _is_truncated(ln: str) -> bool:
        # Case 1: line ends with a short non-word fragment after whitespace
        m = _TRUNCATED_ENDING.search(ln)
        if m and m.group(1).lower() not in _COMMON_ENDINGS:
            return True
        # Case 2: entire line is itself a short alphabetic fragment
        if _STANDALONE_FRAGMENT.fullmatch(ln) and ln.lower() not in _COMMON_ENDINGS:
            return True
        return False

    truncated = sum(1 for ln in lines if _is_truncated(ln))
    return (truncated / len(lines)) >= threshold


# ──────────────────────────────────────────────
# 6. Chunking
# ──────────────────────────────────────────────
_SPLITTER = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=75,
    separators=["\n---\n", "\n## ", "\n\n", "\n", " "],
    length_function=len,
)

def chunk_text(cleaned: str, source: str) -> list[dict]:
    """
    Splits a cleaned markdown string into overlapping chunks.
    Each chunk dict carries 'text', 'source', and 'chunk_index' metadata.
    """
    raw_chunks = _SPLITTER.split_text(cleaned)
    return [
        {"text": chunk, "source": source, "chunk_index": i}
        for i, chunk in enumerate(raw_chunks)
        if len(chunk.strip()) >= 75       # drop near-empty chunks (username-only, stray headers)
        and not _is_garbled(chunk)        # drop multi-column PDF extraction artifacts
    ]


# ──────────────────────────────────────────────
# 6. Document Registry
# ──────────────────────────────────────────────
DOCUMENTS = [
    {
        "path": "documents/any CS professors_classes recommendations_ _ r_columbia.pdf",
        "source_hint": "r/columbia — CS Professors/Classes Recommendations",
    },
    {
        "path": "documents/Best and Worst CS Professors_Classes _ r_columbia.pdf",
        "source_hint": "r/columbia — Best and Worst CS Professors/Classes",
    },
    {
        "path": "documents/Best computer science classes at Columbia_ _ r_columbia.pdf",
        "source_hint": "r/columbia — Best Computer Science Classes at Columbia",
    },
    {
        "path": "documents/CS courses _ r_columbia.pdf",
        "source_hint": "r/columbia — CS Courses",
    },
    {
        "path": "documents/Easy A CS Courses 4xxx, 3xxx _ r_columbia.pdf",
        "source_hint": "r/columbia — Easy A CS Courses",
    },
    {
        "path": "documents/Homayoon Beigi at Columbia University _ Rate My Professors.pdf",
        "source_hint": "Rate My Professors — Homayoon Beigi",
        "professor_name": "Homayoon Beigi",
        "department": "Computer Science",
    },
    {
        "path": "documents/Jae Woo Lee at Columbia University _ Rate My Professors.pdf",
        "source_hint": "Rate My Professors — Jae Woo Lee",
        "professor_name": "Jae Woo Lee",
        "department": "Computer Science",
    },
    {
        "path": "documents/Paul Blaer at Columbia University _ Rate My Professors.pdf",
        "source_hint": "Rate My Professors — Paul Blaer",
        "professor_name": "Paul Blaer",
        "department": "Computer Science",
    },
    {
        "path": "documents/SEAS CS Core Classes_Difficulty _ r_columbia.pdf",
        "source_hint": "r/columbia — SEAS CS Core Classes Difficulty",
    },
    {
        "path": "documents/Useful CS classes that's not O.S _ r_columbia.pdf",
        "source_hint": "r/columbia — Useful CS Classes",
    },
    {
        "path": "documents/planning for cs courses _ r_columbia.pdf",
        "source_hint": "r/columbia — Planning for CS Courses",
    },
]


# ==========================================
# Test Execution Block
# ==========================================
if __name__ == "__main__":
    all_chunks: list[dict] = []

    for doc in DOCUMENTS:
        path = doc["path"]
        print(f"\nProcessing: {path}")

        raw = extract_text_from_pdf(path)
        if not raw:
            print("  [SKIP] No text extracted.")
            continue

        cleaned = clean_to_markdown(
            raw_text=raw,
            source_hint=doc.get("source_hint", ""),
            professor_name=doc.get("professor_name", ""),
            department=doc.get("department", ""),
        )

        chunks = chunk_text(cleaned, source=doc.get("source_hint", path))
        all_chunks.extend(chunks)

        print(f"  Raw chars:     {len(raw)}")
        print(f"  Cleaned chars: {len(cleaned)}  (removed {len(raw) - len(cleaned)})")
        print(f"  Chunks:        {len(chunks)}")

    print(f"\n{'='*50}")
    print(f"TOTAL CHUNKS ACROSS ALL DOCUMENTS: {len(all_chunks)}")

    if len(all_chunks) >= 5:
    # 1. Grab 5 unique random chunks from the list
        random_chunks = random.sample(all_chunks, 5)

    # 2. Loop through and print the entire text of each
        for i, chunk in enumerate(random_chunks):
            print("\n==========================================")
            print(f"--- Random Chunk Selection #{i + 1} ---")
            print("==========================================")
            print(chunk["text"])
            print(f"\n[Character Count: {len(chunk['text'])}]")
    else:
        print(f"Not enough chunks! Only found {len(all_chunks)} chunks total.")

