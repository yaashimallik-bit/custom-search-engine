from pathlib import Path

import pytest

from market_basket_analysis import AnalysisConfig, load_transactions


def test_load_transactions_strips_blanks_and_deduplicates(tmp_path: Path) -> None:
    source = tmp_path / "transactions.csv"
    source.write_text(
        "milk, bread, milk,\n\n eggs , bread\n",
        encoding="utf-8",
    )

    assert load_transactions(source) == [["milk", "bread"], ["eggs", "bread"]]


def test_load_transactions_rejects_empty_input(tmp_path: Path) -> None:
    source = tmp_path / "empty.csv"
    source.write_text("\n, ,\n", encoding="utf-8")

    with pytest.raises(ValueError, match="No non-empty transactions"):
        load_transactions(source)


@pytest.mark.parametrize(
    "config",
    [
        AnalysisConfig(min_support=0),
        AnalysisConfig(min_support=1.1),
        AnalysisConfig(multi_item_support=-0.1),
        AnalysisConfig(min_lift=-1),
        AnalysisConfig(top_items=0),
        AnalysisConfig(top_rules=0),
    ],
)
def test_config_validation_rejects_invalid_values(config: AnalysisConfig) -> None:
    with pytest.raises(ValueError):
        config.validate()


def test_end_to_end_analysis_and_export(tmp_path: Path) -> None:
    pytest.importorskip("mlxtend")

    from market_basket_analysis import analyze_transactions, export_results

    transactions = [
        ["milk", "bread"],
        ["milk", "bread"],
        ["milk", "butter"],
        ["bread", "butter"],
    ]
    config = AnalysisConfig(
        min_support=0.25,
        multi_item_support=0.25,
        min_lift=0.0,
        top_items=3,
        top_rules=5,
    )

    results = analyze_transactions(transactions, config)
    assert results.summary["transactions"] == 4
    assert results.summary["unique_items"] == 3
    assert not results.frequent_itemsets.empty
    assert not results.association_rules.empty

    exported = export_results(results, tmp_path / "out")
    assert len(exported) == 8
    assert (tmp_path / "out" / "summary.json").is_file()
    assert (tmp_path / "out" / "top_rules_by_confidence.csv").is_file()
