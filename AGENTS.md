# Repository Guidelines

## Project Structure & Module Organization

This project converts financial transaction exports (CSV and PDF) into QIF format for import into Quicken.

- `src/` — Python source code. Shared utilities live in `common.py`. Each converter is a standalone script named `convert-<institution>.py`.
- `input/` — Raw financial exports (CSV, PDF) and configuration files (`mappings.csv`, `payee-mappings.json`).
- `output/` — Generated `.QIF` (and `.QDF`) files. Outputs are named `<timestamp>-<SOURCE>.QIF` and are git-ignored.
- `samples/` — Example inputs and outputs for reference.
- `build.sh` — Builds the Docker image.
- `run_conversion.sh` — Runs a converter inside Docker.
- `Dockerfile` — Python 3.12-slim image with `pdfplumber` installed.

## Build, Test, and Development Commands

### Docker workflow (recommended)

```bash
./build.sh                                    # builds csv-to-qif:latest
./run_conversion.sh wex input/sample.csv      # runs the WEX converter
```

Supported conversion types: `bell`, `bestbuy`, `capitalgroup`, `cbcc`, `wex`.

### Local development

```bash
pip install pdfplumber
python src/convert-wex.py input/sample.csv    # runs a converter directly
```

## Coding Style & Naming Conventions

- Python uses **2-space indentation**.
- Converter scripts follow the pattern `convert-<institution>.py` and each imports helpers via `from common import *`.
- Shell scripts use Bash (`#!/bin/bash`) and are named with a `.sh` extension.
- No linter or formatter is currently configured; keep changes consistent with existing files.
- Variable and function names use snake_case.

## Testing Guidelines

The test suite uses Python 3 stdlib `unittest`. Run all tests from the repo root:

```bash
python3 -m unittest discover -s tests -v
```

Test files live in `tests/`. Each converter should have a matching test module (e.g. `test_convert_bell.py`). New test files use `importlib.util.spec_from_file_location` to load converter scripts whose filenames contain hyphens.

When adding converters, also verify output by:

1. Running the conversion (via Docker or locally).
2. Comparing the generated `.QIF` against a sample in `samples/`.
3. Confirming the output imports correctly in Quicken.

## Commit & Pull Request Guidelines

- Commit messages are informal and descriptive (e.g., "Added in converter for bestbuy csv export").
- Group related changes into a single commit when possible.
- Do not commit generated `.QIF`, `.QDF`, `.pdf`, or `.csv` files — they are git-ignored.
- When adding a new converter, update `run_conversion.sh` to include the new conversion type.
