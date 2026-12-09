"""Print manual.html to ../GapLens_Manual.pdf with a running header and footer (needs playwright and Chrome)."""
from pathlib import Path
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
font = "font-family:Cambria,serif;font-size:8.5pt;color:#555;width:100%;padding:0 18mm;"
header = f'<div style="{font}display:flex;justify-content:space-between;border-bottom:.5pt solid #bbb;padding-bottom:2mm;"><span>GapLens Manual</span><span>Version 2.1.1</span></div>'
footer = f'<div style="{font}display:flex;justify-content:space-between;"><span>Mahfujur Rahman Joy</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'

with sync_playwright() as pw:
    br = pw.chromium.launch(channel="chrome", headless=True, args=["--allow-file-access-from-files"])
    page = br.new_page()
    page.goto((here / "manual.html").as_uri())
    page.pdf(path=str(here.parent / "GapLens_Manual.pdf"), format="A4", display_header_footer=True,
             header_template=header, footer_template=footer, prefer_css_page_size=True,
             margin={"top": "22mm", "bottom": "20mm", "left": "18mm", "right": "18mm"}, print_background=True)
    br.close()
