# Required structure

Headings are in English; translate them when the document is written in another language. Same numbers, same order, in every analysis.

````markdown
# Functional analysis – <Product> v<version>

Legend: **[Source]** … · **[Note]** … · **[Code]** … · **[Decision]** … · **[Inference]** … · **[Unknown]** …

---

## 1. Context and scope
**Goal [Source]**: one sentence.
**In scope [Source]**: short list.
**Out of scope [Source]**: short list.
**Requirements removed from the scope**: REQ-xxx (short reason) → see §4.
**Source status [Source]**: version, date, approver, status (or "informal: <notes, thread, issue…>, <date>").
**Cross-cutting constraints [Source]**: list (languages, accessibility, performance…).

## 2. Glossary
| Term | Definition | Source |

## 3. Task list
One sentence: 1 card = 1 requirement, same identifier, same format.

### 3.1 <Theme>
#### <ID> – <Short title>
(card, see below)

## 4. Out of scope
### 4.1 <Reason> (already done, duplicate, deferred…)
| ID | Title | Reason / finding in the code |

## 5. Open points
| # | Open point | ID | Type | Question to settle |

## 6. Link to the source
Per source: file, version, author, status, official link (or "to be filled in"). Requirement IDs: from the source, or assigned by this analysis.

## 7. Analysis sources
| Source | Use | Limit |
````

A card (section 3):

````markdown
#### <ID> – <Short title>

> **As a** <actor>, **I want** <action>, **so that** <benefit>.

**Mockup**

<div …>HTML mockup</div>

*Source: figure N (<document, date, origin>). Redrawn in HTML.*

**To do / change**
- Verb in the imperative, one observable action per line.
- **[Note]** / **[Decision]** for everything that does not come from the source.

**Business rules**: what is required and what is forbidden. [Source <ID>]

**Acceptance criteria**: checkable statements, separated by ";".

```mermaid
flowchart TD
  …
```
(only if a flow or states help; otherwise omit)

**Code status**: not checked.
(or [Code] list: what exists, what is missing, what contradicts the source, `file:line`, method, "Not checked: …")
````

Card rules:
- Fixed order: user story → mockup → to do → rules → criteria → diagram → code status.
- Every line carries a source (tag at the start or end of the line). No tag = forbidden.
- No empty section in a card, except mockup ("No mockup in the source.") and code status ("not checked").
- Keep the card short: cut everything the developer does not use.

## HTML mockup

Full example of a screen (filtered list inside the application shell). Copy it, then adapt it faithfully to the source figure: same labels, same layout, product colors. No blank line inside the block.

```html
<div style="max-width:960px;border:1px solid #d1d5db;border-radius:6px;overflow:hidden;font:13px/1.4 system-ui,sans-serif;color:#1f2937;background:#fff">
  <div style="display:flex;align-items:center;gap:16px;padding:10px 16px;background:#1e3a5f;color:#fff">
    <strong>MyApp</strong><span>Orders</span><span style="opacity:.7">Customers</span><span style="opacity:.7">Settings</span>
    <span style="margin-left:auto;opacity:.8">EN ▾ &nbsp; ☺ Operator</span>
  </div>
  <div style="padding:16px">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
      <h2 style="margin:0;font-size:18px">All orders</h2>
      <button style="padding:7px 14px;background:#2563eb;color:#fff;border:0;border-radius:4px">+ New order</button>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px">
      <input placeholder="Search for a customer" style="padding:6px;border:1px solid #d1d5db;border-radius:4px">
      <select style="padding:6px;border:1px solid #d1d5db;border-radius:4px"><option>Customer: all</option></select>
      <select style="padding:6px;border:1px solid #d1d5db;border-radius:4px"><option>Type: all</option></select>
      <button style="padding:6px 10px;background:#fff;border:1px solid #d1d5db;border-radius:4px">Filters ⚙</button>
    </div>
    <div style="overflow-x:auto">
      <table style="border-collapse:collapse;width:100%;font-size:12px">
        <tr style="background:#f3f4f6;text-align:left"><th style="padding:8px;border-bottom:1px solid #e5e7eb">Order</th><th style="padding:8px;border-bottom:1px solid #e5e7eb">Customer</th><th style="padding:8px;border-bottom:1px solid #e5e7eb">Type</th><th style="padding:8px;border-bottom:1px solid #e5e7eb">Status</th></tr>
        <tr><td style="padding:8px;border-bottom:1px solid #e5e7eb">ORD-1042</td><td style="padding:8px;border-bottom:1px solid #e5e7eb">Smith Ltd</td><td style="padding:8px;border-bottom:1px solid #e5e7eb">Standard</td><td style="padding:8px;border-bottom:1px solid #e5e7eb"><span style="padding:2px 8px;border-radius:10px;background:#dcfce7;color:#166534">Approved</span></td></tr>
        <tr><td style="padding:8px;border-bottom:1px solid #e5e7eb">ORD-1043</td><td style="padding:8px;border-bottom:1px solid #e5e7eb">Martin Inc</td><td style="padding:8px;border-bottom:1px solid #e5e7eb">Express</td><td style="padding:8px;border-bottom:1px solid #e5e7eb"><span style="padding:2px 8px;border-radius:10px;background:#fef9c3;color:#854d0e">Draft</span></td></tr>
      </table>
    </div>
  </div>
</div>
```

*Source: figure N (document, date, origin). Redrawn in HTML, illustrative data.*

States (one block per state, bold caption above):

```html
<p style="margin:12px 0 4px;font-weight:600">State: validation error</p>
<div style="max-width:420px;border:1px solid #fca5a5;background:#fef2f2;color:#991b1b;padding:10px;border-radius:4px;font:13px system-ui,sans-serif">Select at least one item.</div>
<p style="margin:12px 0 4px;font-weight:600">State: modal open</p>
<div style="max-width:420px;border:1px solid #d1d5db;border-radius:6px;box-shadow:0 4px 12px rgba(0,0,0,.15);padding:16px;font:13px system-ui,sans-serif;background:#fff">
  <strong>Export orders</strong>
  <div style="margin:12px 0"><label>From <input type="date" style="padding:4px"></label> <label>to <input type="date" style="padding:4px"></label></div>
  <div style="text-align:right"><button style="padding:6px 12px;background:#fff;border:1px solid #d1d5db;border-radius:4px">Cancel</button> <button style="padding:6px 12px;background:#2563eb;color:#fff;border:0;border-radius:4px">Confirm</button></div>
</div>
```

Common elements:
- Checkbox: `<label><input type="checkbox" checked> Print</label>`
- Toggle: `<span style="display:inline-block;width:32px;height:16px;border-radius:8px;background:#2563eb"></span>`
- Tabs: `<span style="padding:6px 12px;border-bottom:2px solid #2563eb">Active</span>`
- Disabled button: `<button disabled style="opacity:.5">…</button>`
- Icons: Unicode characters (⚙ ✎ ✕ ▾ ⋮) or inline `<svg>`. Never an external image.

Check: open the Markdown preview; every mockup renders, no raw HTML text, no blank line inside a block, side-by-side comparison with the source figure.
