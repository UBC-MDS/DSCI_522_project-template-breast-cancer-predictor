"""Fit the breast cancer classifier.

Reads the training data, chooses the number of neighbours (K) of a k-nearest
neighbours classifier by cross-validation, and saves the fitted model, a table
of the best values of K, and a figure of the cross-validation results.
"""

import os
import pickle
import sys

import altair as alt
import click
import pandas as pd
from sklearn import set_config
from sklearn.compose import make_column_selector, make_column_transformer
from sklearn.metrics import fbeta_score, make_scorer
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# let Python find the src folder, one level up from this script
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.add_standard_error import add_standard_error


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training data (.csv).",
)
@click.option(
    "--columns-to-drop",
    type=str,
    default="",
    help="Comma-separated names of the features to leave out of the model.",
)
@click.option(
    "--model-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the fitted model in (created if it doesn't exist).",
)
@click.option(
    "--figure-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the figure in (created if it doesn't exist).",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the table in (created if it doesn't exist).",
)
def main(training_data, columns_to_drop, model_to, figure_to, table_to):
    """Choose K by cross-validation, and fit the classifier."""
    # keep the column names after scaling
    set_config(transform_output="pandas")

    cancer_train = pd.read_csv(training_data)
    if columns_to_drop:
        cancer_train = cancer_train.drop(columns=columns_to_drop.split(","))

    # scale the numeric features inside the pipeline, so each cross-validation
    # fold is scaled with means and standard deviations from its training part
    cancer_preprocessor = make_column_transformer(
        (StandardScaler(), make_column_selector(dtype_include="number")),
        remainder="passthrough",
        verbose_feature_names_out=False,
    )

    # tune model (here, find K for k-NN using 30-fold cross-validation)
    # No seed needed: with a whole number for cv, GridSearchCV doesn't shuffle
    # the rows, and k-NN isn't random, so every run gives the same result.
    cv = 30
    cancer_tune_grid = GridSearchCV(
        estimator=make_pipeline(cancer_preprocessor, KNeighborsClassifier()),
        param_grid={"kneighborsclassifier__n_neighbors": range(1, 100, 3)},
        cv=cv,
        scoring=make_scorer(fbeta_score, pos_label="Malignant", beta=2),
    )
    cancer_fit = cancer_tune_grid.fit(
        cancer_train.drop(columns=["class"]), cancer_train["class"]
    )

    # save the model with the best K, refitted to all the training data
    os.makedirs(model_to, exist_ok=True)
    with open(os.path.join(model_to, "cancer_classifier.pickle"), "wb") as f:
        pickle.dump(cancer_fit.best_estimator_, f)

    # the F2 score of each K, with error bars of one standard error
    # (see src/add_standard_error.py for why the standard error, not the std)
    cv_results = add_standard_error(pd.DataFrame(cancer_fit.cv_results_), cv=cv)
    f2_scores = cv_results[
        [
            "param_kneighborsclassifier__n_neighbors",
            "mean_test_score",
            "sem_test_score",
            "sem_test_score_lower",
            "sem_test_score_upper",
        ]
    ].rename(columns={"param_kneighborsclassifier__n_neighbors": "n_neighbors"})

    # save the 10 best values of K, with readable column names for the report
    os.makedirs(table_to, exist_ok=True)
    (
        # if scores are tied, the smallest K goes first
        f2_scores.sort_values(
            ["mean_test_score", "n_neighbors"], ascending=[False, True]
        )
        .head(10)
        .rename(
            columns={
                "n_neighbors": "Number of neighbours (K)",
                "mean_test_score": "Mean F2 score",
                "sem_test_score": "Standard error",
                "sem_test_score_lower": "Error bar lower bound",
                "sem_test_score_upper": "Error bar upper bound",
            }
        )
        .to_csv(os.path.join(table_to, "best_k_f2_scores.csv"), index=False)
    )

    # plot the F2 score of every K
    line = (
        alt.Chart(f2_scores, width=600)
        .mark_line(color="black")
        .encode(
            x=alt.X("n_neighbors").title("Number of neighbours (K)"),
            y=alt.Y("mean_test_score").scale(zero=False).title("F2 score (beta = 2)"),
        )
    )
    error_bar = (
        alt.Chart(f2_scores)
        .mark_errorbar()
        .encode(
            alt.Y("sem_test_score_upper:Q")
            .scale(zero=False)
            .title("F2 score (beta = 2)"),
            alt.Y2("sem_test_score_lower:Q"),
            alt.X("n_neighbors:Q").title("Number of neighbours (K)"),
        )
    )
    plot = line + line.mark_circle(color="black") + error_bar

    os.makedirs(figure_to, exist_ok=True)
    plot.save(os.path.join(figure_to, "f2_score_by_k.png"), scale_factor=2)


if __name__ == "__main__":
    main()
