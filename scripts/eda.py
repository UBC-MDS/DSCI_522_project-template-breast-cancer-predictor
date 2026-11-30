"""Explore the training data.

Reads the training data, and saves a figure that compares the distribution of
each feature between benign and malignant tumours.
"""

import os

import altair as alt
import click
import pandas as pd
from sklearn.preprocessing import StandardScaler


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

    # scale the features, so they are comparable in the figure
    features = cancer_train.columns.drop("class")
    cancer_train[features] = StandardScaler().fit_transform(cancer_train[features])

    # melt for plotting via facets
    cancer_train_melted = cancer_train.melt(
        id_vars=["class"], var_name="predictor", value_name="value"
    )

    # make column names nicer for plotting
    cancer_train_melted["predictor"] = cancer_train_melted["predictor"].str.replace(
        "_", " "
    )

    # visualize predictor distributions across classes
    plot = (
        alt.Chart(cancer_train_melted, width=150, height=100)
        .transform_density("value", groupby=["class", "predictor"])
        .mark_area(opacity=0.7)
        .encode(
            x="value:Q",
            y=alt.Y("density:Q").stack(False),
            color="class:N",
        )
        .facet("predictor:N", columns=5)
        .resolve_scale(y="independent")
    )

    os.makedirs(figure_to, exist_ok=True)
    plot.save(os.path.join(figure_to, "feature_densities_by_class.png"), scale_factor=2)


if __name__ == "__main__":
    main()
