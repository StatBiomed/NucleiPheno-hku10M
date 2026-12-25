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

A project by [<img src="figures/statbiomed_logo.png" width="200" alt="StatBiomed Lab" valign="middle"/>](https://statbiomed.github.io/) at HKU.

</div>

---

This is an annotation challenge. Label cells from the molecular matrices under one shared hierarchy. Those labels are the 10 million cell corpus. Images are not required.

Two tracks are open: **human-agent** and **full AI-agent**. Please note the track and the method with every submission, so every contribution can be credited.

## 🎯 The goal

Our goal is to label **10 million cells**. The 18 datasets cover **1,075 sections or cores** and approximately **12.8 million cells**.

> **Status (2026-12-26):** the dataset list, hierarchy and submission format are ready. Large matrices stay on the lab server. Paths are in [`datasets.csv`](datasets.csv). Scored checkpoints are **6 January 2027** and **13 January 2027**. The final deadline is **31 March 2027**.

## 🛤️ Two tracks

- `human-agent`: A person assigns or reviews the labels, with or without computational help
- `full-ai-agent`: An automated pipeline assigns the labels

Both tracks use the same matrices, hierarchy and submission format. A team may enter one track or both. 

## 📂 Repository guide

```text
NucleiPheno-hku10M/
├── README.md
├── datasets.csv              Dataset catalogue, server paths and join keys
├── cell_type_hierarchy.csv   Accepted labels for submissions
├── scripts/
│   ├── load_dataset.py       One-line loader for ready matrices
│   └── requirements.txt      Python packages for the loader
├── figures/                  Logos and hierarchy diagram
└── references/               Atlas hierarchies, crosswalks and comparisons
```

Start with [datasets.csv](datasets.csv) to choose a dataset. Load a ready matrix with [scripts/load_dataset.py](scripts/load_dataset.py). Use [cell_type_hierarchy.csv](cell_type_hierarchy.csv) to assign labels at L0, L1 and L2.

## 🧪 Pick a dataset

**The matrix is a cell-by-feature table.** Xenium, Atera and Visium HD give RNA counts (~6.2 M cells). CODEX gives a protein matrix: each row is a cell, each column is a protein marker (~6.6 M cells). Methods built for RNA counts do not apply directly to CODEX.

Each released table comes with `cell_id` and coordinates, so a label can be linked back to its nucleus. When `matrix_status` is `ready`, `datasets.csv` column `matrix_path` is the lab-server path of the matrix to load. `server_path` is the folder that holds the matrix and the coordinate table.

| Dataset                    | Pri. | Platform                   | Tissue                               | Data    | Sec. |        Cells |
| -------------------------- | :--: | -------------------------- | ------------------------------------ | ------- | ---: | -----------: |
| `xenium_crc_oliveira`    |  A  | Xenium + Visium HD         | CRC (Oliveira)                       | RNA     |    3 |      924,597 |
| `xenium_pancreas`        |  A  | Xenium                     | Pancreas                             | RNA     |    1 |      190,965 |
| `xenium5k_ovary`         |  A  | Xenium Prime 5K            | Ovary                                | RNA     |    1 |      407,124 |
| `xenium5k_lymphnode`     |  A  | Xenium Prime 5K            | Lymph node (reactive)                | RNA     |    1 |      708,983 |
| `atera_breast_dcis`      |  A  | Atera WTA                  | Breast (DCIS)                        | RNA     |    1 |      170,057 |
| `atera_cervix_scc`       |  A  | Atera WTA                  | Cervix (SCC)                         | RNA     |    1 |      717,576 |
| `atera_breast_tnbc_ff`   |  A  | Atera WTA (fresh frozen)   | Breast (TNBC, IDC; after paclitaxel) | RNA     |    1 |      485,985 |
| `atera_crc_ff`           |  A  | Atera WTA (fresh frozen)   | CRC (adenocarcinoma)                 | RNA     |    1 |      446,777 |
| `visiumhd_glioma_tang`   |  A  | Visium HD (single nucleus) | IDH-mutant astrocytoma (Wang lab)    | RNA     |    2 |      214,010 |
| `codex_pdac_s1167`       |  A  | CODEX (s1167 TMA)          | PDAC                                 | Protein |  278 |    1,504,982 |
| `codex_gist_s1167`       |  A  | CODEX (s1167 TMA)          | GIST                                 | Protein |  550 |    2,072,618 |
| `codex_hcc_s4769`        |  B  | CODEX                      | HCC (ICI cohort)                     | Protein |   36 |    1,187,185 |
| `xenium_breast_janesick` |  B  | Xenium                     | Breast (Janesick)                    | RNA     |    2 |      286,532 |
| `xenium_lung_fibrosis`   |  B  | Xenium                     | Lung fibrosis (IPF atlas)            | RNA     |   25 |    1,179,081 |
| `codex_crc_schurch`      |  B  | CODEX (SPORA)              | CRC TMA (Schürch)                   | Protein |  140 |   205,264 † |
| `codex_glioma_hoefflin`  |  B  | CODEX (SPORA)              | IDH-mutant glioma (Hoefflin)         | Protein |   30 | 1,633,273 † |
| `atera_brain_normal_ff`  |  B  | Atera WTA (fresh frozen)   | Normal brain (hippocampus)           | RNA     |    1 |       91,431 |
| `atera_kidney_normal`    |  B  | Atera WTA (FFPE)           | Normal kidney                        | RNA     |    1 |      399,120 |

- **Pri.** = priority. **Sec.** = number of sections or cores. **Cells** = number of cells in the matrix (`n_cells_matrix`).
- † The matrix has not been counted yet, so this is the earlier catalogue count (`n_cells`).
- **Priority A** (~7.8 M cells): the current benchmark set, in the order above. Start here.
- **Priority B** (~5.0 M cells): the remaining datasets.
- `n_cells_matrix` in `datasets.csv` is the number of cells in the matrix, and is the reference for a complete submission. It is filled for every ready dataset. `n_cells` is the earlier catalogue count and can be smaller; `cell_count_basis` describes `n_cells`.
- `matrix_status` is `ready` when the matrix can be loaded. Schürch and Hoefflin still say `needs quantification`. `matrix_path` is the matrix file path, and is blank until the matrix is ready. Several files are separated by `;`. A multi-section path is written as `section_id=path`.
- Full details, including source, join key, coordinate files and `server_path`: [`datasets.csv`](datasets.csv).

### Load a ready matrix

Run either option on the lab server, from the repository root.

Install the Python packages with `pip install -r scripts/requirements.txt` (Python 3.8 to 3.10). These are the versions the loader was tested with. `visiumhd_glioma_tang` also needs R and the R package `Matrix`. `codex_crc_schurch` and `codex_glioma_hoefflin` are not ready for this loader yet.

**Option 1: in Python.** Use this to work with the matrix.

```python
import sys
sys.path.insert(0, "scripts")
from load_dataset import load_dataset
adata = load_dataset("xenium_pancreas")
print(adata)
```

```text
AnnData object with n_obs × n_vars = 190965 × 474
    obs: 'cell_id'
    var: 'gene_ids', 'feature_types', 'genome'
    uns: 'dataset_id', 'join_key'
    obsm: 'spatial'
```

This demo loads `xenium_pancreas`: 190,965 cells × 474 genes, which is `n_cells_matrix` for this dataset. Replace `xenium_pancreas` with any `dataset_id` whose `matrix_status` is `ready`. The returned AnnData is cells × features:

- `adata.obs["cell_id"]`: the ID to keep unchanged in the submission
- `adata.obsm["spatial"]`: coordinates, one row per cell
- `adata.obs["section_id"]`: present when `join_key` is `section_id+cell_id`
- `adata.uns["dataset_id"]` and `adata.uns["join_key"]`: the catalogue id and join key used for this load

**Option 2: from the command line.** Use this to check that a dataset loads. It prints a summary and does not save a file.

```bash
python scripts/load_dataset.py xenium_crc_oliveira
```

```text
xenium_crc_oliveira: 924597 cells x 422 features
cell_id example: aaaaajbn-1
sections: 3
spatial: 924597 x 2
```

```bash
python scripts/load_dataset.py visiumhd_glioma_tang
```

```text
visiumhd_glioma_tang: 214010 cells x 18085 features
cell_id example: ID_100000
sections: 2
spatial: 214010 x 2
```

The `sections` line appears only for multi-section datasets.

A complete submission labels every row of the loaded matrix, which is `n_cells_matrix` in `datasets.csv`.

To read a source file directly, use the path in `matrix_path`:

| Source file                                   | One-line load                                                         | `cell_id` and coordinates                                                                                                  |
| --------------------------------------------- | --------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| 10x `*.h5`                                  | `adata = scanpy.read_10x_h5(path)`                                  | barcode; matching `cells.parquet` or `*cells.csv.gz` (`x_centroid`, `y_centroid`)                                    |
| Atera `cell_feature_matrix.zarr.zip`        | read with `anndata.read_zarr` after opening the zip as a zarr store | `obs["cell_id"]`, not the barcode index; `centroid_column`, `centroid_row`                                             |
| Visium HD `Ini_Rec_count_sc_seg_200G.Rdata` | in R, `load(path)`                                                  | `ini_count_200G` is `P174511`, `rec_count_200G` is `P179161`; rownames are `cell_id`; join `*_loc.csv` on `id` |
| Lung `data.zarr`                            | `anndata.read_zarr("<case>/data.zarr/tables/table")`                | `obs["cell_id"]`; matching `<case>_spatial_coords_um_pix_from_zarr.csv` (`x_centroid`, `y_centroid`)                 |
| CODEX `*.expression.csv`                    | `pandas.read_csv(path)`                                             | `CELL_ID`; matching `*.cell_data.csv` (`X`, `Y`)                                                                     |

`scanpy.read_10x_h5` keeps gene-expression features and drops control probes. For Oliveira CRC, load P1, P2 and P5 separately and keep `section_id`. For Janesick breast, load `rep1` and `rep2` separately and keep `section_id`. For lung fibrosis, load each of the 25 case folders and use the case folder name as `section_id`. For PDAC, load the 278 catalogue cores on coverslips `c001` and `c003`, and use the core folder name as `section_id`. For GIST, load the cores on coverslips `c009`, `c011` and `c013`, and use the core folder name as `section_id`. For HCC s4769, load the 36 catalogue regions listed in `matrix_path` and use the region folder name as `section_id`.

Join keys matter. On CODEX, HCC, lung, Janesick, Oliveira CRC, Visium HD glioma, Schürch and Hoefflin, `cell_id` is unique only inside one section or core. Schürch and Hoefflin use `tissue_id` as `section_id`.

## 🧬 Cell type hierarchy

Three nested levels, broad to fine: **5 L0 · 10 L1 · 22 L2** classes. Malignant cells are split by lineage: `Tumor` (epithelial), `Tumor_str` (stromal) and `Tumor_neural` (neural).

<div align="center">

<a href="figures/cell_type_hierarchy.png"><img src="figures/cell_type_hierarchy.png" width="620" alt="Cell type hierarchy"/></a>

</div>

The figure shows L1 `Tumor` as "Tumor_epi" — please write `Tumor` in your files. Full definitions: [`cell_type_hierarchy.csv`](cell_type_hierarchy.csv).

| L0          | L1           | L2                                                     |
| ----------- | ------------ | ------------------------------------------------------ |
| Epithelial  | Tumor        | DCIS, Tumor                                            |
| Epithelial  | Epithelial   | Alveolar, Epithelial, Injury_epithelial, Myoepithelial |
| Immune      | T_cell       | CD4_T, CD8_T, Tregs, NK                                |
| Immune      | B_Plasma     | B_cell, Plasma                                         |
| Immune      | Myeloid      | DC, Macrophage, Neutrophil                             |
| Stromal     | Tumor_str    | Tumor_str                                              |
| Stromal     | Stromal      | Fibroblast, Myofibroblast, Stromal                     |
| Endothelial | Endothelial  | Endothelial                                            |
| Neural      | Tumor_neural | Tumor_neural                                           |
| Neural      | Neural       | Neural                                                 |

### 📏 Rules

1. **Use the exact names** in `cell_type_hierarchy.csv`.
2. **Stop at the level you are sure of.** For a T cell you cannot split further, give L0 `Immune` and L1 `T_cell`, and leave L2 empty.
3. **If no class fits, use `Other`** in all three levels and write the cell type in `note` (e.g. pericyte, smooth muscle, mast cell, adipocyte).
4. **If the cell is low quality or unclear, use `Unknown`** in all three levels.
5. **Malignant cells follow lineage.** Carcinoma is `Tumor` (or `DCIS` in breast). GIST is `Tumor_str`. Glioma is `Tumor_neural`. Non-malignant neural cells, including oligodendrocytes, astrocytes and neurons, are `Neural`.

You can use any method and any marker list. A marker list is optional.

### 🔗 Reference atlases

The files in [references/](references/) are optional. Choose a hierarchy to trace a cell type, a crosswalk to look up Cell Ontology (CL) terms, or a workbook to compare an atlas with NucleiPheno.

| File               | PANGEA                                                                   | Pan-human Azimuth                                                                  |
| ------------------ | ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------- |
| Hierarchy (CSV)    | [197 labels](references/pangea_hierarchy.csv)                             | [398 paths](references/pan_human_azimuth_hierarchy.csv)                             |
| CL crosswalk (CSV) | [197 labels · draft](references/pangea-crosswalk.csv)                    | [446 labels · v1.1](references/pan-human-azimuth-crosswalk.csv)                    |
| Comparison (XLSX)  | [NucleiPheno vs PANGEA](references/NucleiPheno_vs_PANGEA_2026-12-22.xlsx) | [NucleiPheno vs Azimuth](references/NucleiPheno_vs_PanHumanAzimuth_2026-12-22.xlsx) |

#### PANGEA

[PANGEA](https://pangeapy.org/) covers 32 broad and 165 fine cell types across cancers, excluding malignant cells ([Nature Methods, 2026](https://www.nature.com/articles/s41592-026-03295-4)). Join the two CSVs on `Annotation_Label`. Some fine names recur under different broad classes.

**The PANGEA CL mappings are AI-generated drafts awaiting expert review.** The hierarchy flags 14 rows with `Needs_check = yes`. See `Mapping_note` for details.

#### Pan-human Azimuth

Several datasets include automatic `azimuth_*` annotations from Pan-human Azimuth ([bioRxiv, 2026](https://www.biorxiv.org/content/10.64898/2026.07.16.738997v1.full)).

- **Hierarchy.** The [panhumanpy 1.0.0](https://github.com/satijalab/panhumanpy) hierarchy contains 398 paths. Use `L1`–`L8` to follow a branch, or `azimuth_broad`, `azimuth_medium` and `azimuth_fine` for 13, 85 and 291 classes, respectively, including `Unassigned`.
- **Crosswalk.** The [HRA v1.1 crosswalk](https://apps.humanatlas.io/kg-explorer/ctann/pan-human-azimuth/v1.1) maps 446 labels (`Annotation_Label`) to 217 distinct CL IDs (`CL_ID`). Check `CL_Match` for the relationship. There are 192 exact, 253 narrow and 1 broad match.

## 📤 How to submit

Submit one CSV per dataset, named `<dataset_id>__<your_name>.csv`. Also send a short method note with:

- the track: `human-agent` or `full-ai-agent`
- the method
- the marker list, if you used one

Send the files to Lingyu Li ([lingyuli@hku.hk](mailto:lingyuli@hku.hk)) and Yuanhua Huang ([yuanhua@hku.hk](mailto:yuanhua@hku.hk)).

| Column                 | Required                                    | Content                                                                                      |
| ---------------------- | ------------------------------------------- | -------------------------------------------------------------------------------------------- |
| `section_id`         | when `join_key` is `section_id+cell_id` | Unchanged section or core ID. Use `tissue_id` as `section_id` for Schürch and Hoefflin. |
| `cell_id`            | yes                                         | Unchanged from the matrix                                                                    |
| `L0`, `L1`, `L2` | yes                                         | Broad, coarse and fine labels. L1 and L2 can be empty.                                       |
| `confidence`         | no                                          | 0 to 1                                                                                       |
| `note`               | no                                          | Free text, e.g. the cell type behind `Other`                                               |

```csv
cell_id,L0,L1,L2,confidence,note
cell_0001,Immune,T_cell,Tregs,0.9,
cell_0002,Immune,T_cell,,0.6,CD4 or CD8 unclear
cell_0003,Other,Other,Other,0.8,pericyte
```

For a multi-section dataset, `section_id` must identify one section or core. For the s1167 TMA, a coverslip such as `c009` holds many cores, so give the core folder name, not the coverslip:

```csv
section_id,cell_id,L0,L1,L2,confidence,note
Charvill-94_c009_v001_r001_reg001,12,Stromal,Tumor_str,Tumor_str,0.85,
```

A submission covers every cell in the matrix (`n_cells_matrix`), keeps the join keys unchanged, and uses accepted names.

## 🏅 Scoring

Submissions are ranked on a hidden subset of cells labelled by experts (the gold labels). At least two experts label each gold cell independently, and a third review settles disagreements. The gold cells are not disclosed. The labels already supplied with a dataset are hints, not the ranking truth.

| Score | When (per gold cell)                           |
| ----: | ---------------------------------------------- |
|     1 | Matches gold at its deepest level              |
|   0.5 | Gold has L2: L1 correct, L2 empty or wrong     |
|     0 | L1 is wrong                                    |
|     0 | Stops at L0 when gold is finer                 |
|     0 | `Unknown` or `Other` for a clear gold type |

- **Dataset score:** the mean score over its gold cells.
- **Leaderboard:** the mean dataset score over Priority A datasets, with equal weight per dataset. A Priority A dataset with no submission scores 0.
- `confidence` is not used in the ranking.

## 📊 After submission

We collect the annotation files and use them to build the labelled corpus. Every valid submission will be credited by track and method. A dataset paper may follow to recognise those contributions.

## 📅 Timeline

1. Publish the dataset list, hierarchy and submission format.
2. Load the 11 Priority A matrices from the paths in `datasets.csv`.
3. **6 January 2027:** first checkpoint. Submissions received by this date are scored.
4. **13 January 2027:** second checkpoint. Submissions received by this date are scored.
5. **31 March 2027:** final submission deadline.
6. Build the labelled corpus toward 10 million cells.

## 📄 Data use

Each dataset keeps the licence and citation terms of its source (see `source` in `datasets.csv`). The s1167 data (`codex_pdac_s1167` and `codex_gist_s1167`) were provided by [Dr. Zhenqin Wu](https://www.ai.hku.hk/people/academic-staff/zqwu/). Large matrices stay on the lab server and are not stored in this repository. Paths for lab members are in `datasets.csv`. Please cite the original dataset sources. By submitting, you allow us to credit your track and method.

## 📬 Contact

Dr. [Lingyu Li](mailto:lingyuli@hku.hk), Dr. [Yuanhua Huang](mailto:yuanhua@hku.hk) from [StatBiomed](https://statbiomed.github.io/) Lab.
