"""Evaluate the breast cancer classifier.

Reads the test data and the fitted model, and saves a table of the test scores
and a confusion matrix.
"""

import os
import pickle
import sys

import click
import pandas as pd
from sklearn import set_config

# let Python find the src folder, one level up from this script
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.score_predictions import score_predictions


@click.command()
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the test data (.csv).",
)
@click.option(
    "--model-from",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the fitted model (.pickle).",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the tables in (created if it doesn't exist).",
)
def main(test_data, model_from, table_to):
    """Evaluate the fitted model on the test data."""
    # keep the column names after scaling, as when we fitted the model
    set_config(transform_output="pandas")

    cancer_test = pd.read_csv(test_data)
    with open(model_from, "rb") as f:
        cancer_fit = pickle.load(f)

    # predict on the test data
    # (the model ignores the features it wasn't fitted with)
    true_class = cancer_test["class"]
    predicted_class = cancer_fit.predict(cancer_test.drop(columns=["class"]))

    # accuracy and F2 score (beta = 2)
    os.makedirs(table_to, exist_ok=True)
    score_predictions(
        true_class, predicted_class, pos_label="Malignant", beta=2
    ).to_csv(os.path.join(table_to, "test_scores.csv"))

    # name the classes in full, because a csv file can't say
    # which dimension is the true diagnosis and which is the predicted one
    pd.crosstab(true_class, predicted_class, rownames=["True diagnosis"]).rename(
        columns={
            "Benign": "Predicted benign",
            "Malignant": "Predicted malignant",
        }
    ).to_csv(os.path.join(table_to, "confusion_matrix.csv"))


if __name__ == "__main__":
    main()
