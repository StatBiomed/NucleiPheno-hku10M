#!/usr/bin/env python3
"""Export a 10x imaging-platform dataset (Atera WTA, Xenium, Xenium Prime 5K)
to the shared .h5ad format: cell_id as obs_names, coordinates in obsm["spatial"],
and (optionally) L0/L1/L2 labels joined in from a mapping CSV.

Atera WTA, Xenium and Xenium Prime 5K all write the same "outs" layout
(cell_feature_matrix.h5 or cell_feature_matrix.zarr.zip + cells.parquet/cells.csv.gz),
so one reader covers all of them. CODEX (protein intensity) needs a separate script
and is not handled here.

This has not been run against real data yet: the source files live on a host this
session cannot reach. Paths are never hardcoded here (datasets.csv had its
source_path_on_server column removed before this repo went public) -- point
--outs-dir / --label-csv at your own copies, or fill in scripts/local_paths.yaml
(gitignored) and use --dataset-id to look paths up from there.

Usage:
    # explicit paths
    python export_to_h5ad.py \
        --dataset-id atera_breast_dcis \
        --outs-dir /path/to/Atera/BRCA/outs \
        --label-csv /path/to/Atera/BRCA/validation/hist2pheno_labels.csv \
        --label-join-col cell_group \
        --output exports/atera_breast_dcis.h5ad

    # paths from scripts/local_paths.yaml
    python export_to_h5ad.py --dataset-id atera_cervix_scc \
        --output exports/atera_cervix_scc.h5ad
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LABEL_COLS = ["L0", "L1", "L2"]


def load_local_paths(dataset_id: str, config_path: Path) -> dict:
    """Look up outs_dir / label_csv / label_join_col for dataset_id in a local,
    untracked YAML file (see scripts/local_paths.example.yaml for the format)."""
    if not config_path.exists():
        raise FileNotFoundError(
            f"{config_path} not found. Copy scripts/local_paths.example.yaml to "
            f"{config_path.name} and fill in your real paths, or pass --outs-dir "
            "directly."
        )
    import yaml  # local import: only needed for this lookup path

    with open(config_path) as f:
        cfg = yaml.safe_load(f) or {}
    entry = cfg.get(dataset_id)
    if entry is None:
        raise KeyError(f"No entry for '{dataset_id}' in {config_path}")
    return entry


def read_10x_imaging_outs(outs_dir: Path):
    """Read a Xenium-family 'outs' directory into an AnnData.

    Tries squidpy's Xenium reader first (handles cell_feature_matrix.zarr.zip and
    cells.parquet, and sets obs_names to cell_id). Falls back to a manual
    h5 + parquet/csv read if squidpy is not available or the layout is the plain
    CellRanger-style h5 + csv.gz variant.
    """
    try:
        import squidpy as sq

        adata = sq.read.xenium(str(outs_dir))
        # squidpy names obs by a running integer by default in some versions;
        # make sure cell_id (if present as a column) is used as obs_names, since
        # cell_id must not change -- it is what links a label back to the H&E.
        if "cell_id" in adata.obs.columns:
            adata.obs_names = adata.obs["cell_id"].astype(str)
        return adata
    except ImportError:
        pass
    except Exception as exc:  # layout squidpy didn't expect
        print(f"squidpy.read.xenium failed ({exc}); falling back to manual read", file=sys.stderr)

    return _read_10x_imaging_outs_manual(outs_dir)


def _read_10x_imaging_outs_manual(outs_dir: Path):
    import anndata as ad
    import h5py
    import scipy.sparse as sp

    h5_path = outs_dir / "cell_feature_matrix.h5"
    if not h5_path.exists():
        raise FileNotFoundError(
            f"Expected {h5_path}. If this dataset only ships cell_feature_matrix.zarr.zip, "
            "install squidpy so sq.read.xenium can read it directly."
        )

    with h5py.File(h5_path, "r") as f:
        group = f["matrix"]
        data = group["data"][:]
        indices = group["indices"][:]
        indptr = group["indptr"][:]
        shape = group["shape"][:]
        barcodes = group["barcodes"][:].astype(str)
        feature_names = group["features"]["name"][:].astype(str)

    # CellRanger-style h5 stores features x cells; transpose to cells x features
    X = sp.csc_matrix((data, indices, indptr), shape=tuple(shape)).T.tocsr()

    cells_path = outs_dir / "cells.parquet"
    if cells_path.exists():
        cells = pd.read_parquet(cells_path)
    else:
        cells_path = outs_dir / "cells.csv.gz"
        cells = pd.read_csv(cells_path)
    cells = cells.set_index("cell_id").loc[barcodes]

    adata = ad.AnnData(
        X=X,
        obs=pd.DataFrame(index=barcodes),
        var=pd.DataFrame(index=feature_names),
    )
    adata.obsm["spatial"] = cells[["x_centroid", "y_centroid"]].to_numpy()
    return adata


def attach_labels(adata, label_csv: Path, join_col: str | None):
    """Join L0/L1/L2 from a mapping CSV onto adata.obs.

    join_col is the column shared between the label CSV and adata.obs (e.g. the
    10x cell group / cluster id used upstream to assign L0/L1/L2). If join_col is
    None, the label CSV is assumed to be keyed on cell_id directly.
    """
    labels = pd.read_csv(label_csv)
    missing = [c for c in LABEL_COLS if c not in labels.columns]
    if missing:
        raise ValueError(
            f"{label_csv} is missing columns {missing}; expected L0/L1/L2 "
            "(broad/coarse/fine), per the repo's renamed hierarchy levels."
        )

    if join_col is None:
        if "cell_id" not in labels.columns:
            raise ValueError(f"{label_csv} has no cell_id column and no --label-join-col given")
        labels = labels.set_index("cell_id")
        for col in LABEL_COLS:
            adata.obs[col] = labels[col].reindex(adata.obs_names)
    else:
        if join_col not in adata.obs.columns:
            raise ValueError(
                f"--label-join-col '{join_col}' not found in the matrix's obs columns "
                f"({list(adata.obs.columns)}); check the 10x cell-group column name."
            )
        labels = labels.drop_duplicates(subset=join_col).set_index(join_col)
        for col in LABEL_COLS:
            adata.obs[col] = adata.obs[join_col].map(labels[col])

    n_unlabelled = adata.obs[LABEL_COLS[0]].isna().sum()
    if n_unlabelled:
        print(f"warning: {n_unlabelled}/{adata.n_obs} cells have no label after the join", file=sys.stderr)

    return adata


def export(dataset_id: str, outs_dir: Path, label_csv: Path | None, label_join_col: str | None, output: Path):
    adata = read_10x_imaging_outs(outs_dir)
    adata.obs["dataset_id"] = dataset_id

    if label_csv is not None:
        adata = attach_labels(adata, label_csv, label_join_col)

    assert "spatial" in adata.obsm, "no cell coordinates found"
    assert adata.obs_names.is_unique, "cell_id is not unique -- must not happen, it is the join key to the H&E"

    output.parent.mkdir(parents=True, exist_ok=True)
    adata.write_h5ad(output)
    print(f"wrote {output}: {adata.n_obs} cells x {adata.n_vars} features")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dataset-id", required=True, help="dataset_id from datasets.csv")
    p.add_argument("--outs-dir", type=Path, help="10x 'outs' directory (overrides local_paths.yaml)")
    p.add_argument("--label-csv", type=Path, help="L0/L1/L2 label mapping CSV (overrides local_paths.yaml)")
    p.add_argument("--label-join-col", help="obs column to join the label CSV on; omit if the CSV is keyed on cell_id")
    p.add_argument("--output", type=Path, required=True, help="output .h5ad path")
    p.add_argument(
        "--local-paths",
        type=Path,
        default=Path(__file__).parent / "local_paths.yaml",
        help="fallback path lookup file (gitignored)",
    )
    args = p.parse_args()

    outs_dir, label_csv, label_join_col = args.outs_dir, args.label_csv, args.label_join_col
    if outs_dir is None:
        entry = load_local_paths(args.dataset_id, args.local_paths)
        outs_dir = Path(entry["outs_dir"])
        label_csv = label_csv or (Path(entry["label_csv"]) if entry.get("label_csv") else None)
        label_join_col = label_join_col or entry.get("label_join_col")

    export(args.dataset_id, outs_dir, label_csv, label_join_col, args.output)


if __name__ == "__main__":
    main()
