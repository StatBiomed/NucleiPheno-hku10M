#!/usr/bin/env python3
"""Load one ready dataset as AnnData.

The matrix path comes from datasets.csv column matrix_path. The returned
object is cells x features, with cell_id in obs and coordinates in
obsm["spatial"]. Multi-section datasets also carry section_id.
A dataset loads when matrix_status is ready.

Usage, from the repository root:
    python scripts/load_dataset.py xenium_pancreas

    import sys
    sys.path.insert(0, "scripts")
    from load_dataset import load_dataset
    adata = load_dataset("xenium_pancreas")
"""

from __future__ import annotations

import argparse
import csv
import glob
import subprocess
import tempfile
import warnings
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import scanpy as sc
import zarr
from scipy.io import mmread

ROOT = Path(__file__).resolve().parents[1]  # repository root; this file is in scripts/
CATALOGUE = ROOT / "datasets.csv"


def _unique_names(names) -> pd.Index:
    names = pd.Index(names).astype(str)
    if names.is_unique:
        return names
    seen = {}
    out = []
    for name in names:
        if name not in seen:
            seen[name] = 0
            out.append(name)
        else:
            seen[name] += 1
            out.append(f"{name}-{seen[name]}")
    return pd.Index(out)


def _catalogue_row(dataset_id: str) -> dict:
    with CATALOGUE.open(newline="") as fh:
        for row in csv.DictReader(fh):
            if row["dataset_id"] == dataset_id:
                return row
    raise KeyError(f"{dataset_id} is not in {CATALOGUE.name}")


def _split_matrix_path(matrix_path: str) -> list[tuple[str | None, str]]:
    parts = []
    for item in matrix_path.split(";"):
        item = item.strip()
        if not item:
            continue
        if "=" in item and not item.startswith("/"):
            section_id, path = item.split("=", 1)
            parts.append((section_id.strip(), path.strip()))
        else:
            parts.append((None, item))
    return parts


def _attach_spatial(adata: ad.AnnData, cells: pd.DataFrame, x_col: str, y_col: str) -> ad.AnnData:
    cells = cells.copy()
    cells["cell_id"] = cells["cell_id"].astype(str)
    cells = cells.drop_duplicates("cell_id").set_index("cell_id")
    missing = adata.obs_names.difference(cells.index)
    if len(missing):
        raise ValueError(f"{len(missing)} matrix cells have no coordinates")
    cells = cells.loc[adata.obs_names]
    adata.obs["cell_id"] = adata.obs_names.astype(str)
    adata.obsm["spatial"] = cells[[x_col, y_col]].to_numpy(dtype=float)
    return adata


def _load_10x_h5(matrix_path: Path) -> ad.AnnData:
    adata = sc.read_10x_h5(matrix_path)
    adata.var_names_make_unique()
    adata.obs_names = adata.obs_names.astype(str)
    coord_path = matrix_path.with_name("cells.parquet")
    if coord_path.exists():
        cells = pd.read_parquet(coord_path)
    else:
        parquet_matches = sorted(matrix_path.parent.glob("*cells.parquet"))
        csv_matches = sorted(matrix_path.parent.glob("*cells.csv.gz"))
        if len(parquet_matches) == 1:
            cells = pd.read_parquet(parquet_matches[0])
        elif len(csv_matches) == 1:
            cells = pd.read_csv(csv_matches[0])
        else:
            raise FileNotFoundError(f"No cells.parquet or cells.csv.gz beside {matrix_path}")
    return _attach_spatial(adata, cells, "x_centroid", "y_centroid")


def _load_atera_zarr(matrix_path: Path) -> ad.AnnData:
    store = zarr.storage.ZipStore(str(matrix_path), mode="r")
    try:
        adata = ad.read_zarr(store)
    finally:
        store.close()
    if "feature_type" in adata.var.columns:
        adata = adata[:, adata.var["feature_type"].astype(str) == "Gene Expression"].copy()
    if "feature_name" in adata.var.columns:
        adata.var_names = adata.var["feature_name"].astype(str)
        adata.var_names_make_unique()
    cell_id = adata.obs["cell_id"].astype(str)
    adata.obs["barcode"] = adata.obs_names.astype(str)
    adata.obs["cell_id"] = cell_id.to_numpy()
    adata.obs_names = pd.Index(cell_id, name=None)
    adata.obsm["spatial"] = adata.obs[["centroid_column", "centroid_row"]].to_numpy(dtype=float)
    drop = [c for c in adata.obs.columns if c.startswith("azimuth_") or c.startswith("leiden_")]
    adata.obs = adata.obs.drop(columns=drop)
    return adata


def _codex_frame(expr_path: Path, section_id: str) -> pd.DataFrame:
    expr = pd.read_csv(expr_path)
    coord = pd.read_csv(expr_path.with_name(f"{section_id}.cell_data.csv"))
    expr["CELL_ID"] = expr["CELL_ID"].astype(str)
    coord["CELL_ID"] = coord["CELL_ID"].astype(str)
    expr = expr.merge(coord, on="CELL_ID", how="left", validate="one_to_one")
    if expr[["X", "Y"]].isna().any().any():
        raise ValueError(f"Missing coordinates in {section_id}")
    expr.insert(0, "section_id", section_id)
    return expr


def _codex_adata(frames: list[pd.DataFrame]) -> ad.AnnData:
    table = pd.concat(frames, ignore_index=True)
    marker_cols = [c for c in table.columns if c not in {"section_id", "CELL_ID", "X", "Y"}]
    obs = pd.DataFrame(
        {
            "section_id": table["section_id"].astype(str),
            "cell_id": table["CELL_ID"].astype(str),
        }
    )
    obs.index = obs["section_id"] + ":" + obs["cell_id"]
    adata = ad.AnnData(
        X=table[marker_cols].to_numpy(dtype=np.float32),
        obs=obs,
        var=pd.DataFrame(index=pd.Index(marker_cols, name="marker")),
    )
    adata.obsm["spatial"] = table[["X", "Y"]].to_numpy(dtype=float)
    return adata


def _load_codex_glob(pattern: str, annotated_only: bool = False) -> ad.AnnData:
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(pattern)
    frames = []
    for expr_path in files:
        expr_path = Path(expr_path)
        section_id = expr_path.parent.name
        if annotated_only and not list(expr_path.parent.glob("*.cell_types.csv")):
            continue
        frames.append(_codex_frame(expr_path, section_id))
    if not frames:
        raise FileNotFoundError(f"No catalogue cores matched {pattern}")
    return _codex_adata(frames)


def _load_codex_sections(matrix_path: str) -> ad.AnnData:
    frames = []
    for section_id, path in _split_matrix_path(matrix_path):
        if not section_id:
            raise ValueError(f"Multi-section CODEX path needs section_id=path: {path}")
        frames.append(_codex_frame(Path(path), section_id))
    if not frames:
        raise FileNotFoundError(matrix_path)
    return _codex_adata(frames)


def _read_visium_section(rdata: Path, object_name: str, coord_name: str, section_id: str) -> ad.AnnData:
    with tempfile.TemporaryDirectory(prefix="nucleipheno_visium_") as tmp:
        tmp_path = Path(tmp)
        script = f"""
        suppressPackageStartupMessages(library(Matrix))
        invisible(load({rdata.as_posix()!r}))
        mat <- t({object_name})
        Matrix::writeMM(mat, {str(tmp_path / "matrix.mtx")!r})
        writeLines(colnames(mat), {str(tmp_path / "barcodes.tsv")!r})
        writeLines(rownames(mat), {str(tmp_path / "genes.tsv")!r})
        """
        subprocess.run(["Rscript", "-e", script], check=True, stdout=subprocess.DEVNULL)
        matrix = mmread(tmp_path / "matrix.mtx").tocsr().T
        barcodes = pd.read_csv(tmp_path / "barcodes.tsv", header=None)[0].astype(str)
        genes = _unique_names(pd.read_csv(tmp_path / "genes.tsv", header=None)[0].astype(str))
    coords = pd.read_csv(rdata.with_name(coord_name))
    coords["id"] = coords["id"].astype(str)
    coords = coords.set_index("id").loc[barcodes]
    obs = pd.DataFrame({"section_id": section_id, "cell_id": barcodes.to_numpy()})
    obs.index = section_id + ":" + obs["cell_id"]
    obs.index.name = None  # a name equal to the cell_id column corrupts the index in h5ad
    adata = ad.AnnData(X=matrix, obs=obs, var=pd.DataFrame(index=pd.Index(genes, name="gene")))
    adata.obsm["spatial"] = coords[["x", "y"]].to_numpy(dtype=float)
    return adata


def _load_multi_h5(matrix_path: str) -> ad.AnnData:
    parts = []
    for section_id, path in _split_matrix_path(matrix_path):
        if not section_id:
            raise ValueError(f"Multi-section h5 path needs section_id=path: {path}")
        one = _load_10x_h5(Path(path))
        one.obs["section_id"] = section_id
        one.obs["cell_id"] = one.obs_names.astype(str)
        one.obs_names = section_id + ":" + one.obs["cell_id"]
        one.obs_names.name = None  # see _read_visium_section
        parts.append(one)
    return _concat_sections(parts)


def _load_lung_section(zarr_path: Path, section_id: str) -> ad.AnnData:
    table = zarr_path / "tables" / "table"
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Transforming to str index.")
        adata = ad.read_zarr(table)
    if "feature_types" in adata.var.columns:
        adata = adata[:, adata.var["feature_types"].astype(str) == "Gene Expression"].copy()
    cell_id = adata.obs["cell_id"].astype(str)
    coord_path = zarr_path.parent / f"{section_id}_spatial_coords_um_pix_from_zarr.csv"
    coords = pd.read_csv(coord_path)
    coords["cell_id"] = coords["cell_id"].astype(str)
    coords = coords.drop_duplicates("cell_id").set_index("cell_id")
    missing = pd.Index(cell_id).difference(coords.index)
    if len(missing):
        raise ValueError(f"{len(missing)} matrix cells have no coordinates in {section_id}")
    coords = coords.loc[cell_id]
    obs = pd.DataFrame({"section_id": section_id, "cell_id": cell_id.to_numpy()})
    obs.index = section_id + ":" + obs["cell_id"]
    out = ad.AnnData(X=adata.X, obs=obs, var=adata.var.copy())
    out.obs_names.name = None
    out.var_names = adata.var_names.astype(str)
    out.var_names_make_unique()
    out.obsm["spatial"] = coords[["x_centroid", "y_centroid"]].to_numpy(dtype=float)
    return out


def _concat_sections(adatas: list[ad.AnnData]) -> ad.AnnData:
    if len(adatas) == 1:
        return adatas[0]
    return ad.concat(adatas, join="outer", merge="same", index_unique=None)


def load_dataset(dataset_id: str) -> ad.AnnData:
    """Load one ready dataset listed in datasets.csv."""
    row = _catalogue_row(dataset_id)
    if row["matrix_status"] != "ready":
        raise ValueError(f"{dataset_id} matrix is not ready: {row['matrix_status']}")
    matrix_path = row["matrix_path"]
    if not matrix_path:
        raise ValueError(f"{dataset_id} has no matrix_path in {CATALOGUE.name}")

    if dataset_id == "visiumhd_glioma_tang":
        rdata = Path(matrix_path)
        parts = [
            _read_visium_section(rdata, "ini_count_200G", "P174511_2_3_loc.csv", "P174511"),
            _read_visium_section(rdata, "rec_count_200G", "P179161_4_3_loc.csv", "P179161"),
        ]
        adata = _concat_sections(parts)
    elif dataset_id == "codex_pdac_s1167":
        parts = [_load_codex_glob(path, annotated_only=True) for _, path in _split_matrix_path(matrix_path)]
        adata = _concat_sections(parts)
    elif dataset_id == "codex_gist_s1167":
        parts = [_load_codex_glob(path) for _, path in _split_matrix_path(matrix_path)]
        adata = _concat_sections(parts)
    elif dataset_id == "codex_hcc_s4769":
        adata = _load_codex_sections(matrix_path)
    elif dataset_id in {"xenium_crc_oliveira", "xenium_breast_janesick"}:
        adata = _load_multi_h5(matrix_path)
    elif dataset_id == "xenium_lung_fibrosis":
        parts = [
            _load_lung_section(Path(path), section_id)
            for section_id, path in _split_matrix_path(matrix_path)
        ]
        adata = _concat_sections(parts)
    elif matrix_path.endswith(".zarr.zip"):
        adata = _load_atera_zarr(Path(matrix_path))
    elif matrix_path.endswith(".h5"):
        adata = _load_10x_h5(Path(matrix_path))
    else:
        raise ValueError(f"Do not know how to load {dataset_id}: {matrix_path}")

    expected = row.get("n_cells_matrix") or ""
    if expected and adata.n_obs != int(expected):
        raise ValueError(f"{dataset_id} loaded {adata.n_obs} cells, catalogue n_cells_matrix is {expected}")
    if "spatial" not in adata.obsm:
        raise ValueError(f"{dataset_id} loaded without coordinates")
    adata.uns["dataset_id"] = dataset_id
    adata.uns["join_key"] = row["join_key"]
    return adata


def main() -> None:
    parser = argparse.ArgumentParser(description="Load one ready dataset and print its shape.")
    parser.add_argument("dataset_id")
    args = parser.parse_args()
    adata = load_dataset(args.dataset_id)
    spatial = adata.obsm["spatial"]
    print(f"{args.dataset_id}: {adata.n_obs} cells x {adata.n_vars} features")
    print(f"cell_id example: {adata.obs['cell_id'].iloc[0]}")
    if "section_id" in adata.obs.columns:
        print("sections:", adata.obs["section_id"].nunique())
    print(f"spatial: {spatial.shape[0]} x {spatial.shape[1]}")


if __name__ == "__main__":
    main()
