# Validation Record

Validation was performed against the prepared repository before packaging.

## Static compilation

```bash
python3 -m compileall -q .
```

Result: **PASS**

## Unit tests without locally installed mlxtend

```bash
pytest -q
```

Result:

```text
8 passed, 1 skipped
```

The end-to-end mining test is intentionally skipped when `mlxtend` is not installed.

## Unit tests with mlxtend 0.25.0

```bash
PYTHONPATH=/mnt/data/mlxtend_tmp pytest -q
```

Result:

```text
9 passed
```

## Market basket functional smoke test

```bash
PYTHONPATH=/mnt/data/mlxtend_tmp python3 market_basket_analysis.py \
  examples/groceries_sample.csv \
  --min-support 0.20 \
  --multi-item-support 0.20 \
  --output-dir /mnt/data/mb_smoke
```

Result: **PASS**

Summary:

```json
{
  "association_rules": 16,
  "frequent_itemsets": 12,
  "frequent_multi_itemsets": 6,
  "frequent_pairs": 5,
  "minimum_lift_exclusive": 1.0,
  "minimum_support": 0.2,
  "multi_item_support": 0.2,
  "positive_lift_rules": 14,
  "transactions": 10,
  "unique_items": 8
}
```

Generated files:

```text
association_rules.csv
frequent_itemsets.csv
frequent_multi_itemsets.csv
frequent_pairs.csv
positive_lift_rules.csv
summary.json
top_rules_by_confidence.csv
top_selling_items.csv
```

## Not executed

The semantic-search OpenAI/Qdrant integration was not executed because validation would require a user-owned OpenAI API key and a running Qdrant service. Its source was compiled successfully and remains unchanged except for reusing `VECTOR_SIZE` from `config.py`.
