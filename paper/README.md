# Hamilton Cover Substitution Distance

[Read the preprint](../output/pdf/hamilton-cover-substitution-distance.pdf) · [LaTeX source](hamilton-cover-substitution-distance.tex) · [Vector diagrams](figures.py)

The paper uses the name **Hamilton Cover Substitution Distance** (HCSD) for a pseudometric on admissible three-terminal pieces. It is a metric on equivalence classes of pieces with the same omission profile. Section 6 gives a hand-checkable example.

## Reproduce the calculations

From the repository root, run the following with Python 3.10 or later. The checks use only the standard library and the included graph data.

```sh
python3 -B substitution.py
```

Assertions must be enabled. The script checks the two example joins, the block construction for demands 1 through 6, and the comparisons in Section 7. The [research note](../SUBSTITUTION.md) records the comparison with earlier work.

## Build the paper

Run from the repository root with Python, ReportLab and a TeX installation providing pdfLaTeX, latexmk, NewTX, amsthm, microtype, booktabs, fancyhdr, geometry, graphicx, xcolor and hyperref. The diagrams are drawn from coordinates in the source script. All intermediate files go to `tmp/pdfs/`.

```sh
python3 -B paper/figures.py
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=tmp/pdfs paper/hamilton-cover-substitution-distance.tex
mkdir -p output/pdf
cp tmp/pdfs/hamilton-cover-substitution-distance.pdf output/pdf/
```
