# Source-derived FCA matrices

For each Thagard explain statement `(premises) target`, use `id_map.csv` to
map the source IDs to their stored row and column positions. Set
`I[target, h] = 1` for each premise `h` that appears as a hypothesis column.
All other cells stay zero. The binary projection records hypothesis
participation only, so separate and joint explanations with the same
hypotheses become indistinguishable. In Table 8, `(I1 E15) E14` sets the
`E14, I1` cell and drops `E15` because evidence has no attribute column.
`source_diffs.csv` records it as an omitted premise with its source ID in
`column_source_id` and blank cell fields.

From the repository root, run the following with Python 3.9 or later.

```sh
python codes/derive_source_matrices.py
python codes/derive_source_matrices.py --check
```

`--check` verifies the raw checksums and compares the six generated CSVs
byte for byte without writing files. Use `--data-dir PATH` to point at another
directory containing `raw/` and `processed/`.

## Discrepancies

| Context | Thagard | Project row | Project column | Stored | Source-derived | Note |
| --- | --- | --- | --- | ---: | ---: | --- |
| Oxygen | Table 2 | E2 | OH1 | 1 | 0 | Table 2 lists no oxygen explanation of E2. |
| Oxygen | Table 2 | E2 | OH3 | 1 | 0 | |
| Oxygen | Table 2 | E2 | OH4 | 1 | 0 | |
| Oxygen | Table 2 | E5 | OH5 | 0 | 1 | Table 2 lists `(OH1 OH5) E5`. |
| Oxygen | Table 2 | E5 | OH6 | 1 | 0 | |
| Oxygen | Table 2 | E8 | OH1 | 0 | 1 | Table 2 lists `(OH1 OH6) E8`. |
| Peyer guilt | Table 8 | G1 | G1 | 1 | 0 | Table 8 lists `(G1) G2`. |
| Peyer guilt | Table 8 | G2 | G1 | 0 | 1 | |
| Peyer innocence | Table 8 | E14 | I1 | 0 | 1 | Table 8 lists `(I1 E15) E14`. |
| Peyer innocence | Table 8 | E15 | I1 | 1 | 0 | |
| Peyer innocence | Table 8 | E14 | | | | Omitted premise `E15`. |

The phlogiston matrices agree. In the stored oxygen matrix, the E2 row is
identical to the E4 row, which may be a copying slip, but nothing records the
cause. The guilt difference is a self-incidence (G1 on object G1) in place of
G1 explaining G2. The innocence difference shifts I1 from E14 to E15. Both
Peyer changes keep the incidence, concept, and coverage counts. The innocence
change does alter which evidence row is covered: E14 replaces E15. The manuscript reproduces the stored oxygen
entries, and the lab log says "Put the combustion example in Excel." The
manuscript, lab log, repository inventory, and Writeup files give no rationale
for the discrepancies.

## Encoding counts

Counts below are from `encoding_counts.csv`. Evidence coverage counts
E-rows with at least one incidence. Density is incidences divided by total
cells. Formal concept counts include all closed attribute sets.

| Context | Encoding | File | Rows | Attributes | Incidences | Density | Evidence rows | Evidence covered | Concepts |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| oxygen | `stored` | `FCA_OH.csv` | 8 | 6 | 19 | 0.395833 | 8 | 8 | 11 |
| oxygen | `source_derived` | `FCA_OH_table2.csv` | 8 | 6 | 17 | 0.354167 | 8 | 7 | 10 |
| phlogiston | `stored` | `FCA_PH.csv` | 8 | 6 | 8 | 0.166667 | 8 | 3 | 6 |
| phlogiston | `source_derived` | `FCA_PH_table2.csv` | 8 | 6 | 8 | 0.166667 | 8 | 3 | 6 |
| peyer_guilt | `stored` | `FCA_guilty.csv` | 25 | 8 | 14 | 0.070000 | 17 | 11 | 10 |
| peyer_guilt | `source_derived` | `FCA_guilty_table8.csv` | 25 | 8 | 14 | 0.070000 | 17 | 11 | 10 |
| peyer_innocence | `stored` | `FCA_innocent.csv` | 26 | 9 | 15 | 0.064103 | 17 | 14 | 11 |
| peyer_innocence | `source_derived` | `FCA_innocent_table8.csv` | 26 | 9 | 15 | 0.064103 | 17 | 14 | 11 |

Existing manuscript and notebook results use the stored project encoding.
Label derived values with their encoding when reporting them.
