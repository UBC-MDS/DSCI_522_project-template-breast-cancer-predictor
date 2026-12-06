# Makefile for the Breast Cancer Predictor analysis.
#
# Run it inside the container, from the root of this repository:
#     docker compose run --rm analysis-env make all
# Each rule names the file it makes (the target), the files it needs
# (the input data, the script and the functions in src/ that the script uses),
# and the command that makes it. Make only reruns a command when the target
# is missing, or older than one of the files it needs.
# The commands start with `uv run`, because the container's Dockerfile doesn't
# put the uv environment (/opt/venv) first on the PATH.

# These targets are names for groups of steps, not files
.PHONY : all clean publish

# Run the whole analysis, render the report and publish it to docs/.
# It is the first target, so plain `make` runs it too.
all : publish

# 1. Download the raw data (a zip archive) from the UCI Machine Learning
# Repository and extract it in data/raw/. We only use wdbc.data from it.
data/raw/wdbc.data : scripts/download_data.py src/download_zip.py
	uv run python scripts/download_data.py \
		--url https://archive.ics.uci.edu/static/public/15/breast+cancer+wisconsin+original.zip \
		--write-to data/raw

# 2. Validate the raw data, and split it into a training set and a test set.
# One command makes both files, so both are targets.
data/processed/cancer_train.csv data/processed/cancer_test.csv : data/raw/wdbc.data \
    scripts/validate_split_data.py src/find_correlated_pairs.py
	uv run python scripts/validate_split_data.py \
		--raw-data data/raw/wdbc.data \
		--data-to data/processed \
		--seed 522

# 3. Exploratory data analysis: plot the distribution of each feature by class.
results/figures/feature_densities_by_class.png : data/processed/cancer_train.csv \
    scripts/eda.py src/plot_feature_densities.py
	uv run python scripts/eda.py \
		--training-data data/processed/cancer_train.csv \
		--figure-to results/figures

# 4. Choose K by cross-validation and fit the classifier on the training data.
# Saves the fitted model, a figure and a table of the F2 score of each K.
results/models/cancer_classifier.pickle results/figures/f2_score_by_k.png results/tables/best_k_f2_scores.csv : data/processed/cancer_train.csv \
    scripts/fit_classifier.py src/add_standard_error.py
	uv run python scripts/fit_classifier.py \
		--training-data data/processed/cancer_train.csv \
		--columns-to-drop se_smoothness,se_symmetry,se_texture,se_fractal_dimension \
		--model-to results/models \
		--figure-to results/figures \
		--table-to results/tables

# 5. Evaluate the fitted model on the test data.
results/tables/test_scores.csv results/tables/confusion_matrix.csv : data/processed/cancer_test.csv \
    results/models/cancer_classifier.pickle \
    scripts/evaluate_classifier.py src/score_predictions.py
	uv run python scripts/evaluate_classifier.py \
		--test-data data/processed/cancer_test.csv \
		--model-from results/models/cancer_classifier.pickle \
		--table-to results/tables

# 6. Render the report to HTML and PDF (the formats in _quarto.yml).
# It depends on everything it reads: its source, its references, the Quarto
# settings, the figures and tables, and the data (for the sample sizes).
reports/breast_cancer_predictor_report.html reports/breast_cancer_predictor_report.pdf : reports/breast_cancer_predictor_report.qmd \
    reports/references.bib \
    _quarto.yml \
    results/figures/feature_densities_by_class.png \
    results/figures/f2_score_by_k.png \
    results/tables/best_k_f2_scores.csv \
    results/tables/test_scores.csv \
    results/tables/confusion_matrix.csv \
    data/processed/cancer_train.csv \
    data/processed/cancer_test.csv
	uv run quarto render reports/breast_cancer_predictor_report.qmd

# 7. Publish the report on GitHub Pages, which serves the docs/ folder:
# copy the rendered report to docs/index.html, and the PDF next to it.
# The .nojekyll file tells GitHub Pages to serve the files as they are.
# Commit and push docs/ after this runs.
publish : docs/index.html docs/breast_cancer_predictor_report.pdf

docs/index.html : reports/breast_cancer_predictor_report.html
	mkdir -p docs
	cp reports/breast_cancer_predictor_report.html docs/index.html
	touch docs/.nojekyll

docs/breast_cancer_predictor_report.pdf : reports/breast_cancer_predictor_report.pdf
	mkdir -p docs
	cp reports/breast_cancer_predictor_report.pdf docs/breast_cancer_predictor_report.pdf

# Delete everything the pipeline made, so `make all` starts from scratch.
# It keeps docs/, because GitHub Pages serves the published report from it:
# `make all` replaces the files there.
clean :
	rm -rf data/raw data/processed
	rm -rf results
	rm -f reports/breast_cancer_predictor_report.html
	rm -f reports/breast_cancer_predictor_report.pdf
	rm -rf reports/breast_cancer_predictor_report_files
