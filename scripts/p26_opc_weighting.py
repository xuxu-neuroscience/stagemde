# -*- coding: utf-8 -*-
"""Cell-weighted OPC share by stage, to show it is a weighting artefact of the donor-level null."""
import os

import pandas as pd

META = os.path.join(os.environ.get("MS_ANALYSIS") or os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "MS", "analysis")),
    "wm_all_cells_meta.csv")
d = pd.read_csv(META, usecols=["individual_id_anon", "lesion_type", "type_broad"])
d["is_opc"] = d["type_broad"].isin(["OPCs + COPs"]).astype(int)

cell = d.groupby("lesion_type").agg(cells=("is_opc", "size"), opc=("is_opc", "sum"))
cell["cell_weighted"] = cell["opc"] / cell["cells"]

g = d.groupby(["individual_id_anon", "lesion_type"]).agg(n=("is_opc", "size"), opc=("is_opc", "sum")).reset_index()
g["frac"] = g["opc"] / g["n"]
donor = g.groupby("lesion_type")["frac"].agg(["size", "mean"]).rename(columns={"size": "donors", "mean": "donor_level"})

out = cell.join(donor, how="outer")
order = ["WM", "NAWM", "AL", "CAL", "CIL", "RL"]
out = out.loc[[o for o in order if o in out.index]]
out["ratio"] = out["cell_weighted"] / out["donor_level"]
print(out.round(4).to_string())
out.round(6).to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data",
                                 "p26_opc_weighting.tsv"), sep="\t", encoding="utf-8-sig")
print("\nwrote data/p26_opc_weighting.tsv")
