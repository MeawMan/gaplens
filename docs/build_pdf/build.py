import re, sys, json, subprocess, pathlib, html
import markdown

src, out_html, title = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
here = pathlib.Path(__file__).parent
text = src.read_text(encoding="utf-8")

# ---- protect code, then math
store = []
def stash(kind, body):
    store.append((kind, body)); return f"\x00{len(store)-1}\x00"

text = re.sub(r"```.*?```", lambda m: stash("code", m.group(0)), text, flags=re.S)
text = re.sub(r"`[^`\n]+`", lambda m: stash("code", m.group(0)), text)
text = re.sub(r"\$\$(.+?)\$\$", lambda m: stash("disp", m.group(1)), text, flags=re.S)
text = re.sub(r"(?<![\\$])\$([^$\n]+?)\$", lambda m: stash("inl", m.group(1)), text)

math = [(k, b) for k, b in store if k in ("disp", "inl")]
(here / "math_in.json").write_text(json.dumps(math), encoding="utf-8")
subprocess.run(["node", str(here / "render.js")], check=True, cwd=here)
rendered = json.loads((here / "math_out.json").read_text(encoding="utf-8"))
ri = iter(rendered)

def restore(s):
    def rep(m):
        k, b = store[int(m.group(1))]
        if k == "code":
            return b
        r = next_math[int(m.group(1))]
        return r
    return re.sub(r"\x00(\d+)\x00", rep, s)

next_math = {}
for i, (k, b) in enumerate(store):
    if k in ("disp", "inl"):
        next_math[i] = next(ri)
        if k == "disp":
            next_math[i] = f'<div class="disp">{next_math[i]}</div>'

# code placeholders back to markdown source before conversion; math as raw html markers
def to_md(s):
    def rep(m):
        k, b = store[int(m.group(1))]
        return b if k == "code" else f"\x01{m.group(1)}\x01"
    return re.sub(r"\x00(\d+)\x00", rep, s)

def slug(h, sep="-"):
    h = re.sub(r"<[^>]+>", "", h).lower()
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")

md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                       extension_configs={"toc": {"slugify": lambda v, s: slug(v), "toc_depth": "1-3"}})
body = md.convert(to_md(text))
body = re.sub(r"\x01(\d+)\x01", lambda m: next_math[int(m.group(1))], body)
toc = md.toc

css = (here / "node_modules/katex/dist/katex.min.css").read_text(encoding="utf-8")
css = css.replace("url(fonts/", "url(" + (here / "node_modules/katex/dist/fonts").as_uri() + "/")
page = f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{css}</style>
<style>
@page {{ size: A4; margin: 20mm 18mm 20mm 18mm; }}
body {{ font: 11pt/1.5 Cambria, 'Cambria Math', Georgia, serif; color:#1a1a1a; max-width: 100%; }}
h1 {{ font-size: 26pt; border-bottom: 2px solid #2a6f97; padding-bottom: 6px; break-before: page; margin-top: 0; }}
h1 + h2 {{ break-before: auto; }}
h1, h2, h3, h4 {{ font-family: Cambria, Georgia, serif; }}
h2 {{ font-size: 17pt; margin-top: 1.6em; border-bottom: 1px solid #bbb; padding-bottom: 3px; break-before: page; }}
h1 + p + h2, h2.nobreak {{ break-before: auto; }}
h3 {{ font-size: 12.5pt; margin-top: 1.4em; color:#1b4965; break-after: avoid; }}
h4 {{ font-size: 11pt; break-after: avoid; }}
code {{ font: 9.2pt Consolas, 'Courier New', monospace; background:#f1f3f5; padding: 0 3px; border-radius:3px; }}
pre {{ background:#f1f3f5; padding:8px; border-radius:4px; overflow: visible; white-space: pre-wrap; word-break: break-word; font-size:9pt; break-inside: avoid; }}
table {{ border-collapse: collapse; margin: .8em 0; font-size: 9.6pt; width: 100%; }}
tr {{ break-inside: avoid; }}
th, td {{ border: 1px solid #c5c9cc; padding: 3px 6px; vertical-align: top; }}
th {{ background:#e8eef3; }}
img {{ max-width: 100%; max-height: 225mm; width: auto; height: auto; display: block; margin: .6em auto 0; border: 1px solid #d5d9dd; }}
img {{ break-after: avoid; }}
p.cap {{ display: block; text-align: center; font-size: 9.5pt; color: #444; margin: .3em 2em 1em; }}
blockquote {{ border-left: 3px solid #2a6f97; margin-left:0; padding-left: 10px; color:#333; background:#f6f9fb; }}
.disp {{ margin: .5em 0; overflow-x: hidden; break-inside: avoid; }}
.katex-display {{ margin: .4em 0; }}
a {{ color:#1b4965; text-decoration: none; }}
.cover {{ text-align:center; margin: 70mm 0 0; break-after: page; }}
.cover h1 {{ border:0; font-size: 30pt; }}
.toc ul {{ list-style: none; padding-left: 1.2em; }}
.toc > ul {{ padding-left: 0; }}
</style></head><body>
<div class="cover"><h1>{html.escape(title)}</h1><p>Hydroclimate gap diagnosis, comparison and filling</p><p>Version 2.1.1</p><p style="margin-top:30mm">Mahfujur Rahman Joy</p></div>
<div class="toc"><h2 class="nobreak" style="break-before:auto">Contents</h2>{toc}</div>
{body}</body></html>"""
page = re.sub(r'<p>(<em>(?:(?!</em>).)*</em>)</p>', lambda m: '<p class="cap">' + m.group(1) + '</p>', page, flags=re.S)
img_root = (here.parent / "img").as_uri() + "/"
page = page.replace('src="img/', 'src="' + img_root)
out_html.write_text(page, encoding="utf-8")
