#!/usr/bin/env python3
"""Valida un report PRSM o il suo modello-contenuto contro lo standard prsm/1.0.

Uso:  python3 report-format/validate_prsm.py file.prsm|file.html|file.json

PRSM è uno STANDARD, non un template: la presentazione (HTML/CSS/JS visibile) è
libera. Questo validatore controlla la STRUTTURA obbligatoria — il marker di
formato e il modello-contenuto logico (separato dalla presentazione, come in
Tagged PDF) — ed è volutamente permissivo sui tipi di blocco (il vocabolario è
estensibile). Esce 0 se valido, 1 con l'elenco dei problemi.
"""
import json, sys, re, pathlib

# Vocabolario raccomandato (estensibile): tipi noti -> campi richiesti.
KNOWN = {
    "kpis":      {"items"}, "kpiRow": {"items"},          # kpiRow = legacy
    "chart":     {"chart", "data"},
    "table":     {"columns", "rows"},
    "callout":   {"text"}, "quote": {"text"},
    "image":     {"src"},
    "markdown":  set(), "prose": set(), "paragraph": set(),
    "heading":   set(),
    "section":   {"blocks"},
    "sources":   {"items"},
    "tabs":      {"tabs"}, "accordion": {"items"}, "whatif": {"base"},
    "list":      set(),
}
CHARTS = {"line", "area", "bar", "pie", "scatter", "radar", "donut"}
SCHEMAS = {"prsm/1.0", "prismaview-report/1.0"}  # 2° = legacy, accettato

def _is_number(x) -> bool:
    if isinstance(x, bool): return False
    if isinstance(x, (int, float)): return True
    if isinstance(x, str):
        try: float(x); return True
        except ValueError: return False
    return False

def extract_model(path: pathlib.Path, errs: list) -> dict | None:
    raw = path.read_text()
    is_html = path.suffix in (".prsm", ".html", ".htm") or "<html" in raw[:400].lower()
    if not is_html:
        return json.loads(raw)
    # marker di formato (warning, non errore fatale, per retro-compatibilità)
    if not re.search(r'<meta\s+name=["\']prsm["\']', raw, re.I) and \
       "PrismaView Report" not in raw:
        errs.append("avviso: manca il marker di formato <meta name=\"prsm\" content=\"1.0\">")
    # SEALED: nessuna richiesta esterna per renderizzare. Le risorse di codice
    # remote (script/stylesheet via http(s)) rendono il file "linked", non
    # sealed -> avviso (le immagini remote sono tollerate).
    ext_js = re.findall(r'<script[^>]+src=["\']https?://([^"\']+)', raw, re.I)
    ext_css = re.findall(r'<link[^>]+href=["\']https?://([^"\']+)["\'][^>]*rel=["\']stylesheet|'
                         r'<link[^>]+rel=["\']stylesheet["\'][^>]*href=["\']https?://([^"\']+)', raw, re.I)
    ext = [u for u in ext_js] + [a or b for a, b in (ext_css or [])]
    for u in ext[:5]:
        errs.append(f"avviso: non sealed — risorsa di codice esterna ({u}); inlinala per renderizzare offline")
    m = re.search(r'id=["\'](?:prsm-content|pv-content)["\'][^>]*>(.*?)</script>', raw, re.S)
    if not m:
        errs.append("manca lo <script id=\"prsm-content\"> col modello-contenuto")
        return None
    try:
        return json.loads(m.group(1).replace("<\\/script", "</script"))
    except json.JSONDecodeError as e:
        errs.append(f"modello-contenuto non è JSON valido: {e}")
        return None

def check_block(b, path, errs):
    if not isinstance(b, dict) or "type" not in b:
        errs.append(f"{path}: blocco senza 'type'"); return
    t = b["type"]
    if t in KNOWN:
        for req in KNOWN[t]:
            if req not in b: errs.append(f"{path} ({t}): manca '{req}'")
    # tipo sconosciuto = ammesso (vocabolario estensibile), nessun errore.
    if t == "chart":
        if b.get("chart") not in CHARTS:
            errs.append(f"{path}: chart '{b.get('chart')}' non standard (consigliati {sorted(CHARTS)})")
        data = b.get("data")
        if not isinstance(data, list) or not data:
            errs.append(f"{path} (chart): 'data' deve essere una lista non vuota di {{label, value}}")
        else:
            for j, d in enumerate(data):
                if not isinstance(d, dict): errs.append(f"{path}.data[{j}]: atteso {{label, value}}"); continue
                if "label" not in d: errs.append(f"{path}.data[{j}]: manca 'label'")
                if "value" not in d: errs.append(f"{path}.data[{j}]: manca 'value'")
                elif not _is_number(d["value"]): errs.append(f"{path}.data[{j}]: 'value' non numerico ({d['value']!r})")
    for key in ("blocks",):
        if isinstance(b.get(key), list):
            for i, c in enumerate(b[key]): check_block(c, f"{path}.{key}[{i}]", errs)
    if t == "tabs":
        for i, tab in enumerate(b.get("tabs", [])):
            for j, c in enumerate(tab.get("blocks", [])): check_block(c, f"{path}.tabs[{i}].blocks[{j}]", errs)
    if t == "accordion":
        for i, it in enumerate(b.get("items", [])):
            for j, c in enumerate(it.get("blocks", [])): check_block(c, f"{path}.items[{i}].blocks[{j}]", errs)

def validate(model: dict):
    errs = []
    if model is None: return ["impossibile estrarre il modello-contenuto"]
    sch = model.get("schema")
    if sch not in SCHEMAS:
        errs.append(f"'schema' assente o non riconosciuto (atteso 'prsm/1.0'); trovato {sch!r}")
    if not model.get("title"): errs.append("manca 'title'")
    blocks = model.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        errs.append("'blocks' deve essere una lista non vuota")
    else:
        for i, b in enumerate(blocks): check_block(b, f"blocks[{i}]", errs)
    return errs

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    errs = []
    model = None
    try:
        model = extract_model(pathlib.Path(sys.argv[1]), errs)
    except Exception as e:
        errs.append(str(e))
    errs += validate(model) if model is not None or not errs else []
    # separa avvisi da errori veri
    warns = [e for e in errs if e.startswith("avviso")]
    hard = [e for e in errs if not e.startswith("avviso")]
    for w in warns: print("⚠ ", w)
    if hard:
        print("NON VALIDO:"); [print("  -", e) for e in hard]; sys.exit(1)
    print("valido ✓ (prsm/1.0)")

if __name__ == "__main__":
    main()
