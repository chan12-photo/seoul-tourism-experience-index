import pandas as pd

from tei_pipeline.sensitivity import hidden_potential, sensitivity_table, supply_variants

AXES = ["A", "B"]


def sample() -> pd.DataFrame:
    # Row 0 is high only on A, whose spread is far larger than B's.
    return pd.DataFrame(
        {"A": [90.0, 10.0, 20.0, 0.0], "B": [0.0, 0.9, 1.0, 0.8], "Y": [1.0, 2.0, 3.0, 4.0]}
    )


def test_quadrant_uses_medians_with_supply_ties_included() -> None:
    supply = pd.Series([1.0, 2.0, 3.0])
    demand = pd.Series([1.0, 1.0, 2.0])
    assert hidden_potential(supply, demand).tolist() == [False, False, False]
    assert hidden_potential(supply, pd.Series([3.0, 1.0, 2.0])).tolist() == [False, True, False]


def test_unscaled_mean_follows_the_axis_with_the_largest_spread() -> None:
    variants = supply_variants(sample(), AXES)
    assert variants["none"].idxmax() == 0
    assert variants["zscore"].idxmax() == 2


def test_table_reports_every_variant_and_overlap() -> None:
    summary, members = sensitivity_table(sample(), AXES, "Y")
    assert len(summary) == 4 + 2 * len(AXES)
    assert summary.loc["none", "shared_with_original"] == summary.loc["none", "quadrant_4"]
    assert bool(members.loc[0, "none"])
    assert not members.loc[0, "none without A"]
