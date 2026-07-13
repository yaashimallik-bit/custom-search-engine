# Changelog

## Unreleased

### Added

- `market_basket_analysis.py` standalone Apriori and association-rule CLI.
- CSV and JSON result exports.
- Sample grocery transaction data.
- Unit tests for transaction loading and threshold validation.
- GitHub Actions compile/test workflow.
- Docker Compose configuration for local Qdrant.
- `.env.example` and development requirements.

### Changed

- Expanded `README.md` with both architecture flows, installation, usage, metrics, validation, and publishing instructions.
- Normalized `requirements.txt` from UTF-16 to UTF-8.
- Guarded `pywin32` with a Windows-only platform marker.
- Added `pandas` and `mlxtend` runtime dependencies.
- Reused `VECTOR_SIZE` from `config.py` in `main.py`.
