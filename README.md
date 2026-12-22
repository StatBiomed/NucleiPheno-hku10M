<div align="center">

<img src="figures/logo.svg" width="440" alt="NucleiPheno-hku10M logo"/>

### A pan-cancer, cross-platform cell-labelling challenge

*Nuclei Phenotyping Ensemble Corpus with Uncertainty Estimation*

![Status](https://img.shields.io/badge/status-open_for_annotation-brightgreen)
![Goal](https://img.shields.io/badge/goal-10M_labelled_cells-blue)
![Datasets](https://img.shields.io/badge/datasets-18-orange)
![Hierarchy](https://img.shields.io/badge/hierarchy-5_L0_%2F_10_L1_%2F_22_L2-9cf)
![License](https://img.shields.io/badge/license-per--dataset-lightgrey)

<br/>

A project by [<img src="figures/statbiomed_logo.png" width="200" alt="StatBiomed Lab" valign="middle"/>](https://statbiomed.github.io/), HKU

</div>

---

Every dataset here has a paired H&E image. Label the cells once under one shared hierarchy, and
those labels can train and test models that predict cell type directly from histology — across
platforms (CODEX, Xenium, Visium HD, Atera) and across cancers.

## 🎯 The goal

Our goal is to label **10 million cells**. The 18 candidate datasets cover
**1,075 sections or cores** and approximately **11.4 million cells**.

> **Status (2026-12-22):** the dataset list and the hierarchy are ready for comments. The matrices
> are being prepared.

## 🧪 Pick a dataset

**The matrix type differs by platform.** Xenium, Atera and Visium HD give RNA counts (~5.2 M cells).
CODEX gives protein marker intensities, not counts (~6.2 M cells) — methods built for RNA counts
don't apply directly. You do not need the images to annotate; cell IDs and coordinates are enough
to link every label back to its nucleus.

| Dataset | Pri. | Platform | Tissue | Data | Sec. | Cells |
|---|:---:|---|---|---|---:|---:|
| `codex_gist_s1167` | A | CODEX (s1167 TMA) | GIST | Protein | 550 | 1,785,460 |
| `xenium_crc_oliveira` | A | Xenium + Visium HD | CRC (Oliveira) | RNA | 3 | 494,004 |
| `visiumhd_glioma_tang` | A | Visium HD (single nucleus) + microscope H&E | IDH-mutant astrocytoma (Wang lab) | RNA | 2 | 175,210 |
| `atera_breast_dcis` | A | Atera WTA | Breast (DCIS) | RNA | 1 | 167,533 |
| `atera_cervix_scc` | A | Atera WTA | Cervix (SCC) | RNA | 1 | 712,393 |
| `xenium_pancreas` | A | Xenium | Pancreas | RNA | 1 | 190,961 |
| `xenium5k_ovary` | A | Xenium Prime 5K | Ovary | RNA | 1 | 406,611 |
| `xenium5k_lymphnode` | A | Xenium Prime 5K | Lymph node (reactive) | RNA | 1 | 708,979 |
| `atera_breast_tnbc_ff` | A | Atera WTA (fresh frozen) | Breast (TNBC, IDC; after paclitaxel) | RNA | 1 | 485,985 |
| `atera_crc_ff` | A | Atera WTA (fresh frozen) | CRC (adenocarcinoma) | RNA | 1 | 446,777 |
| `codex_pdac_s1167` | B | CODEX (s1167 TMA) | PDAC | Protein | 278 | 1,504,982 |
| `codex_hcc_s4769` | B | CODEX | HCC (ICI cohort) | Protein | 36 | 1,095,779 |
| `xenium_breast_janesick` | B | Xenium | Breast (Janesick) | RNA | 2 | 264,518 |
| `xenium_lung_fibrosis` | B | Xenium | Lung fibrosis (IPF atlas) | RNA | 25 | 637,738 |
| `codex_crc_schurch` | B | CODEX (SPORA) | CRC TMA (Schürch) | Protein | 140 | 205,264 |
| `codex_glioma_hoefflin` | B | CODEX (SPORA) | IDH-mutant glioma (Hoefflin) | Protein | 30 | 1,633,273 |
| `atera_brain_normal_ff` | B | Atera WTA (fresh frozen) | Normal brain (hippocampus) | RNA | 1 | 91,431 |
| `atera_kidney_normal` | B | Atera WTA (FFPE) | Normal kidney | RNA | 1 | 399,120 |

- **Pri.** = priority. **Sec.** = number of sections or cores.
- **Priority A** (~5.6 M cells): labels are missing, weak, transferred or vendor clusters. Start here.
- **Priority B** (~5.8 M cells): labels are already consistent, or the tissue is normal.
- For the four new Atera datasets (breast TNBC, CRC, brain, kidney), the cell count is the number of cells 10x detected. For the others it is the number of cells on the H&E.
- Full details, including source and access: [`datasets.csv`](datasets.csv).

## 🧬 Cell type hierarchy

Three nested levels, broad to fine: **5 L0 · 10 L1 · 22 L2** classes. Malignant cells are split by
lineage: `Tumor` (epithelial), `Tumor_str` (stromal) and `Tumor_neural` (neural).

<div align="center">

<a href="figures/cell_type_hierarchy.png"><img src="figures/cell_type_hierarchy.png" width="620" alt="Cell type hierarchy"/></a>

</div>

The figure shows L1 `Tumor` as "Tumor_epi" — please write `Tumor` in your files. Full definitions:
[`cell_type_hierarchy.csv`](cell_type_hierarchy.csv).

| L0 | L1 | L2 |
|---|---|---|
| Epithelial | Tumor | DCIS, Tumor |
| Epithelial | Epithelial | Alveolar, Epithelial,<br>Injury_epithelial, Myoepithelial |
| Immune | T_cell | CD4_T, CD8_T, Tregs, NK |
| Immune | B_Plasma | B_cell, Plasma |
| Immune | Myeloid | DC, Macrophage, Neutrophil |
| Stromal | Tumor_str | Tumor_str |
| Stromal | Stromal | Fibroblast, Myofibroblast, Stromal |
| Endothelial | Endothelial | Endothelial |
| Neural | Tumor_neural | Tumor_neural |
| Neural | Neural | Neural |

### 📏 Rules

1. **Use the exact names** in `cell_type_hierarchy.csv`.
2. **Stop at the level you are sure of.** For a T cell you cannot split further, give L0 `Immune` and L1 `T_cell`, and leave L2 empty.
3. **If no class fits, use `Other`** in all three levels and write the cell type in `note` (e.g. pericyte, smooth muscle, mast cell, adipocyte).
4. **If the cell is low quality or unclear, use `Unknown`** in all three levels.

You can use any method and any marker list — just describe it briefly with your submission.

### 🔗 Reference atlases

Use [our hierarchy](cell_type_hierarchy.csv) for submissions. The comparisons below are optional
and show how our classes relate to two external atlases.

**[PANGEA](https://pangeapy.org/)**

32 broad and 165 fine cell types across cancers, excluding malignant cells.

[Nature Methods (2026)](https://www.nature.com/articles/s41592-026-03295-4) · [PANGEA comparison (XLSX)](NucleiPheno_vs_PANGEA_2026-12-22.xlsx)

**[Pan-human Azimuth v1.1](https://apps.humanatlas.io/kg-explorer/ctann/pan-human-azimuth/v1.1)**

446 labels across tissues, used for automatic `azimuth_*` annotations in several datasets above.

[bioRxiv (2026)](https://www.biorxiv.org/content/10.64898/2026.07.16.738997v1.full) · [Azimuth comparison (XLSX)](NucleiPheno_vs_PanHumanAzimuth_2026-12-22.xlsx)

#### Looking up Cell Ontology terms

The [Pan-human Azimuth crosswalk (CSV)](pan-human-azimuth-crosswalk.csv) maps 446 unique
Azimuth labels (`Annotation_Label`) to 217 distinct Cell Ontology IDs (`CL_ID`). The first row
contains the column names. Check `CL_Match` before treating a label as equivalent to an ontology
term. Only 192 mappings are exact, while 253 are narrower and 1 is broader.

## 📤 How to submit

Submit one CSV per dataset, named `<dataset_id>__<your_name>.csv`:

| Column | Required | Content |
|---|---|---|
| `cell_id` | yes | Unchanged from the matrix |
| `L0`, `L1`, `L2` | yes | Broad, coarse and fine labels.<br>L1 and L2 can be empty. |
| `confidence` | no | 0 to 1 |
| `note` | no | Free text, e.g. the cell type<br>behind `Other` |

```csv
cell_id,L0,L1,L2,confidence,note
cell_0001,Immune,T_cell,Tregs,0.9,
cell_0002,Immune,T_cell,,0.6,CD4 or CD8 unclear
cell_0003,Other,Other,Other,0.8,pericyte
```

Where to send the files, the timeline and the evaluation will be announced here.

## 📄 Data use

Each dataset keeps the licence and citation terms of its source (see `source` in `datasets.csv`).
Please do not redistribute datasets whose `access` is not `public`. Large matrices stay on the
server and are not stored in this repository.

## 📬 Contact

Lingyu Li ([lingyuli@hku.hk](mailto:lingyuli@hku.hk)), Yuanhua Huang ([yuanhua@hku.hk](mailto:yuanhua@hku.hk)) — [StatBiomed](https://statbiomed.github.io/)
