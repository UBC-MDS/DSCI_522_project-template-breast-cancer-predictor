# Changelog

All notable changes to this project are listed in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/).

## [3.0.0] - 2026-12-06

### Fixes from earlier feedback (Milestone 4)

This is the course's example project, so it has no TA or peer reviews of its own.
The feedback below comes from the teaching team's review of release 2.0.0,
written in the form we expect from you: the feedback, who gave it,
what changed, and a link to the evidence.
In your project, name the TA and milestone, or the peer reviewer, for each fix.

-   **Teaching team, Milestone 3 (release 2.0.0):** the rendered report showed Python code
    (the `import` and `pd.read_csv()` cells above each table).
    Hid all code with `echo: false` in the report's YAML header.
    ([`reports/breast_cancer_predictor_report.qmd`, lines 7-10](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/3.0.0/reports/breast_cancer_predictor_report.qmd#L7-L10))
-   **Teaching team, Milestone 3 (release 2.0.0):** figure and table numbers were typed into the captions and the text
    ("Figure 1.", "Table 2"), so they would be wrong after adding a figure.
    Gave each figure and table a label and a caption, and refer to them with `@fig-...` and `@tbl-...`.
    ([`reports/breast_cancer_predictor_report.qmd`, lines 70-80](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/3.0.0/reports/breast_cancer_predictor_report.qmd#L70-L80))
-   **Teaching team, Milestone 3 (release 2.0.0):** the results in the text (accuracy, F2 score, number of mistakes, sample sizes, best K)
    were typed by hand.
    They now come from inline code that reads the results tables.
    ([`reports/breast_cancer_predictor_report.qmd`, lines 13-36](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/3.0.0/reports/breast_cancer_predictor_report.qmd#L13-L36))
-   **Teaching team, Milestone 3 (release 2.0.0):** the citations and the reference list were typed by hand.
    Moved the references to a BibTeX file, cite them with `[@key]`, and let Quarto write the reference list.
    ([`reports/references.bib`](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/3.0.0/reports/references.bib))
-   **Teaching team, Milestone 3 (release 2.0.0):** files made by the analysis
    (the raw and processed data, the results, and the rendered reports) were committed.
    Removed them from the repository and added them to `.gitignore`; `make all` makes them again.
    ([`.gitignore`, lines 10-17](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/3.0.0/.gitignore#L10-L17))
-   **Teaching team, Milestone 2 (release 1.0.0):** the PDF link in the report on GitHub Pages pointed to the file in the repository,
    so it showed GitHub's file viewer, not the report.
    `make publish` now copies the PDF next to `docs/index.html`, and the report links to it there.
    ([`Makefile`, lines 77-92](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/3.0.0/Makefile#L77-L92))

### Added

-   A `Makefile` that runs the whole analysis, renders the report and publishes it with `make all`,
    and deletes what it made with `make clean`.
-   Five functions in `src/`, one per team member, used by the scripts,
    with pytest tests in `tests/`.
-   `pytest` and `tabulate` in the environment.

### Changed

-   The `README` explains how to run the analysis with `make all`, start again with `make clean`,
    and run the tests, instead of listing every script.
-   `CONTRIBUTING.md` explains how to add a function and publish the report with Make.

## [2.0.0] - 2026-11-30

Milestone 3: the analysis split into five scripts with command-line arguments,
data validation, and the environment in a Docker container.

## [1.0.0] - 2026-11-22

Milestone 2: the analysis in a Docker container, and the report on GitHub Pages.
