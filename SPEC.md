# PRSM — the report standard (`prsm/1.0`)

PRSM is an open format for **self-contained, interactive documents** — “the PDF
of the AI era”. A `.prsm` file is one self-contained HTML file that opens in any
browser and, in **PrismaView** (the reference viewer), as a first-class report.

> PRSM is the **file format**; PrismaView is **a viewer** for it. They’re
> separate on purpose — anyone can write or read `.prsm`.

## Design principles (and where they come from)

1. **Structure separate from presentation.** Like *Tagged PDF*, a `.prsm`
   carries a machine-readable **logical content model** kept apart from how the
   document looks. That model is what makes the file a *format* (searchable,
   signable, exportable, accessible) rather than just a web page.
   (cf. [W3C G140](https://www.w3.org/TR/WCAG20-TECHS/G140.html),
   [separation of content and presentation](https://en.wikipedia.org/wiki/Separation_of_content_and_presentation))
2. **A standard, not a template.** PRSM fixes the *structure* (the “house”:
   foundations, rooms) and leaves the *materials* free — colors, spacing,
   typography, layout, components. Like PDF, it never dictates margins or palette.
3. **One self-contained file.** Everything inline (or from the standard library
   set), so a report travels as a single artifact.
   (cf. single-file HTML: [Quarto `embed-resources`](https://github.com/quarto-dev/quarto-cli/discussions/2666))
4. **Versioned & extensible.** `prsm/1.0` today; the block vocabulary and
   library set can grow without breaking older files.

## Sealed — the core rule

A conformant `.prsm` is **sealed**: it makes **no external request to render**.
All CSS and JS are **inlined**, so the file opens and renders **fully offline,
in any browser, forever** — no CDN, no network, no dependency to fetch. A remote
image or link is tolerated, but the report must still make sense without it.

This is what makes PRSM “the PDF of the AI era”: like a PDF embeds its fonts, a
`.prsm` carries everything it needs. It’s also why the standard **does not name
any library** — a format must outlive today’s JS ecosystem. Authors prefer plain
HTML/SVG/CSS and small vanilla JS (a chart is just an SVG); if a library truly
helps, its code is **inlined**, never linked by URL.

> A file that *does* link an external resource is **“linked”, not sealed**. It
> may still open, but offline rendering isn’t guaranteed — and a viewer should
> ask the user before fetching anything remote (see *Compatibility*).

## What every `.prsm` MUST have (the house)

- A single, valid, **self-contained HTML5** file (UTF-8); **sealed** (see above);
  no trackers, no analytics, no data collection.
- **Responsive** (mobile-first) and **accessible**; respects light/dark via
  `prefers-color-scheme`.
- The **format marker** in `<head>`: `<meta name="prsm" content="1.0">`.
- The **logical content model**, embedded verbatim in `<head>`:
  ```html
  <script type="application/prsm+json" id="prsm-content">{ …model… }</script>
  ```
  Valid JSON on one line; escape any literal `</script` as `<\/script`.
- A **faithful, interactive rendering** of that model in `<body>` — the visible
  design is the file’s own HTML/CSS/JS.

## Free (the materials)

Layout, color palette, typography, spacing, components, motion, chart styling —
the author’s (or AI’s) choice. There is no fixed look.

## The content model (`id="prsm-content"`)

```json
{
  "schema": "prsm/1.0",
  "lang": "en",
  "title": "…", "subtitle": "…", "eyebrow": "… (optional)",
  "meta": { "author": "…", "date": "…", "generatedBy": "<producer>" },
  "blocks": [ … ordered blocks … ]
}
```

Recommended block vocabulary (**extensible** — add types/fields if useful):
`callout`, `kpis`, `chart` (`{label,value}`, numeric), `table`, `markdown`,
`quote`, `image`, `section` (nestable), `sources`, and interactive `tabs`,
`accordion`, `whatif`. Every block in the model should actually appear on the
page.

## Libraries: not part of the standard

PRSM **does not enumerate libraries** — that would chain the format to today’s
ecosystem. The contract is *self-containment*, not a toolset. Use whatever you
like to author the file, then **inline it**. Most reports need none: HTML, SVG
and CSS go a very long way.

## Producing a `.prsm`

Tell any AI to produce one with the universal prompt/skill (generated, kept in
sync): **`site/prismaview-report-prompt.txt`** / **`prismaview-report-skill.md`**
(`python3 scripts/make_site_prompt.py`). The AI returns a complete `.prsm` in one
shot — no builder.

Validate structure with `python3 report-format/validate_prsm.py file.prsm`
(checks the marker + content model; presentation is intentionally free).

## Signing (optional)

A `.prsm` can be cryptographically **signed**, so anyone can verify it hasn't
been tampered with.

- **Algorithm:** Ed25519.
- **What's signed:** the *canonical* document — the whole file with the
  signature element removed. Any change to the content (model or presentation)
  invalidates the signature.
- **Where it lives:** one element in `<head>`:
  ```html
  <script type="application/prsm-signature+json" id="prsm-signature">
  {"alg":"ed25519","author":"…","publicKey":"<base64>","signature":"<base64>","signedAt":"<ISO-8601>","contentHash":"<sha256-hex>"}
  </script>
  ```
- **Canonicalization:** remove the `prsm-signature` element from the HTML; the
  remaining UTF-8 bytes are the signed message. `publicKey` (32 B) and
  `signature` (64 B) are raw Ed25519 values, base64. `contentHash` is the
  SHA-256 (hex) of the canonical bytes (informational).
- **Verify:** extract the block, recompute the canonical bytes, check the Ed25519
  signature against the embedded `publicKey`. Valid ⇒ the file is byte-identical
  to when it was signed.

**Trust model:** this proves **integrity** and that the holder of a key signed
it; the **identity is self-asserted** (no CA). Compare the key fingerprint
(SHA-256 of the public key) out-of-band to confirm *who*. Signing happens
on-device (e.g. in PrismaView); the private key never leaves the device.

Reference verifier: [`tools/verify_prsm.py`](tools/verify_prsm.py).

## Compatibility

- **Any browser**: opens a sealed file directly (self-contained HTML, offline).
- **PrismaView**: opens it as a report, renders its own design, and uses the
  content model for report features (identity, search, signing, export).
- **Linked files / external resources**: a sealed file needs nothing. If a file
  *does* reference a remote resource (a library, a remote image), a viewer must
  not load it silently: PrismaView keeps the offline/privacy default and **asks
  the user first** — *“this file needs an external resource to display fully;
  load it?”* (load once / always for this file / cancel). The same consent
  applies to `.html` and `.jsx` artifacts.
- **Legacy** files (`prismaview-report/1.0`, `id="pv-content"`) remain valid.
