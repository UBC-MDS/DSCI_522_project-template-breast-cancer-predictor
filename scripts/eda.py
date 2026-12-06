"""Explore the training data.

Reads the training data, and saves a figure that compares the distribution of
each feature between benign and malignant tumours.
"""

import os
import sys

import altair as alt
import click
import pandas as pd

# let Python find the src folder, one level up from this script
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.plot_feature_densities import plot_feature_densities


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training data (.csv).",
)
@click.option(
    "--figure-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the figure in (created if it doesn't exist).",
)
def main(training_data, figure_to):
    """Plot the density of each feature in the training data, by class."""
    # let Altair plot more than 5000 rows
    alt.data_transformers.enable("vegafusion")

    cancer_train = pd.read_csv(training_data)

    # compare the scaled distribution of each feature between the classes
    plot = plot_feature_densities(cancer_train, target="class")

    os.makedirs(figure_to, exist_ok=True)
    plot.save(os.path.join(figure_to, "feature_densities_by_class.png"), scale_factor=2)


if __name__ == "__main__":
    main()
