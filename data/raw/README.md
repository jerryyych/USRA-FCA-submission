# Stored FCA incidence matrices

The six CSVs are the **stored project encoding** used by every existing result.
Four contexts are based on Paul Thagard (1989), "Explanatory coherence,"
*Behavioral and Brain Sciences* 12, 435-502. The two toy cases were constructed
for this project. [Author's copy of Thagard (1989)](https://watarts.uwaterloo.ca/~pthagard/Articles/1989.explanatory.pdf)

| File | Bytes | SHA-256 | Rows x cols | Row IDs | Column IDs | Case source |
| --- | ---: | --- | ---: | --- | --- | --- |
| `FCA_OH.csv` | 107 | `a486acc6f15ba140ad696d174244654461fb0fe7cae0cb8d72ebca8339d4d1a1` | 8 x 6 | E1-E8 | OH1-OH6 | Thagard 1989, Table 2 |
| `FCA_PH.csv` | 107 | `427043167f75ef26a40ef1904af05bbb3efcb73cb922096ceeb44090175ee6f9` | 8 x 6 | E1-E8 | PH1-PH6 | Thagard 1989, Table 2 |
| `FCA_guilty.csv` | 428 | `a05d0b8661c643d50f758d7c4150aa9a3c7f8403eaf77d5b008e1664614fe831` | 25 x 8 | E1-E17, then G1-G8 | G1-G8 | Thagard 1989, Tables 7-8 |
| `FCA_innocent.csv` | 497 | `105920de44d5bc2ecb104b1e3bab9e6c21f926bad88b57f44d77255fdd92ed5c` | 26 x 9 | E1-E17, then I1-I9 | I1-I9 | Thagard 1989, Tables 7-8 |
| `FCA_toy_good.csv` | 33 | `52942f51e0f3bd9ac3fcf4f41833fe57a4f465fa0b2989d23b62818d9511e854` | 10 x 1 | E1-E10 | G1 | Project toy example |
| `FCA_toy_bad.csv` | 213 | `cfdad7055c512fa941ee4cab2c5c2d9df6ba915199685d1866d03005cdc30899` | 10 x 10 | E1-E10 | B1-B10 | Project toy example |

These headerless binary matrices use UTF-8 with a BOM and CRLF line endings.
A 1 means the column hypothesis participates in an explanation of the row
proposition. Git treats the files as binary for line-ending conversion via
`-text` in the root `.gitattributes`. Run `sha256sum -c SHA256SUMS` from this
directory to verify the stored bytes.

"Thagard 1989, Table 2" and "Tables 7-8" name the case source, not an exact
transcription. The stored oxygen, guilt, and innocence matrices differ from
those tables in a few cells, and the phlogiston matrix agrees. The files stay
unchanged here. [Discrepancies](../processed/README.md#discrepancies)

The innocence hypotheses are stored as I1-I9 in Table 7 order. Stored I5-I9
are source I4A, I5, I6, I7, and I8.

[id_map.csv](id_map.csv) gives the project and source identifiers for each row
and column. See [data/processed](../processed/) for the matrices derived from
Thagard's explanation tables.
