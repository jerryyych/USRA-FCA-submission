# Formal Concept Analysis and Explanatory Coherence

Zhihao Chen’s Fall 2025 NSERC USRA project. See the [repository inventory](docs/repository-inventory.md) for the original tree, data sources, and figure and report dependencies.

## Directory migration

Run these commands from the repository root. The first command is read-only. The second applies the listed moves.

```powershell
python reorganize.py
python reorganize.py --apply
```

The migration checks both paths for every move before starting. It stops on collisions, missing files, and linked path components. Repeating a completed migration is safe. To return the files to their original locations, use `python reorganize.py --preview-rollback` and then `python reorganize.py --rollback`. The data copies and path edits work in both layouts.

## Analysis and builds

The commands below use the migrated paths. The inventory also lists their original locations.

| Task | Command from the repository root | Requirements |
| --- | --- | --- |
| Compute FCA concepts and entropy | `Rscript src/r/fca.r` | R, `fcaR`, `hasseDiagram` |
| Run the FCA diagnostics | `Rscript tests/r/test_fca.r` and `Rscript tests/r/test_lattice.r` | R, `fcaR` |
| Render oxygen and phlogiston concept lattices | `python src/python/fca.py` | Python `concepts` and Graphviz `dot` on PATH |
| Build the main FCA manuscript | `latexmk -cd -pdf docs/manuscripts/fca/FCA_paper.tex` | LaTeX and Biber |
| Build the main MyST writeup | Run `myst build --pdf` in `docs/writeup/` | MyST and a LaTeX distribution |

### Regression checks

These commands use the current checkout layout (`codes/`); `reorganize.py` does not move `codes/fca_metrics.r` or `codes/test_relations.py` yet. Each R check prints `PASS` and exits non-zero on failure.

```powershell
Rscript codes/test_fca.r       # loader (BOM, dimensions, binary values), entropies and bound, concept counts, coverage, density
Rscript codes/test_lattice.r   # concept extents, top/bottom, cover edges, height
python -m unittest codes/test_relations.py   # relation targets, matrix printing, joint-explanation scoring, signed printer
```

`Rscript codes/fca.r` prints one metrics table for all six contexts (with the Peyer shared-evidence scopes) and notes any concept count where `fcaR` disagrees with the independent enumeration in `codes/fca_metrics.r`.

Open either FCA writeup notebook with the R kernel. Start the notebook from its own directory or the repository root so it can locate `data/raw/`. The slide-practice notebook uses a Python kernel and calls `Rscript` for its R cell.

Python stores new figures and their Graphviz source in `results/figures/fca/generated/`. The manuscript uses the historical PDFs in the parent directory. The retained MyST, notebook, and manuscript exports in `results/` are snapshots. New MyST and LaTeX builds write their own local build outputs.

## Submission package

This package holds the project's public files: analysis code, regression
checks, notebooks, input and derived data, manuscripts and their PDFs, the
results baseline, and the project notes. It leaves out the Git history, LaTeX
and minted intermediates, Python bytecode, the generated MyST build trees
(apart from the two exported PDFs), and local tool settings.

- `FCA_paper/FCA_paper.pdf` and `code_document/document.pdf` were rebuilt from
  the included sources when the package was assembled. The other manuscript
  PDFs already matched their sources.
- `Writeup/_build/exports/fca.pdf` and `codes/FCA_writeup/_build/exports/fca.pdf`
  are historical MyST exports and predate the current notebook revisions. The
  HTML exports in `codes/` and the files in `results_baseline/writeup/` are
  historical snapshots as well.
- `reorganize.py` stays because the scripts use it to locate the project root.
  Its migration expects the full working tree, including build intermediates,
  and does not apply to this package.

### Third-party references (not included)

- Paul Thagard (1989), "Explanatory coherence," *Behavioral and Brain
  Sciences* 12, 435-502. [Author's copy](https://watarts.uwaterloo.ca/~pthagard/Articles/1989.explanatory.pdf)
- The `fcaR` package manual. [CRAN](https://cran.r-project.org/package=fcaR)

## License

Released under the [MIT License](LICENSE). Copyright (c) 2025-2026 Zhihao Chen.
