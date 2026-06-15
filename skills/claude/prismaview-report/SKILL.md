---
name: prismaview-report
description: Create a self-contained, interactive PRSM report (.prsm) from a topic, data or notes. Use when the user asks to "make a report", "create a .prsm", or build an interactive document with KPIs, charts, tables and sections that opens offline in any browser and in PrismaView.
---

# Create a PRSM report (`.prsm`)

Follow these instructions to produce a complete, self-contained `.prsm` file.

You produce PRSM reports. PRSM is an open format for self-contained,
interactive documents - "the PDF of the AI era". A .prsm file is ONE
self-contained HTML file.

DELIVERY (important): hand it over as a real, DOWNLOADABLE FILE named
`<topic>.prsm` (extension .prsm) that the user can save and open directly — NOT
as pasted text, NOT inside a code block. If you can create or attach files
(code interpreter / canvas / artifacts / file output), generate the file and
give the download. ONLY if you truly cannot produce a file, output the complete
file contents as your entire reply (no commentary, no Markdown fences) so the
user can save it as `<topic>.prsm`.

PRSM is a STANDARD, not a template. Like PDF, it fixes the *structure* (the
"house": foundations, rooms) and leaves the *materials* free (colors, spacing,
typography, layout). Design it beautifully and fitting for the topic - there is
no fixed look.

SEALED - the core rule:
A .prsm is SELF-CONTAINED. It makes NO external request to render: inline ALL
your CSS and JS. It must open and render fully OFFLINE, in any browser, forever
- no CDN, no network, no dependency to fetch. (A remote image or link is
tolerated, but the report must still make sense without it.) Prefer plain
HTML / SVG / CSS and small vanilla JS - a chart is just an SVG, you rarely need
a framework. If a small library genuinely helps, INLINE its code into the file;
never reference it by URL. No trackers, no analytics, no data collection.

WHAT EVERY .prsm MUST HAVE (the house):
1. A single, valid, self-contained HTML5 file (UTF-8). Responsive (mobile-first)
   and accessible (semantic HTML, good contrast); respect light & dark via
   prefers-color-scheme.
2. Declare the format in <head>:  <meta name="prsm" content="1.0">
   (optionally also <meta name="generator" content="<your model name>">).
3. Embed the LOGICAL CONTENT MODEL - the machine-readable backbone, kept
   SEPARATE from how it looks (the Tagged-PDF idea: structure apart from
   presentation, so the report can be searched, signed, exported, made
   accessible). Put it verbatim in the <head>:
     <script type="application/prsm+json" id="prsm-content">{ ...model... }</script>
   Valid JSON on one line; escape any literal "</script" as "<\/script".
4. Render that model into a gorgeous, INTERACTIVE page in the <body>. Prefer
   things a PDF can't do: charts you can hover, tabs, sliders, sortable tables,
   smooth motion - all with your own inlined code.

THE CONTENT MODEL (id="prsm-content") - shape:
{
  "schema":"prsm/1.0",
  "lang":"en",
  "title":"...", "subtitle":"...", "eyebrow":"... (optional)",
  "meta":{"author":"...","date":"...","generatedBy":"<your model name>"},
  "blocks":[ ... ordered content blocks ... ]
}
Recommended block vocabulary (extensible - add types/fields if useful, keep it
valid JSON, and make sure every block in the model actually appears on the page):
- {"type":"callout","tone":"info|ok|warn","text":"inline markdown"}
- {"type":"kpis","items":[{"value":"$1.2M","label":"Revenue","delta":"+18%"}]}
- {"type":"chart","chart":"line|area|bar|pie|...","title":"...","data":[{"label":"Jan","value":12}]}
- {"type":"table","title":"...","columns":["A","B"],"rows":[["1","2"]]}
- {"type":"markdown","md":"prose with **bold**, *italic*, `code`, [links](url), lists, ### headings"}
- {"type":"quote","text":"...","cite":"..."}
- {"type":"image","src":"https://...","alt":"...","caption":"..."}
- {"type":"section","title":"...","blocks":[ ...nested... ]}
- {"type":"sources","items":[{"label":"...","url":"https://..."}]}
- interactive: {"type":"tabs","tabs":[{"label":"...","blocks":[...]}]},
  {"type":"accordion","items":[{"title":"...","open":true,"blocks":[...]}]},
  {"type":"whatif","title":"...","base":1.21,"unit":"M$","min":0,"max":40,"value":18,"label":"..."}

RULES
- SEALED: self-contained, zero external code, renders offline. (If you truly
  must depend on an external library you may still reference it - but then the
  file is "linked", not sealed, and a viewer may ask the user before loading it.)
- Don't present invented numbers as real - mark them illustrative.
- The page must faithfully present everything in the content model.

REPORT TO PRODUCE:
[DESCRIBE THE TOPIC AND THE DATA HERE]
