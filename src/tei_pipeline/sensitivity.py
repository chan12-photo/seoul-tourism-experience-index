from collections.abc import Sequence

import numpy as np
import pandas as pd

from .scoring import minmax, zscore

SCALINGS = {
    "none": lambda s: s.astype(float),
    "zscore": zscore,
    "minmax": minmax,
    "rank": lambda s: s.rank(),
}


def hidden_potential(supply: pd.Series, demand: pd.Series) -> pd.Series:
    """Fourth quadrant: supply at or above its median, demand below its median."""
    return (supply >= supply.median()) & (demand < demand.median())


def supply_variants(frame: pd.DataFrame, axes: Sequence[str]) -> dict[str, pd.Series]:
    """Combine the axis scores under each scaling, then again without each axis in turn."""
    scaled = {name: frame[list(axes)].apply(scale) for name, scale in SCALINGS.items()}
    variants = {name: values.mean(axis=1) for name, values in scaled.items()}
    for name in ("none", "zscore"):
        for axis in axes:
            variants[f"{name} without {axis}"] = scaled[name].drop(columns=axis).mean(axis=1)
    return variants


def sensitivity_table(
    frame: pd.DataFrame, axes: Sequence[str], demand: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return one summary row per variant, and fourth-quadrant membership per input row."""
    variants = supply_variants(frame, axes)
    members = pd.DataFrame({k: hidden_potential(x, frame[demand]) for k, x in variants.items()})
    summary = pd.DataFrame(
        {
            "pearson_r": {
                k: float(np.corrcoef(x, frame[demand])[0, 1]) for k, x in variants.items()
            },
            "quadrant_4": members.sum(),
            "shared_with_original": members.apply(
                lambda column: int((column & members["none"]).sum())
            ),
        }
    )
    return summary, members
