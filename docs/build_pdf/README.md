# Building the manual

`docs/MANUAL.md` and `docs/GapLens_Manual.pdf` are generated. The master files are the chapters in `docs/manual/`:
`A00`-`A11` are Part I (using GapLens) and `B00`-`B16` are Part II (methods reference).

1. After editing a chapter, assemble the manual (the test `tests/test_docs_sync.py` fails if it is out of date):

   ```
   python docs/build_pdf/assemble.py
   ```

2. Build the PDF. Equations are rendered with KaTeX; the page is printed to PDF by headless Chrome. The text is set in Cambria, which Windows provides.

   ```
   pip install markdown playwright
   cd docs/build_pdf
   npm install katex
   python build.py ../MANUAL.md manual.html "GapLens Manual"
   python make_pdf.py
   ```

`manual.html`, `math_in.json`, `math_out.json` and `node_modules/` are build products and are not committed.
