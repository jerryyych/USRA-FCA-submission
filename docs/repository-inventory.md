# Repository inventory and migration

The read-only scan found 4,695 tracked files and an empty `tmp/` directory. The root contained the Git metadata directory, this project's README, and the package manual `fcaR.pdf`. The exact original file list, including the generated code, images, configuration files, and dependency assets in the build trees, is available from Git.

```powershell
git ls-tree -r --name-only 112f143a3a041934ebe20ab23c5ff5021b45581f
```

| Original root entry | Files | Contents |
| --- | ---: | --- |
| `codes/` | 108 | Python and R programs, diagnostics, notebooks, HTML exports, Python bytecode, and the earlier MyST project |
| `code_document/` | 11 | Code notes in LaTeX, a PDF, and LaTeX and minted intermediates |
| `ECHO/` | 2 | Empty Lean file and a reference paper |
| `explanation_as_relations_paper/` | 10 | Relations manuscript, PDF, and LaTeX intermediates |
| `FCA_paper/` | 16 | FCA manuscript, bibliography, two figures, PDF, and LaTeX intermediates |
| `lab_log/` | 1 | Research log |
| `paper/` | 13 | Explanatory coherence manuscript, bibliography, PDF, and LaTeX intermediates |
| `Writeup/` | 4,532 | Main MyST source files and generated build tree |
| `tmp/` | 0 | Local scratch directory |
| `README.md`, `fcaR.pdf` | 2 | Project overview and R package manual |

## Executable code and notebooks

| Original path | Input and output | Migrated path |
| --- | --- | --- |
| `codes/fca.py` | Previously attempted to render OH and PH lattices with `concepts` and Graphviz. It now labels the headerless matrices and writes two `.gv` files and two rendered PDFs under `results/figures/fca/generated/`. | `src/python/fca.py` |
| `codes/fca.r` | Reads all six CSVs. Computes formal contexts, concepts, and attribute and extent entropy in memory and prints the two toy contexts’ entropy values. | `src/r/fca.r` |
| `codes/relations.py` | Uses NumPy and inline oxygen/phlogiston propositions and relations. Builds relation objects and defines relation matrix and scoring routines. | `src/python/relations.py` |
| `codes/updated_relations.py` | Uses NumPy and an inline explanation and contradiction example. Prints power-set relations to the console. | `src/python/updated_relations.py` |
| `codes/test_fca.r` | Uses an inline 2 × 2 context to exercise `FormalContext$new()` and prints the result. | `tests/r/test_fca.r` |
| `codes/test_lattice.r` | Uses an inline 3 × 2 context. Prints concepts, extents, ordering, and direct covers. | `tests/r/test_lattice.r` |
| `ECHO/ECHO.lean` | Zero-byte Lean placeholder. | `src/lean/ECHO.lean` |
| `Writeup/fca.ipynb` | Reads OH/PH and guilty/innocent CSVs. Displays four lattice plots, entropy tables, and supporting analysis. Same-folder `myst.yml` and `reference.bib` drive the MyST export. | `docs/writeup/fca.ipynb` |
| `codes/FCA_writeup/fca.ipynb` | Earlier version of the FCA writeup with its own `myst.yml`, `reference.bib`, and saved outputs. The recorded output includes an error from the old Downloads path. | `docs/writeup-early/fca.ipynb` |
| `codes/slide_practice.ipynb` | Python practice cell and an R example that reads OH/PH and constructs the contexts. The R cell now runs through `Rscript` within the Python notebook. | `notebooks/slide_practice.ipynb` |

The Python relation programs and R diagnostics use inline inputs and have no file outputs. The code documentation embeds Python excerpts and has no source-file include. The repository contains no producer for the six CSVs.

## Data inputs

The scan found no standalone research datasets in the original repository. The analysis paths pointed to Downloads. All six named CSVs were present in the current Windows profile’s Downloads folder, and byte-for-byte copies are now in `data/raw/`. All are headerless binary incidence matrices. The OH and PH copies also match the matrices printed in the FCA manuscript.

| File in `data/raw/` | Dimensions | Consumers |
| --- | --- | --- |
| `FCA_OH.csv` | 8 × 6 | R analysis, Python lattice rendering, both FCA writeups, slide practice |
| `FCA_PH.csv` | 8 × 6 | R analysis, Python lattice rendering, both FCA writeups, slide practice |
| `FCA_guilty.csv` | 25 × 8 | R analysis and both FCA writeups |
| `FCA_innocent.csv` | 26 × 9 | R analysis and both FCA writeups |
| `FCA_toy_good.csv` | 10 × 1 | R analysis |
| `FCA_toy_bad.csv` | 10 × 10 | R analysis |

The current analysis holds derived contexts and metrics in memory or notebook outputs. The layout reserves `data/processed/` for future file-based derived data.

## Figures, manuscripts, exports, and notes

| Original file or group | Dependency or provenance | Migrated location |
| --- | --- | --- |
| `FCA_paper/figures/OH_Lattice.pdf`, `PH_Lattice.pdf` | Included by the FCA manuscript, as confirmed by its LaTeX build recorder. Both PDFs carry Samsung Electronics producer metadata. No verified script writes these exact PDFs. | `results/figures/fca/` |
| Four saved PNGs in `Writeup/_build/site/public/` | Byte matches between the PNGs and outputs of the plot cells in `Writeup/fca.ipynb`. Cell 5 produces `1c3bb3bc06606908676edddd9a09a962.png` and `5891609e033bf42de41c6830208eb230.png`. Cell 16 produces `204adb0f82c7472f4f33fa98b7dc235c.png` and `61a43e3300307eda3a3fd00c0037cdfe.png`. | `archive/builds/myst/writeup/site/public/` |
| `FCA_paper/FCA_paper.tex`, `reference.bib`, `FCA_paper.pdf` | LaTeX source reads its local bibliography and the two retained lattice PDFs. | `docs/manuscripts/fca/`, PDF in `results/reports/fca/` |
| `paper/article.tex`, `reference.bib`, `article.pdf` | LaTeX source reads its local bibliography. | `docs/manuscripts/explanatory-coherence/`, PDF in `results/reports/explanatory-coherence/` |
| `explanation_as_relations_paper/paper.tex`, `paper.pdf` | LaTeX source and its generated PDF. | `docs/manuscripts/relations/`, PDF in `results/reports/relations/` |
| `code_document/document.tex`, `document.pdf` | LaTeX notes with inline code listings and their generated PDF. | `docs/code/`, PDF in `results/reports/code/` |
| `Writeup/_build/exports/fca.pdf`, `codes/FCA_writeup/_build/exports/fca.pdf` | PDFs exported by each version’s MyST project. Both projects keep their `myst.yml` and `reference.bib` next to the notebook. | `results/reports/writeup/`, `results/reports/writeup-early/` |
| `codes/fca.html`, `codes/fca.slides.html` | Jupyter-style HTML and Reveal.js exports. Embedded plots match outputs shared by both saved FCA notebooks. The exact revision exported could not be established. | `results/reports/notebook/`, `results/slides/` |
| `codes/slide_practice.slides.html` | Likely an earlier export of the slide-practice notebook based on the filename and title. Its embedded image is absent from the current notebook’s saved outputs. | `results/slides/` |
| `lab_log/log.txt` | Dated project research notes. | `docs/notes/lab_log.txt` |
| `fcaR.pdf`, `ECHO/thagard_explanatory_coherence.pdf` | External reference PDFs for the `fcaR` package and Thagard’s explanatory coherence paper. | `docs/references/` |

The MyST build trees also contain site JSON, an exported notebook, templates, bundled JavaScript and dependencies, temporary TeX/PDF files and images, and logs. The main build has 4,529 files and the earlier build has 91. The migration archives both builds under `archive/builds/myst/` and places the two final exports under `results/reports/`. LaTeX intermediates, minted cache files, and Python bytecode go under `archive/builds/latex/` and `archive/builds/python/`. These historical files retain the metadata and embedded paths recorded at build time.

## Proposed layout

```text
data/
  raw/                 Original FCA incidence matrices
  processed/           Reserved for future derived datasets
src/
  python/
  r/
  lean/
tests/r/               FCA package and lattice diagnostics
notebooks/             Slide-practice notebook
docs/
  manuscripts/
  writeup/
  writeup-early/
  code/
  notes/
  references/
results/
  figures/fca/
  reports/
  slides/
archive/builds/        Historical build artifacts
```

`python reorganize.py` prints the exact source-to-destination map. After `--apply`, the old project directories disappear when empty. The migration uses same-filesystem renames, and `--rollback` reverses the original file locations.
