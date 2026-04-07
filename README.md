# AI-Driven Digital Comparative Advantage Trade Study

This repository contains curated reproducibility materials for the study "AI-Driven Digital Comparative Advantage and International Trade Pattern Reconstruction: An Empirical Study Based on a Spatial Gravity Model."

The public version has been reorganized from an internal competition workspace. Duplicate submission files, archives, templates, and personal team metadata were removed to keep the repository focused on reusable research assets.

## Repository Layout

- `src/`: core scripts for regression analysis, robustness checks, result formatting, and visualization generation.
- `data/processed/feature_engineered_data.csv`: processed analytical dataset used by the public scripts.
- `docs/`: sanitized manuscript copy and project notes.
- `outputs/`: generated result tables and figures created at runtime.

## Quick Start

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the main analysis from the repository root:

```bash
python src/gravity_model.py
python src/robustness_checks.py
python src/format_results.py
python src/format_robustness_results.py
python src/advanced_visualizations.py
python src/additional_visualizations.py
```

Generated regression outputs are written to `outputs/results/`. Generated figures are written to `outputs/figures/`.

## Public Cleanup Notes

- Personal phone numbers, team identifiers, and advisor details were removed from the public package.
- Hard-coded local paths were replaced with repository-relative paths.
- Only the core reproducibility dataset and the main analysis scripts were retained.

## Maintainer

- Research Developer: 宫丰霖
- Email: gongfenglin@sdust.edu.cn
- Website: https://2830500285.github.io/
