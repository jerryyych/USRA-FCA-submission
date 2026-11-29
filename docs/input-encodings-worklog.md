# Work log: TODO §1, establish the input encodings

Scope: TODO items 1a, 1b and 1c only. Roles: Claude (planner and reviewer) and Codex (implementer). The six stored CSVs stay unchanged. Source-derived matrices are added beside them, not in place of them.

## Verification before changes (Claude, 2026-11-29)

Checked against `ECHO/thagard_explanatory_coherence.pdf` (Thagard 1989, Tables 1, 2, 7 and 8) and the stored CSVs, with an independent stdlib closure count.

| Claim in TODO | Result |
| --- | --- |
| Oxygen E2 stored as OH1/OH3/OH4; Table 2 has no oxygen explanation of E2 | Confirmed. The stored E2 row is identical to E4. |
| Oxygen E5 stored with OH6; Table 2 has `(OH1 OH5) E5` | Confirmed |
| Oxygen E8 omits OH1; Table 2 has `(OH1 OH6) E8` | Confirmed |
| Oxygen: stored 11 concepts, 8/8 covered; Table 2 projection 10 concepts, 7/8 covered | Confirmed (19 vs. 17 incidences) |
| Phlogiston projection equals stored matrix | Confirmed |
| `relations.py` explanation list matches Table 2 | Confirmed (H1–H6 = OH1–OH6, H7–H12 = PH1–PH6) |
| Guilt stores G1 → G1; Table 8 has `(G1) G2` | Confirmed (row G1 col G1 set, row G2 empty) |
| Innocence columns: 9 stored I1–I9 vs. source I1, I2, I3, I4, I4A, I5–I8 | Confirmed: stored I5–I9 = source I4A, I5, I6, I7, I8. `(I4A) I4` is encoded at row I4, column I4A |
| Innocence stores I1 → E15; Table 8 has `(I1 E15) E14` | Confirmed (row E15 col I1 set, row E14 empty) |
| Peyer counts under Table 8 projection | Unchanged: guilt 10 concepts, 11/17; innocence 11 concepts, 14/17; same incidences. Covered rows change (E15 → E14) |

No rationale for the oxygen or Peyer differences appears in `lab_log/log.txt`, the inventory, or the baseline notes.

Additional finding: Git stores the CSVs with LF line endings (`core.autocrlf=true`, no `.gitattributes`). The working copies, and the recorded SHA-256 values, use CRLF with a UTF-8 BOM. A checkout without autocrlf would produce different bytes.

## Plan (Claude)

1. Byte preservation: `.gitattributes` marks `data/raw/*.csv` as binary (`-text`), the index is renormalized, and `data/raw/SHA256SUMS` lists the checksums.
2. `data/raw/README.md`: source note, dimensions, bytes, checksums, encoding details, Thagard vs. toy.
3. `data/raw/id_map.csv`: row and column IDs for every file, with source IDs (I4A mapping).
4. `codes/derive_source_matrices.py` (stdlib only): encodes Table 2 and Table 8 literally, projects them onto the stored ID order, and writes separately labeled matrices to `data/processed/`. It also writes a diff and count table and has a `--check` mode.
5. `data/processed/README.md`: projection rule, each discrepancy, the coding-choice status, and count changes.

## Progress

- [x] Verify issues (Claude)
- [x] Implement items 1–5 (Codex)
- [x] Review and independent re-check (Claude)
- [x] Tick TODO 1a–1c

## Implementation (Codex, 2026-11-29)

Added `.gitattributes`, `codes/derive_source_matrices.py`, `data/raw/{README.md,SHA256SUMS,id_map.csv}`, and `data/processed/{README.md, FCA_OH_table2.csv, FCA_PH_table2.csv, FCA_guilty_table8.csv, FCA_innocent_table8.csv, source_diffs.csv, encoding_counts.csv}`. Codex reported:

- the normal run and `--check` exit 0;
- in a temporary copy of the data directory, `--check` exits 1 for an altered derived matrix and for an altered raw file;
- `sha256sum -c` reports OK for all six files.

Its rationale search found no reason for the discrepancies. The manuscript prints the stored oxygen matrix, and the lab log says only "Put the combustion example in Excel." Codex's sandbox could not write `.git/index.lock`, so it could not renormalize the index.

## Review (Claude, 2026-11-29)

- Read the full script. The projection rule, the I4A mapping through `id_map.csv`, the concept count (closed attribute sets, including the empty-extent bottom), and the validation and checksum code are correct.
- Independent check: the four derived matrices equal the ones I built by hand from Tables 2 and 8. `encoding_counts.csv` matches my closure counts. `--check` passes.
- Ran `git add --renormalize data/raw .gitattributes` myself. The index now holds CRLF+BOM blobs, the index blob for `FCA_OH.csv` hashes to the recorded SHA-256, and the working-tree bytes are unchanged. Staged, not committed.
- Edits to the docs:
  - `data/raw/README.md`: the "Table 2 / Tables 7-8" labels name the case source, not an exact transcription; also added the I5–I9 → I4A, I5–I8 mapping.
  - `data/processed/README.md`: the stored E2 oxygen row duplicates E4 (cause unrecorded); the Peyer counts stay the same, but innocence coverage moves from E15 to E14.

Still open (later TODO items): the R and Python loaders read only the stored files (2b). Manuscript and notebook values remain stored-encoding values and must be labeled as such (3a–3e, 2f).
