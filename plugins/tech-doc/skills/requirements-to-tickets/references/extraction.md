# Extracting requirements from a source

The goal is the **complete** text, tables included. Everything else in the process rests on this, and the characteristic failure is silent: you get clean-looking output, the requirements just read as thin and obvious, and nobody notices until a developer asks "is that really all it says?".

## The table trap

Requirements documents put the binding detail in tables. A typical requirement has a paragraph of intro and then a table carrying *User goal*, *Expected behavior*, *Business rules*, *UI/UX elements*. Most naive extractions walk paragraphs only and drop all of it.

**The tell:** requirements that look one-line and self-evident. Real requirements are rarely that tidy. When you see a whole document of them, re-extract with table support before writing a single task.

## `.docx`

A `.docx` is a zip. The text lives in `word/document.xml`. The Read tool cannot parse it — extract first.

**PowerShell (Windows), paragraphs and tables:**

```powershell
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::OpenRead($docxPath)
$entry = $zip.Entries | Where-Object { $_.FullName -eq 'word/document.xml' }
$reader = New-Object System.IO.StreamReader($entry.Open())
$xmlContent = $reader.ReadToEnd()
$reader.Close(); $zip.Dispose()

$xml = [xml]$xmlContent
$ns = New-Object System.Xml.XmlNamespaceManager($xml.NameTable)
$ns.AddNamespace('w', 'http://schemas.openxmlformats.org/wordprocessingml/2006/main')

# Walk body children in document order so tables stay attached to the
# requirement they belong to. Ordering matters: a table extracted out of
# sequence is worse than no table, because you cannot tell which
# requirement it documents.
foreach ($node in $xml.SelectNodes('//w:body/*', $ns)) {
    switch ($node.LocalName) {
        'p' {
            $text = ($node.SelectNodes('.//w:t', $ns) | ForEach-Object { $_.InnerText }) -join ''
            if ($text.Trim()) { $text }
        }
        'tbl' {
            foreach ($row in $node.SelectNodes('.//w:tr', $ns)) {
                $cells = foreach ($cell in $row.SelectNodes('.//w:tc', $ns)) {
                    (($cell.SelectNodes('.//w:t', $ns) | ForEach-Object { $_.InnerText }) -join '')
                }
                '| ' + ($cells -join ' | ') + ' |'
            }
        }
    }
}
```

**Python, if available** — shorter, same ordering concern:

```python
from docx import Document          # pip install python-docx
doc = Document(path)
# NB: doc.paragraphs and doc.tables are separate collections and lose
# interleaving. For document order, iterate doc.element.body and dispatch
# on tag ('}p' vs '}tbl'), same as the PowerShell above.
```

Save the result to the scratchpad as plain text and work from that file.

## `.pdf`

Use the Read tool — it handles PDFs natively via the `pages` parameter (max 20 pages per call, and required past 10 pages). Read in ranges and note that tables in PDFs often arrive as misaligned column runs; re-read a page whose structure looks scrambled before interpreting it.

## Online document (wiki, shared drive, online editor)

Ask the user to export to `.docx` or `.pdf` rather than pasting — pasted content loses tables, which is the exact failure this document exists to prevent.

## Notes, email threads, issues, conversation

There is no format to decode here. The risk is losing who said what, and when.

- Save the text verbatim to the scratchpad, with author and date per message when known. Include issue comments: decisions often sit there, not in the description.
- Separate requirements from discussion. An idea nobody agreed to is an open question, not a requirement.
- When two passages disagree, do not assume the latest one wins. Record both and raise an open question.

## After extraction

Build the flat inventory: **ID, title, verbatim body** per requirement. Then run two checks:

1. **Continuity.** Requirement IDs usually run in sequence per module (`REQ-001`…`REQ-020`). A hole is either a retired requirement or a missed extraction — determine which and note it. A silent hole is a requirement nobody planned. IDs you assigned yourself (`R-001`…) prove nothing here: re-read the source from top to bottom instead, and check that every passage is in a requirement, an open question or set aside on purpose.
2. **Count.** State the total. It anchors every later completeness check, and it is how you notice that a re-extraction found things the first pass missed.

Keep the source's requirement IDs exactly as written, including inconsistent ones (`REQ-A-001`, `REQ-A-002-005`). Normalizing them breaks traceability back to the source.
