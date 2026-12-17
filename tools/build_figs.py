#!/usr/bin/env python3
"""Draw the database schema figures in assets/pages.html from short text specs.

Each figure is written in the page as

    <figure class="sv" data-sv="...spec...">...</figure><!--/sv-->

and this script rewrites everything between the opening tag and <!--/sv--> from the spec,
so a schema only has to be typed once. Run it after adding or changing a spec:

    python3 tools/build_figs.py

Spec format (one item per line):

    title: Customer places orders          heading of the figure
    rel: CUSTOMER ||--o{ ORDER : places    crow's-foot line (ends as in Mermaid: || |o }| }o and || o| |{ o{)
    CUSTOMER: CustomerID*, Name            a table: * = primary key, >TABLE = foreign key to TABLE
    C1, Ana Lee                            sample rows follow their table
    note: text                             caption under the figure

Cell prefixes: ! marks a cell red (a problem), + marks it green (the fix), ~ greys it (NULL, empty).
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / "assets" / "pages.html"

ENDS_L = {"||": ("one", 1), "|o": ("one", 0), "}|": ("many", 1), "}o": ("many", 0)}
ENDS_R = {"||": ("one", 1), "o|": ("one", 0), "|{": ("many", 1), "o{": ("many", 0)}
WORD = {("one", 1): "exactly one", ("one", 0): "zero or one", ("many", 1): "one or many", ("many", 0): "zero or many"}


def end_svg(kind, minimum, side):
    """Symbols for one end of a relationship line. x=0 is the entity edge on the left side."""
    out = []
    if kind == "one":
        out.append('<path d="M6 4 V20"/>')
    else:
        out.append('<path d="M0 4 L13 12 M0 20 L13 12 M0 12 H13"/>')
    if minimum:
        out.append('<path d="M20 4 V20"/>')
    else:
        out.append('<circle cx="22" cy="12" r="4.5" class="sv-o"/>')
    g = "".join(out)
    if side == "r":
        return '<g transform="translate(140 0) scale(-1 1)">' + g + "</g>"
    return g


def rel_html(spec):
    m = re.match(r"\s*(\S+)\s+(\|\||\|o|\}\||\}o)--(\|\||o\||\|\{|o\{)\s+(\S+)\s*(?::\s*(.*))?$", spec)
    if not m:
        raise SystemExit("bad rel: " + spec)
    a, le, re_, b, verb = m.groups()
    lk, rk = ENDS_L[le], ENDS_R[re_]
    svg = ('<svg class="sv-cf" viewBox="0 0 140 24" width="140" height="24" aria-hidden="true">'
           '<path d="M0 12 H140"/>' + end_svg(*lk, "l") + end_svg(*rk, "r") + "</svg>")
    def nm(x, k):
        x = x.lower()
        return (x + "es" if x.endswith(("s", "x", "ch")) else x + "s") if k[0] == "many" else x
    words = f"one {a.lower()}: {WORD[rk]} {nm(b, rk)} · one {b.lower()}: {WORD[lk]} {nm(a, lk)}"
    return (f'<div class="sv-rel"><b>{html.escape(a)}</b><span class="sv-line">'
            + (f'<em>{html.escape(verb)}</em>' if verb else "") + svg
            + f'</span><b>{html.escape(b)}</b><small>{html.escape(words)}</small></div>'), words


def cell(v):
    cls = ""
    if v[:1] in "!+~":
        cls = {"!": "bad", "+": "good", "~": "nil"}[v[0]]
        v = v[1:]
    return f'<td{f" class=\"{cls}\"" if cls else ""}>{html.escape(v.strip())}</td>'


def render(spec):
    title, rels, tables, note = "", [], [], ""
    for raw in spec.strip().split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("title:"):
            title = line[6:].strip()
        elif line.startswith("rel:"):
            rels.append(line[4:].strip())
        elif line.startswith("note:"):
            note = line[5:].strip()
        elif re.match(r"^[A-Z][A-Z0-9_ ]*:", line):
            name, cols = line.split(":", 1)
            tables.append([name.strip(), [c.strip() for c in cols.split(",")], []])
        else:
            tables[-1][2].append([c for c in re.split(r"\s*,\s*", line)])
    parts, label = [], [title + "." if title else ""]
    if title:
        parts.append(f'<div class="sv-k"><span aria-hidden="true"></span>{html.escape(title)}</div>')
    if rels:
        hs = [rel_html(r) for r in rels]
        parts.append('<div class="sv-rels">' + "".join(h for h, _ in hs) + "</div>")
        label += [w + "." for _, w in hs]
    ts = []
    for name, cols, rows in tables:
        th, desc = [], []
        for c in cols:
            pk = "*" in c
            fk = re.search(r">\s*([A-Z][A-Z0-9_]*)", c)
            nm = re.sub(r"[*]|>.*$", "", c).strip()
            badge = ('<i class="pk">PK</i>' if pk else "") + ('<i class="fk">FK</i>' if fk else "")
            cls = " ".join(x for x in ("k" if pk else "", "f" if fk else "") if x)
            th.append(f'<th{f" class=\"{cls}\"" if cls else ""}>{badge}<span>{html.escape(nm)}</span>'
                      + (f'<small>→ {html.escape(fk.group(1))}</small>' if fk else "") + "</th>")
            desc.append(nm + (" (primary key)" if pk and not fk else "") + (" (key, and foreign key to " + fk.group(1).title() + ")" if pk and fk else "")
                        + (" (foreign key to " + fk.group(1).title() + ")" if fk and not pk else ""))
        body = "".join("<tr>" + "".join(cell(v) for v in r) + "</tr>" for r in rows)
        ts.append(f'<div class="sv-t"><div class="sv-n">{html.escape(name)}</div><div class="sv-sc"><table>'
                  f'<thead><tr>{"".join(th)}</tr></thead><tbody>{body}</tbody></table></div></div>')
        label.append(f"Table {name.title()}: " + ", ".join(desc) + (f", with {len(rows)} example rows." if rows else "."))
    parts.append('<div class="sv-ts">' + "".join(ts) + "</div>")
    if note:
        parts.append(f"<figcaption>{html.escape(note)}</figcaption>")
    return " ".join(x for x in label if x), "".join(parts)


def main():
    s = PAGES.read_text()
    n = 0

    def sub(m):
        nonlocal n
        spec = html.unescape(m.group(1))
        label, inner = render(spec)
        n += 1
        return (f'<figure class="sv" data-nolink="1" data-sv="{html.escape(spec, quote=True)}" role="group" '
                f'aria-label="{html.escape(label, quote=True)}">{inner}</figure><!--/sv-->')

    s2 = re.sub(r'<figure class="sv"[^>]*?data-sv="([^"]*)"[^>]*>.*?</figure><!--/sv-->', sub, s, flags=re.S)
    if s2 != s:
        PAGES.write_text(s2)
    print(f"{n} schema figures drawn")


if __name__ == "__main__":
    main()
