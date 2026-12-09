"""Build the harness-registry comparison page from registry.json.

Usage:
    python build_registry_page.py              # build registry.html
    python build_registry_page.py --check     # build + self-grade, exit 1 on fail

Design contract (estate DESIGN-EXCELLENCE doctrine):
- self-contained styled HTML; obsidian/emerald/cyan/amber tokens; restraint;
  semantic landmarks; focus-visible; reduced-motion; no script, no external
  fetch; numbers from registry.json only, never hand-typed.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REG = ROOT / "registry.json"
OUT = ROOT / "registry.html"

TOKENS = ":root{--bg:#0A0A0B;--panel:#121214;--ink:#E7E7EA;--mut:#9A9AA3;"\
         "--em:#10B981;--cy:#06B6D4;--am:#F59E0B;--bd:#26262B}"

CSS = f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:var(--bg);color:var(--ink);font:16px/1.55 ui-sans-serif,system-ui,sans-serif}}
main,header,footer{{max-width:1080px;margin-inline:auto;padding-inline:1.25rem}}
main{{padding-block:2rem 3rem}}
header{{border-bottom:1px solid var(--bd);padding-block:1.75rem;margin-bottom:2rem}}
h1{{font-size:1.6rem;letter-spacing:-.02em}}
h1 small{{color:var(--mut);font-weight:400;font-size:.95rem}}
h2{{font-size:1.15rem;margin:2.25rem 0 .9rem;letter-spacing:-.01em}}
p.lede{{color:var(--mut);max-width:62ch;margin-top:.5rem}}
table{{width:100%;border-collapse:collapse;margin-top:.75rem;font-size:.93rem}}
caption{{text-align:left;color:var(--mut);font-size:.85rem;padding:.4rem 0}}
th,td{{overflow-wrap:anywhere;text-align:left;padding:.62rem .7rem;border-bottom:1px solid var(--bd);vertical-align:top}}
thead th{{color:var(--mut);font-weight:600;font-size:.8rem;text-transform:uppercase;letter-spacing:.06em}}
td time{{font-variant-numeric:tabular-nums;white-space:nowrap}}
.pill{{display:inline-block;padding:.1rem .5rem;border-radius:99px;font-size:.78rem;border:1px solid var(--bd)}}
.live{{color:var(--em);border-color:var(--em)}}
.pend{{color:var(--am);border-color:var(--am)}}
a{{color:var(--cy)}}
footer{{border-top:1px solid var(--bd);margin-top:2.5rem;padding-top:1.25rem;color:var(--mut);font-size:.85rem}}
code{{background:var(--panel);padding:.08rem .3rem;border-radius:.3rem;font-size:.85em}}
.field-label{{display:none}}
tbody th{{font-weight:600}}
@media (max-width:52rem){{
  main,header,footer{{padding-inline:1rem}}
  header{{margin-bottom:0}}
  h1 small{{display:block;margin-top:.15rem;letter-spacing:normal}}
  main{{padding-block:1.5rem}}
  section:first-child h2{{margin-top:0}}
  table,caption,tbody,tr,tbody th,td{{display:block}}
  caption{{padding:0 0 .8rem}}
  thead{{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}
  tbody tr{{margin-bottom:1rem;padding:1rem;border:1px solid var(--bd);border-radius:.65rem;background:var(--panel)}}
  tbody th,td{{padding:0;border:0;overflow-wrap:anywhere}}
  tbody th{{margin-bottom:.6rem;font-size:1.05rem}}
  td{{display:grid;grid-template-columns:minmax(5.5rem,25%) minmax(0,1fr);gap:.8rem;padding:.5rem 0;border-top:1px solid var(--bd)}}
  td:last-child{{padding-bottom:0}}
  .field-label{{display:block;color:var(--mut);font-size:.8rem;font-weight:600}}
  .pill{{border:0;border-left:2px solid;border-radius:0;padding:0 .5rem;font-size:inherit}}
}}
@media (prefers-reduced-motion: no-preference){{a{{transition:color .15s}}}}
:focus-visible{{outline:2px solid var(--cy);outline-offset:2px}}
"""


def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def comparison(caption: str, columns: tuple[str, ...], rows: list[list[str]]) -> str:
    """Render one set of trusted cell markup for wide and narrow layouts."""
    headers = "".join(f'<th scope="col" role="columnheader">{esc(label)}</th>' for label in columns)
    body = []
    for row in rows:
        cells = [f'<th scope="row" role="rowheader">{row[0]}</th>']
        for label, value in zip(columns[1:], row[1:], strict=True):
            cells.append(
                f'<td role="cell"><span class="field-label" aria-hidden="true">{esc(label)}</span>'
                f'<span>{value}</span></td>'
            )
        body.append('<tr role="row">' + "".join(cells) + '</tr>')
    return (
        f'<table role="table"><caption>{esc(caption)}</caption>'
        f'<thead role="rowgroup"><tr role="row">{headers}</tr></thead>'
        f'<tbody role="rowgroup">{"".join(body)}</tbody></table>'
    )


def build() -> str:
    reg = json.loads(REG.read_text(encoding="utf-8"))
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    packages = [
        [
            f'<a href="https://github.com/{esc(p["repo"].split(" ")[0])}">{esc(p["name"])}</a>',
            esc(p["role"]), f'<code>{esc(p["version_source"])}</code>',
            f'<code>{esc(p["verify"])}</code>', esc(p["decision"]),
        ]
        for p in reg["packages"]
    ]
    clis = []
    for c in reg["cli_index"]:
        status = "live" if c["measured_diff"].startswith("LIVE") else "pend"
        clis.append([
            esc(c["cli"]), esc(c["native"]), esc(", ".join(c["oss_overlays"])),
            f'<time datetime="{esc(c["last_checked"])}">{esc(c["last_checked"])}</time>',
            f'<span class="pill {status}">{esc(c["measured_diff"])}</span>', esc(c["decision"]),
        ])
    package_table = comparison(
        "Package family: versions read from each repo's schema, never duplicated here.",
        ("Package", "Role", "Version source", "Verify gate", "Feeds"), packages,
    )
    cli_table = comparison(
        "Native mechanisms + OSS overlays in the wild; measured diff only where battery rows exist.",
        ("CLI", "Native harness", "OSS overlays", "Last checked", "Measured diff", "Feeds"), clis,
    )
    n_pkg, n_cli = len(reg["packages"]), len(reg["cli_index"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Cross-CLI harness registry: OmS package family + per-CLI native harness mechanisms and OSS overlays, with the measured diff.">
<title>Harness Registry · ours + theirs, measured</title>
<style>{TOKENS}{CSS}</style>
</head>
<body>
<header>
<h1>Harness Registry <small>ours + theirs, measured</small></h1>
<p class="lede">Vendors compare models; this compares <strong>harnesses</strong>.
{n_pkg} packages, {n_cli} CLIs indexed. Every entry feeds a decision -
30 days with none and it's flagged for deletion.</p>
</header>
<main role="main">
<section aria-labelledby="sec-ours">
<h2 id="sec-ours">Ours · the OmS package family</h2>
{package_table}
</section>
<section aria-labelledby="sec-theirs">
<h2 id="sec-theirs">Theirs · per-CLI harness surfaces</h2>
{cli_table}
</section>
</main>
<footer role="contentinfo">
<time datetime="{stamp}">generated {stamp}</time> · deterministic render of
<code>registry.json</code> · regenerate <code>python build_registry_page.py</code>
· rule: measured or deleted</footer>
</body>
</html>"""


def selfcheck(html: str) -> list[str]:
    errs = []
    def need(pat: str, why: str):
        if not re.search(pat, html):
            errs.append(why)
    need(r"<!DOCTYPE html>", "doctype")
    need(r'<html lang="en"', "lang attribute")
    need(r'name="viewport"', "viewport")
    need(r'<meta name="description"', "meta description")
    need(r'<main role="main"', "main landmark")
    need(r"<time datetime=", "machine timestamp")
    need(r'id="sec-ours"', "ours section")
    need(r'id="sec-theirs"', "theirs section")
    need(r"<caption>", "table captions")
    need(r"<th scope=\"col\"", "column scope headers")
    need(r"--em:#10B981", "token emerald present")
    need(r'href="https?://', "package links resolve to github")
    need(r"registry\.json", "provenance named")
    if "<script" in html:
        errs.append("no script allowed (self-contained)")
    if re.search(r"https?://(?!github\.com)", html):
        errs.append("no external fetches beyond github.com links")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    out = build()
    OUT.write_text(out, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(out)} bytes)")
    if args.check:
        errs = selfcheck(out)
        if errs:
            print("self-check FAIL:")
            for e in errs:
                print(f"  - {e}")
            return 1
        print("self-check OK: doctype, lang, viewport, description, landmarks, "
              "captions, scope, tokens, timestamps, provenance, self-contained")
    return 0


if __name__ == "__main__":
    sys.exit(main())