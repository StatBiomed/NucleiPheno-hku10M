# NucleiPheno-hku10M

*Nuclei Phenotyping Ensemble Corpus with Uncertainty Estimation*

A shared effort to annotate cell types in spatial-omics data under one hierarchy. Every dataset has a paired H&E image, so the labels can later train and test models that predict cell types from histology.

**Goal:** 10 million cells with consistent labels. The candidate list has 18 datasets, 1,075 sections or cores, and about 11.4 M cells.

> **Status (2026-12-22):** the dataset list and the hierarchy are ready for comments. The matrices are being prepared.

## What is here

| File | Content |
|---|---|
| [`datasets.csv`](datasets.csv) | All datasets: platform, tissue, cell counts, current labels, source and access |
| [`cell_type_hierarchy.csv`](cell_type_hierarchy.csv) | The label set, with a short definition of each class |

Large matrices stay on the server and are not stored in this repository.

## Data

For each dataset we will provide:

- a cell × feature matrix (`.h5ad`)
- cell IDs, which must not be changed, because they link each label back to its nucleus on the H&E
- cell coordinates

You do not need the images to annotate.

**The matrix type differs by platform.** Xenium, Atera and Visium HD give RNA counts (about 5.2 M cells). CODEX gives protein marker intensities, not counts (about 6.2 M cells), so methods made for RNA counts do not apply directly.

| Dataset | Priority | Platform | Tissue | Matrix | Sections | Cells |
|---|---|---|---|---|---|---|
| `codex_gist_s1167` | A | CODEX (s1167 TMA) | GIST | protein intensity | 550 | 1,785,460 |
| `xenium_crc_oliveira` | A | Xenium + Visium HD | CRC (Oliveira) | RNA counts | 3 | 494,004 |
| `visiumhd_glioma_tang` | A | Visium HD (single nucleus) + microscope H&E | IDH-mutant astrocytoma (Wang lab) | RNA counts | 2 | 175,210 |
| `atera_breast_dcis` | A | Atera WTA | Breast (DCIS) | RNA counts | 1 | 167,533 |
| `atera_cervix_scc` | A | Atera WTA | Cervix (SCC) | RNA counts | 1 | 712,393 |
| `xenium_pancreas` | A | Xenium | Pancreas | RNA counts | 1 | 190,961 |
| `xenium5k_ovary` | A | Xenium Prime 5K | Ovary | RNA counts | 1 | 406,611 |
| `xenium5k_lymphnode` | A | Xenium Prime 5K | Lymph node (reactive) | RNA counts | 1 | 708,979 |
| `atera_breast_tnbc_ff` | A | Atera WTA (fresh frozen) | Breast (TNBC, IDC; after paclitaxel) | RNA counts | 1 | 485,985 |
| `atera_crc_ff` | A | Atera WTA (fresh frozen) | CRC (adenocarcinoma) | RNA counts | 1 | 446,777 |
| `codex_pdac_s1167` | B | CODEX (s1167 TMA) | PDAC | protein intensity | 278 | 1,504,982 |
| `codex_hcc_s4769` | B | CODEX | HCC (ICI cohort) | protein intensity | 36 | 1,095,779 |
| `xenium_breast_janesick` | B | Xenium | Breast (Janesick) | RNA counts | 2 | 264,518 |
| `xenium_lung_fibrosis` | B | Xenium | Lung fibrosis (IPF atlas) | RNA counts | 25 | 637,738 |
| `codex_crc_schurch` | B | CODEX (SPORA) | CRC TMA (Schürch) | protein intensity | 140 | 205,264 |
| `codex_glioma_hoefflin` | B | CODEX (SPORA) | IDH-mutant glioma (Hoefflin) | protein intensity | 30 | 1,633,273 |
| `atera_brain_normal_ff` | B | Atera WTA (fresh frozen) | Normal brain (hippocampus) | RNA counts | 1 | 91,431 |
| `atera_kidney_normal` | B | Atera WTA (FFPE) | Normal kidney | RNA counts | 1 | 399,120 |

- **Priority A** (about 5.6 M cells): labels are missing, weak, transferred or vendor clusters. Please start here.
- **Priority B** (about 5.8 M cells): labels are already consistent, or the tissue is normal.
- For the four new Atera datasets (breast TNBC, CRC, brain, kidney), the count is the number of cells 10x detected. For the others it is the number of cells on the H&E.

## Cell type hierarchy

Three nested levels, broad to fine: 5 L0, 10 L1 and 22 L2 classes. Malignant cells are split by lineage: `Tumor` (epithelial), `Tumor_str` (stromal) and `Tumor_neural` (neural).

![Cell type hierarchy](figures/cell_type_hierarchy.png)

The figure shows L1 `Tumor` as "Tumor_epi". Please write `Tumor` in your files.

| L0 | L1 | L2 |
|---|---|---|
| Epithelial | Tumor | DCIS, Tumor |
| Epithelial | Epithelial | Alveolar, Epithelial, Injury_epithelial, Myoepithelial |
| Immune | T_cell | CD4_T, CD8_T, Tregs, NK |
| Immune | B_Plasma | B_cell, Plasma |
| Immune | Myeloid | DC, Macrophage, Neutrophil |
| Stromal | Tumor_str | Tumor_str |
| Stromal | Stromal | Fibroblast, Myofibroblast, Stromal |
| Endothelial | Endothelial | Endothelial |
| Neural | Tumor_neural | Tumor_neural |
| Neural | Neural | Neural |

### Rules

1. **Use the exact names** in `cell_type_hierarchy.csv`.
2. **Stop at the level you are sure of.** For a T cell that you cannot split further, give L0 `Immune` and L1 `T_cell`, and leave L2 empty.
3. **If no class fits, use `Other`** in all three levels and write the cell type in `note` (e.g. pericyte, smooth muscle, mast cell, adipocyte).
4. **If the cell is low quality or unclear, use `Unknown`** in all three levels.

You can use any method and any marker list. Please describe them briefly with your submission.

## Comparison with PANGEA

**Status (2026-12-22):** matched our `L0`/`L1`/`L2` hierarchy against PANGEA's public model file (class
names taken directly from it). PANGEA's two levels have 32 broad classes and 165 subtypes, matching
the counts given in the PANGEA paper.

PANGEA has two levels, not three, and drops malignant cells when building the atlas, so it has no
tumor class at all. Splitting tumors by lineage (`Tumor`, `Tumor_str`, `Tumor_neural`) is the biggest
structural difference between the two hierarchies.

Of our 22 L2 classes:

- **15 map to a PANGEA class.** 3 are exact one-to-one matches (`Plasma`, `Neutrophil`,
  `Myoepithelial`); the other 12 are coarser than PANGEA's subtypes.
- **4 have no PANGEA counterpart**, because PANGEA excludes malignant cells: `DCIS`, `Tumor`,
  `Tumor_str`, `Tumor_neural`.
- **3 are ambiguous**: `Injury_epithelial`, `Myofibroblast`, `Stromal`.
- **PANGEA has classes we don't**, mainly `Mural` (pericyte, smooth muscle), `Mast`, and `Melanocyte`.

The full mapping is in [`NucleiPheno_vs_PANGEA_2026-12-22.xlsx`](NucleiPheno_vs_PANGEA_2026-12-22.xlsx).

### Open questions for the next hierarchy revision

1. **Add `Mural`.** PANGEA and Azimuth both have this class, and some of our cohorts already carry
   raw pericyte/smooth-muscle labels that are currently discarded as `Other`. The strongest candidate
   for the next change.
2. **Rename `T_cell` to `T_NK`.** Name only; no re-annotation needed.
3. **Split `Neural` into neuron and glia.** Needs normal-brain annotations first, which we don't have
   yet.
4. **Clarify the `Fibroblast` / `Myofibroblast` / `Stromal` boundary.** The three overlap, and without
   a clearer rule different annotators will draw the line differently.

## How to submit

Submit one CSV per dataset, named `<dataset_id>__<your_name>.csv`:

| Column | Required | Content |
|---|---|---|
| `cell_id` | yes | Unchanged from the matrix |
| `L0`, `L1`, `L2` | yes | Class names, broad/coarse/fine; L1 and L2 can be empty |
| `confidence` | no | 0 to 1 |
| `note` | no | Free text, e.g. the cell type behind `Other` |

Example:

```csv
cell_id,L0,L1,L2,confidence,note
cell_0001,Immune,T_cell,Tregs,0.9,
cell_0002,Immune,T_cell,,0.6,CD4 or CD8 unclear
cell_0003,Other,Other,Other,0.8,pericyte
```

Where to send the files, the timeline and the evaluation will be announced here.

## Export to .h5ad

[`scripts/export_to_h5ad.py`](scripts/export_to_h5ad.py) converts a dataset's 10x "outs" directory
into the shared `.h5ad` format (`cell_id` as `obs_names`, coordinates in `obsm["spatial"]`, and
`L0`/`L1`/`L2` joined in from a mapping CSV when one exists). Atera WTA, Xenium and Xenium Prime 5K
all share this layout, so one script covers them; CODEX (protein intensity) needs a separate
exporter, not written yet.

Starting with `atera_breast_dcis` (BRCA) and `atera_cervix_scc` (CC): the only two datasets with a
10x cell-group → L0/L1/L2 mapping ready right now. The other four new Atera datasets (TNBC, CRC FF,
brain, kidney) only have 10x automatic Azimuth cell types so far -- their nuclei image features
have not been extracted yet, so hold off exporting those until labels exist.

Paths are never checked into this repo. Copy `scripts/local_paths.example.yaml` to
`scripts/local_paths.yaml` (gitignored) and fill in your own paths, or pass `--outs-dir` /
`--label-csv` directly:

```bash
python scripts/export_to_h5ad.py --dataset-id atera_breast_dcis --output exports/atera_breast_dcis.h5ad
```

This has not been run against real data yet -- confirm the label CSV's join column name and the
`cell_feature_matrix` layout against the actual files before trusting the output.

## Data use

Each dataset keeps the licence and citation terms of its source (see `source` in `datasets.csv`). Please do not redistribute datasets whose `access` is not `public`.

## Contact

Lingyu Li, Yuanhua Huang (StatBiomed)
