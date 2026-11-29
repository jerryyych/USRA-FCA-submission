# Run details

The repository started clean at commit `fbfd80e31201232f4d0a81ca573b45428047a293`. Commands used the existing `codes/` layout and its tracked sources. The run used R 4.6.2, fcaR 2.1.0, hasseDiagram 0.2.0, IRkernel 1.3.2, Python 3.14.10, concepts 0.9.2, and Graphviz 16.1.2. The repository's bundled fcaR manual describes 1.2.2, and the saved notebook metadata records R 4.5.2. The captured session and package versions identify the actual run environment. [Environment versions](../logs/environment.txt) · [R session info](../logs/fca-export.txt)

## Native project outputs

- `Rscript --vanilla codes/fca.r`, `Rscript --vanilla codes/test_fca.r`, and `Rscript --vanilla codes/test_lattice.r` ran from the project root. `capture_r.R` sources the original script and exports both the original entropy calculations and fcaR's result sizes and storage dimensions. For the shared-evidence rows it constructs separate in-memory contexts from E1–E17. `r_concepts.csv` lists the pairings where extent and intent arrays have consistent dimensions.
- To reproduce on this Windows runtime, set `LC_ALL` to `English_United States.utf8` and place the required packages on `R_LIBS_USER`. In the tool's default locale the first column of every CSV parsed as character. Under the UTF-8 locale all six first columns parsed as integer. The diagnostic also reproduces the default-reader failure under `LC_ALL=C`. The archived dependency `hasseDiagram` was installed in a temporary R library from CRAN. [Locale probe](../logs/r-locale.txt) · [CRAN hasseDiagram archive](https://cran.r-project.org/package=hasseDiagram)
- `run_notebook.py` cleared the in-memory outputs and executed each notebook's original cells from its source directory in a fresh Jupyter kernel. It saved the execution copies and extracted the four PNGs from the active notebook. The as-saved MyST and manuscript PDFs are archived copies.
- The original `codes/fca.py` ran from an isolated copy of the root marker, script and raw inputs so its fixed output path landed outside the project. It generated both Graphviz sources and both PDFs.
- `python codes/relations.py` and `python codes/updated_relations.py` ran directly. The signed script's dense output was counted while streaming it, and the probe ran the unchanged function with `skip_zeros=True` on the same built-in inputs. `PYTHONHASHSEED=0` fixes the signed sample's iteration order for the recorded Python version. [Dense run count](../logs/signed-default-run.json) · [Relation probes](../logs/relation_observations.json)

## Reference results and verification

`audit_contexts.py` uses the existing `concepts` package to compute the reference metrics from CSVs read in their original row-by-column orientation. It gives duplicate object/attribute labels distinct internal identities for the full Peyer contexts and restores the original labels on export. The full and shared cases are keyed by `context,scope`. The reference values support future comparisons of identical encodings, and `r_metrics.csv` preserves the observed behavior of the current R code.

Run the capture commands from the original project root with an environment that provides the dependencies above and the `ir` or `python3` Jupyter kernel as appropriate. Use a writable output folder for new results.

```powershell
$next = 'results_check'
New-Item -ItemType Directory -Path $next
python results_baseline/reproduce/audit_contexts.py data/raw $next
Rscript --vanilla results_baseline/reproduce/capture_r.R $next
python results_baseline/reproduce/run_notebook.py Writeup/fca.ipynb "$next/active-rerun.ipynb"
python results_baseline/reproduce/probe_relations.py $next
```

The verification independently enumerates closed extent–intent pairs, checks cover edges and source bytes, and compares the native execution with the saved notebook and reference tables. [Verification log](../logs/verification.txt)


From the original repository root, `python results_baseline/reproduce/verify.py` checks the archived tables without writing to the archive. The snapshot uses an inheritable NTFS access rule to prevent routine writes and deletions. The SHA-256 manifest uses archive-relative paths.
