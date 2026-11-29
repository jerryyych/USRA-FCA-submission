"""Preview, apply, or reverse the USRA repository's directory migration."""

import argparse
import errno
import os
import stat
from pathlib import Path


ROOT = Path(__file__).resolve().parent

FILE_MOVES = (
    ("codes/fca.py", "src/python/fca.py"),
    ("codes/relations.py", "src/python/relations.py"),
    ("codes/updated_relations.py", "src/python/updated_relations.py"),
    ("codes/fca.r", "src/r/fca.r"),
    ("codes/test_fca.r", "tests/r/test_fca.r"),
    ("codes/test_lattice.r", "tests/r/test_lattice.r"),
    ("ECHO/ECHO.lean", "src/lean/ECHO.lean"),
    ("codes/slide_practice.ipynb", "notebooks/slide_practice.ipynb"),
    ("Writeup/fca.ipynb", "docs/writeup/fca.ipynb"),
    ("Writeup/myst.yml", "docs/writeup/myst.yml"),
    ("Writeup/reference.bib", "docs/writeup/reference.bib"),
    ("codes/FCA_writeup/fca.ipynb", "docs/writeup-early/fca.ipynb"),
    ("codes/FCA_writeup/myst.yml", "docs/writeup-early/myst.yml"),
    ("codes/FCA_writeup/reference.bib", "docs/writeup-early/reference.bib"),
    ("FCA_paper/FCA_paper.tex", "docs/manuscripts/fca/FCA_paper.tex"),
    ("FCA_paper/reference.bib", "docs/manuscripts/fca/reference.bib"),
    ("paper/article.tex", "docs/manuscripts/explanatory-coherence/article.tex"),
    ("paper/reference.bib", "docs/manuscripts/explanatory-coherence/reference.bib"),
    ("explanation_as_relations_paper/paper.tex", "docs/manuscripts/relations/paper.tex"),
    ("code_document/document.tex", "docs/code/document.tex"),
    ("lab_log/log.txt", "docs/notes/lab_log.txt"),
    ("fcaR.pdf", "docs/references/fcaR.pdf"),
    ("ECHO/thagard_explanatory_coherence.pdf", "docs/references/thagard_explanatory_coherence.pdf"),
    ("FCA_paper/figures/OH_Lattice.pdf", "results/figures/fca/OH_Lattice.pdf"),
    ("FCA_paper/figures/PH_Lattice.pdf", "results/figures/fca/PH_Lattice.pdf"),
    ("FCA_paper/FCA_paper.pdf", "results/reports/fca/FCA_paper.pdf"),
    ("paper/article.pdf", "results/reports/explanatory-coherence/article.pdf"),
    ("explanation_as_relations_paper/paper.pdf", "results/reports/relations/paper.pdf"),
    ("code_document/document.pdf", "results/reports/code/document.pdf"),
    ("Writeup/_build/exports/fca.pdf", "results/reports/writeup/fca.pdf"),
    ("codes/FCA_writeup/_build/exports/fca.pdf", "results/reports/writeup-early/fca.pdf"),
    ("codes/fca.html", "results/reports/notebook/fca.html"),
    ("codes/fca.slides.html", "results/slides/fca.slides.html"),
    ("codes/slide_practice.slides.html", "results/slides/slide_practice.slides.html"),
    (
        "code_document/_FDC3BDEFB79CEC8EB8211D2499E04704.data.minted",
        "archive/builds/latex/code/_FDC3BDEFB79CEC8EB8211D2499E04704.data.minted",
    ),
)

LATEX_BUILDS = (
    (
        "FCA_paper/FCA_paper", "fca",
        "aux bbl bbl-SAVE-ERROR bcf blg fdb_latexmk fls log out run.xml synctex.gz",
    ),
    (
        "paper/article", "explanatory-coherence",
        "aux bbl bcf blg fdb_latexmk fls log out run.xml synctex.gz",
    ),
    (
        "explanation_as_relations_paper/paper", "relations",
        "aux bbl bcf fdb_latexmk fls log run.xml synctex.gz",
    ),
    ("code_document/document", "code", "aux fdb_latexmk fls log synctex.gz"),
)

DIRECTORY_MOVES = (
    ("codes/__pycache__", "archive/builds/python/__pycache__"),
    ("code_document/_minted", "archive/builds/latex/code/_minted"),
    ("Writeup/_build/logs", "archive/builds/myst/writeup/logs"),
    ("Writeup/_build/site", "archive/builds/myst/writeup/site"),
    ("Writeup/_build/temp", "archive/builds/myst/writeup/temp"),
    ("Writeup/_build/templates", "archive/builds/myst/writeup/templates"),
    ("codes/FCA_writeup/_build/logs", "archive/builds/myst/writeup-early/logs"),
    ("codes/FCA_writeup/_build/temp", "archive/builds/myst/writeup-early/temp"),
    ("codes/FCA_writeup/_build/templates", "archive/builds/myst/writeup-early/templates"),
)


def checked_path(path):
    """Reject paths outside the repository and links, including junctions."""
    relative = path.relative_to(ROOT)
    if ".." in relative.parts:
        raise ValueError(f"Path escapes the repository: {path}")
    current = ROOT
    for part in relative.parts:
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            break
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError(f"Link or reparse point in move path: {current}")
        if current != path and not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Expected a directory in move path: {current}")
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError(f"Path escapes the repository: {path}")
    return path


def preview(reverse):
    files = list(FILE_MOVES)
    for stem, group, suffixes in LATEX_BUILDS:
        for suffix in suffixes.split():
            source = f"{stem}.{suffix}"
            files.append((source, f"archive/builds/latex/{group}/{Path(source).name}"))

    pending, errors = [], []
    for pairs, is_directory in ((files, False), (DIRECTORY_MOVES, True)):
        for old, new in pairs:
            source, target = (new, old) if reverse else (old, new)
            try:
                source, target = checked_path(ROOT / source), checked_path(ROOT / target)
                if source.exists() == target.exists():
                    message = "already exists at both paths" if source.exists() else "missing at both paths"
                    raise ValueError(f"{source.relative_to(ROOT)} -> {target.relative_to(ROOT)}: {message}")
                existing = source if source.exists() else target
                if not (existing.is_dir() if is_directory else existing.is_file()):
                    raise ValueError(f"Unexpected file type: {existing.relative_to(ROOT)}")
                if source.exists():
                    pending.append((source, target))
            except (OSError, ValueError) as error:
                errors.append(str(error))
    if errors:
        raise ValueError("\n".join(errors))
    return pending


def rename(source, target):
    checked_path(source)
    checked_path(target)
    if target.exists():
        raise FileExistsError(f"Destination already exists: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    # A same-filesystem rename preserves the original bytes and metadata.
    source.rename(target)


def prune_empty_parents(paths):
    parents = {
        parent for path in paths for parent in path.parents
        if parent != ROOT and parent.is_relative_to(ROOT)
    }
    for parent in sorted(parents, key=lambda path: len(path.parts), reverse=True):
        try:
            checked_path(parent).rmdir()
        except FileNotFoundError:
            pass
        except OSError as error:
            if error.errno not in (errno.ENOTEMPTY, errno.EEXIST):
                print(f"Kept {parent.relative_to(ROOT)}: {error}")


def execute(reverse):
    lock = ROOT / ".reorganize.lock"
    with lock.open("x") as handle:
        handle.write(f"{os.getpid()}\n")
    try:
        moves = preview(reverse)
        completed = []
        try:
            for source, target in moves:
                rename(source, target)
                completed.append((source, target))
        except (OSError, ValueError, KeyboardInterrupt):
            for source, target in reversed(completed):
                try:
                    rename(target, source)
                except (OSError, ValueError) as error:
                    print(f"Could not restore {source.relative_to(ROOT)}: {error}")
            raise
        prune_empty_parents(source for source, _ in moves)
        print(f"Completed {len(moves)} moves.")
    finally:
        lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="move files to the new layout")
    mode.add_argument("--rollback", action="store_true", help="move files back to the old layout")
    mode.add_argument("--preview-rollback", action="store_true", help="preview the reverse moves")
    args = parser.parse_args()

    try:
        if args.apply or args.rollback:
            execute(args.rollback)
        else:
            moves = preview(args.preview_rollback)
            for source, target in moves:
                print(f"{source.relative_to(ROOT).as_posix()} -> {target.relative_to(ROOT).as_posix()}")
            print(f"{len(moves)} pending moves. Preview only.")
    except (OSError, ValueError, KeyboardInterrupt) as error:
        parser.exit(1, f"Reorganization stopped: {error or 'interrupted'}\n")


if __name__ == "__main__":
    main()
