#!/usr/bin/env python3
"""Lint a technical analysis (final) or its exploration. Exit 1 on any error.

  lint_analysis.py FILE.md                 final analysis (WARN lines do not fail)
  lint_analysis.py --exploration FILE.md   exploration closed (no open row)
"""
import re
import sys

FORBIDDEN = re.compile(
    r"\bto be (?:confirmed|validated|verified|checked|defined|decided)\b"
    r"|\bnot (?:verified|checked)\b|\bunverified\b|\bopen (?:point|question)s?\b"
    r"|\bTBD\b|\bTODO\b|\bXXX\b|citation to add"
    r"|\bas of \d|\brecorded on\b|\blast commit on\b|\bdecided on \d"
    r"|\bdecision (?:made|taken) by\b",
    re.I,
)
# French equivalents only warn: some are legitimate in a French document.
PENDING_FR = re.compile(
    r"\bà (?:confirmer|valider|vérifier|définir|décider)\b"
    r"|\b(?:points?|questions?) ouverte?s?\b",
    re.I,
)
# A tag is only allowed in the exploration; "[Code](url)" is a normal link.
TAG = re.compile(
    r"\[(?:Code|DB|Prod|Source|Note|Decision|Inference|Proposal|Unknown|V|I|P|\?)\](?!\()"
)
SECTIONS = {"feature": list(range(1, 14)), "project": list(range(1, 9))}
TOPIC = ["Goal", "To do", "Starting point", "Pitfalls", "Done when",
         "Rollback", "Depends on", "Unblocks"]
HTML_TAGS = set(
    "a article aside b br button caption code col colgroup dd details div dl dt em fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 header hr i"
    " input kbd label legend li main nav ol optgroup option p path pre s section select small span strong"
    " sub summary sup svg table tbody td textarea tfoot th thead tr u ul".split()
)
CODE_EXT = (r"cs|csproj|ts|tsx|js|jsx|html|css|scss|vue|py|go|rs|java|kt|php|rb|sql"
            r"|ya?ml|json|xml|sh|ps1")


# Generic type in prose, such as List<OrderDto>: not a template placeholder.
GENERIC = re.compile(r"(?<=\w)<(?:[A-Z][\w.,?\[\] ]*|int|long|string|bool|decimal|double|object|byte)>")
STATUS_HEADERS = {"status", "statut"}
CLOSED, OPEN = {"closed", "done"}, {"open", "to do"}


def split_row(line):
    """Cells of a table row, without the emphasis or backticks around them."""
    row = re.sub(r"(?<!\\)\|$", "", line.strip()[1:])
    return [c.strip(" *_`") for c in re.split(r"(?<!\\)\|", row)]


def has_version_table(head):
    """Three-column table above the first section; its headers can be translated."""
    lines = head.split("\n")
    return any(
        a.strip().startswith("|") and len(split_row(a)) == 3 and all(split_row(a))
        and re.match(r"^\s*\|(?:\s*:?-+:?\s*\|){3}\s*$", b)
        for a, b in zip(lines, lines[1:])
    )


def blank(match):
    """Remove a block but keep its line count, so reported line numbers stay right."""
    return "\n" * match.group(0).count("\n")


def strip_fences(text):
    return re.sub(r"^ *```.*?^ *```[^\n]*", blank, text, flags=re.S | re.M)


def strip_html_blocks(text):
    """Blank HTML mockups: their labels are screen content, not statements."""
    out, inside = [], False
    for line in text.split("\n"):
        if not line.strip():
            inside = False
        elif not inside:
            m = re.match(r" {0,3}</?([a-zA-Z][a-zA-Z0-9]*)[\s>/]", line)
            inside = bool(m) and m.group(1).lower() in HTML_TAGS
        out.append("" if inside else line)
    return "\n".join(out)


def labels_in_order(block, labels):
    pos = []
    for lab in labels:
        m = re.search(r"^\*\*" + re.escape(lab) + r"\*\*", block, re.M)
        if not m:
            return f"missing **{lab}**"
        pos.append(m.start())
    return None if pos == sorted(pos) else "labels out of order"


def lint_tables(text):
    err, width = [], None
    for n, line in enumerate(text.split("\n"), 1):
        if not line.strip().startswith("|"):
            width = None
            continue
        cells = len(re.findall(r"(?<!\\)\|", line))
        if width is None:
            width = cells
        elif cells != width:
            err.append(f"line {n}: table row with {cells - 1} columns, expected {width - 1}")
    return err


def lint_final(raw):
    err, warn = [], []
    if len(re.findall(r"^ *```", raw, re.M)) % 2:
        err.append("unpaired ``` fence")
    body = strip_fences(raw)
    prose = strip_html_blocks(body)
    text = re.sub(r"`[^`\n]*`", "", prose)

    if not has_version_table(text.split("\n## ")[0]):
        err.append("version table (Author, Version, Date) missing above the first section")
    nums = [int(n) for n in re.findall(r"^## (\d+)\. ", text, re.M)]
    form = next((f for f, expected in SECTIONS.items() if nums == expected), None)
    if form is None:
        err.append(f"sections must be 1..13 (feature) or 1..8 (project) in order, found {nums}")
    if "```mermaid" not in raw:
        err.append("no mermaid diagram")
    if re.search(r"(?<!<)<(?:script|style|img|link)\b", body, re.I):
        err.append("mockups: <script>, <style>, <img> and <link> are not allowed")

    headings = set(re.findall(r"^#{2,6} (\d+(?:\.\d+)*)\.? ", text, re.M))
    for n, line in enumerate(text.split("\n"), 1):
        short = line.strip()[:80]
        for ref in re.findall(r"§ ?(\d+(?:\.\d+)*)", line):
            if ref not in headings:
                err.append(f"line {n}: § {ref} does not match any section")
        if FORBIDDEN.search(line):
            err.append(f"line {n}: forbidden phrase: {short}")
        if PENDING_FR.search(line):
            warn.append(f"line {n}: looks like a pending point: {short}")
        if TAG.search(line):
            err.append(f"line {n}: evidence tag in the final file: {short}")
        if re.search(r"\?\s*$", line):
            err.append(f"line {n}: open question: {short}")
        for link in re.findall(r"<<LINK: ?([^>]*)>>", line):
            warn.append(f"line {n}: annex link to fill in before sharing: {link}")
        for inner in re.findall(r"<([^<>\n]{2,60})>", GENERIC.sub("", re.sub(r"<<[^>]*>>", "", line))):
            word = re.match(r"/?([a-zA-Z0-9]*)", inner).group(1).lower()
            if word not in HTML_TAGS and "://" not in inner:
                err.append(f"line {n}: template placeholder left: {short}")
        if re.search(r"\btickets?\b", line, re.I):
            warn.append(f"line {n}: the analysis must not cite a ticket: {short}")

    # Inline code is kept here: paths are usually written between backticks.
    for n, line in enumerate(re.sub(r"https?://[^\s)>]+", "", prose).split("\n"), 1):
        short = line.strip()[:80]
        if re.search(r"\]\([^)]*\.md\b|\b[A-Za-z]:\\", line):
            err.append(f"line {n}: local file or path: {short}")
        elif re.search(r"\w\.md\b", line):
            warn.append(f"line {n}: .md file cited, allowed only for a repository file: {short}")
        if re.search(rf"\w\.(?:{CODE_EXT}):\d+", line):
            err.append(f"line {n}: line number in a code citation: {short}")

    if form == "project":
        guide = re.search(r"^## 5\. .*?(?=^## 6\. )", text, re.M | re.S).group(0)
        topics = re.split(r"^### (?=\S)", guide, flags=re.M)[1:]
        if not topics:
            err.append("section 5 has no topic")
        for topic in topics:
            why = labels_in_order(topic, TOPIC)
            if why:
                err.append(f"topic '{topic.splitlines()[0].strip()}': {why}")
    return err + lint_tables(prose), warn


def lint_exploration(raw):
    err, in_table, col = [], False, None
    for n, line in enumerate(strip_fences(raw).split("\n"), 1):
        short = line.strip()[:80]
        if "[Unknown]" in re.sub(r"`[^`\n]*`", "", line) and not line.startswith("Legend"):
            err.append(f"line {n}: [Unknown] left: {short}")
        if not line.strip().startswith("|"):
            in_table, col = False, None
            continue
        cells = [c.lower() for c in split_row(line)]
        if not in_table:
            in_table = True
            col = next((i for i, c in enumerate(cells) if c in STATUS_HEADERS), None)
        elif all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        elif col is None:  # no status column: look everywhere
            if OPEN & set(cells):
                err.append(f"line {n}: still open: {short}")
        else:
            status = cells[col] if col < len(cells) else ""
            if status in OPEN:
                err.append(f"line {n}: still open: {short}")
            elif status not in CLOSED and any(cells):
                err.append(f"line {n}: unknown status '{status}' (use open, closed, to do, done): {short}")
    return err, []


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console default is cp1252
    explo = "--exploration" in argv
    files = [a for a in argv if not a.startswith("--")]
    if len(files) != 1:
        print(__doc__)
        return 2
    with open(files[0], encoding="utf-8") as f:
        raw = f.read()
    err, warn = lint_exploration(raw) if explo else lint_final(raw)
    for line in warn:
        print("WARN " + line)
    print("\n".join(err) if err else "OK")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
