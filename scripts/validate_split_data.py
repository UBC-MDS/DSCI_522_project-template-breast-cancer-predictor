"""Clean and validate the raw breast cancer data, and split it in two.

Reads the raw data, runs the 11 data validation checks, and writes a training
set and a test set. Every failed check stops the script with an error before
any data is written, because a problem in the raw data needs a person to look
at it before we use the data.

The checks are numbered as in the data validation checklist:
https://ubc-dsci.github.io/reproducible-and-trustworthy-workflows-for-data-science/lectures/data-validation.html#data-validation-checklist
"""

import os
import sys

import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# let Python find the src folder, one level up from this script
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.find_correlated_pairs import find_correlated_pairs

# The lowest and highest believable value of each measurement. No measurement
# can be negative, and the upper limits leave room above the largest values
# we expect, so only anomalies (e.g., a misplaced decimal point) fall outside.
VALUE_RANGES = {
    "mean_radius": (1, 50),
    "mean_texture": (1, 60),
    "mean_perimeter": (10, 300),
    "mean_area": (10, 4000),
    "mean_smoothness": (0, 0.5),
    "mean_compactness": (0, 1),
    "mean_concavity": (0, 1),
    "mean_concave_points": (0, 0.5),
    "mean_symmetry": (0, 1),
    "mean_fractal_dimension": (0, 0.5),
    "se_radius": (0, 5),
    "se_texture": (0, 10),
    "se_perimeter": (0, 40),
    "se_area": (0, 1000),
    "se_smoothness": (0, 0.1),
    "se_compactness": (0, 0.5),
    "se_concavity": (0, 1),
    "se_concave_points": (0, 0.2),
    "se_symmetry": (0, 0.2),
    "se_fractal_dimension": (0, 0.1),
    "max_radius": (1, 60),
    "max_texture": (1, 80),
    "max_perimeter": (10, 400),
    "max_area": (10, 6000),
    "max_smoothness": (0, 0.5),
    "max_compactness": (0, 2),
    "max_concavity": (0, 2),
    "max_concave_points": (0, 0.5),
    "max_symmetry": (0, 1),
    "max_fractal_dimension": (0, 0.5),
}
FEATURES = list(VALUE_RANGES)
MEASUREMENTS = [c.removeprefix("mean_") for c in FEATURES if c.startswith("mean_")]
COLUMN_NAMES = ["id", "class"] + FEATURES

# k-NN can't use missing values, and the data set is documented to have none
MAX_MISSING = 0
# each class should make up at least this share of the rows
MIN_CLASS_SHARE = 0.2
# a feature that almost gives away the diagnosis suggests a data leak
MAX_TARGET_CORRELATION = 0.9
# a pair of features this similar suggests a copied column...
MAX_FEATURE_CORRELATION = 0.95
# ...except the sizes of a nucleus, which depend on each other by geometry
SIZE_FEATURES = [c for c in FEATURES if c.endswith(("radius", "perimeter", "area"))]
MAX_SIZE_CORRELATION = 0.999


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the raw data file (wdbc.data).",
)
@click.option(
    "--data-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the training and test data in "
    "(created if it doesn't exist).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the train/test split.",
)
def main(raw_data, data_to, seed):
    """Validate the raw data, and split it into training and test sets."""
    # check 1: correct file format (a comma-separated .data file with no header)
    if not raw_data.endswith(".data"):
        raise click.ClickException(f"Expected a .data file, but got {raw_data}.")
    try:
        # keep blank lines, so that check 3 can find them
        cancer = pd.read_csv(raw_data, header=None, skip_blank_lines=False)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as e:
        raise click.ClickException(f"{raw_data} is not a comma-separated file: {e}")

    # check 2: correct column names
    # The file has no header, so we name the columns ourselves. The names can
    # only be right if there are as many columns as names. (The schema below
    # then checks the names, and the checks of the values notice most swapped
    # columns.)
    if cancer.shape[1] != len(COLUMN_NAMES):
        raise click.ClickException(
            f"Expected {len(COLUMN_NAMES)} columns, but found {cancer.shape[1]}."
        )
    cancer.columns = COLUMN_NAMES

    # check 3: no empty observations (an id with no data is empty too)
    # We stop here, because an empty row would also fail most checks below.
    empty = cancer.index[cancer.drop(columns="id").isna().all(axis="columns")]
    if not empty.empty:
        raise click.ClickException(
            "Empty rows found on these lines of the file: "
            + ", ".join(str(i + 1) for i in empty)
        )

    # check 4: missing values not beyond the threshold
    missing_check = pa.Check(
        lambda column: column.isna().mean() <= MAX_MISSING,
        # otherwise pandera drops the missing values before it counts them
        ignore_na=False,
        error=f"More than {MAX_MISSING:.0%} missing values found.",
    )

    schema = pa.DataFrameSchema(
        {
            # check 6: no duplicate observations (a tumour that is in twice)
            "id": pa.Column(int, missing_check, unique=True, nullable=True),
            # check 8: correct category levels
            "class": pa.Column(
                str, [missing_check, pa.Check.isin(["M", "B"])], nullable=True
            ),
            # check 5: correct data types (here float, above int and str)
            # check 7: no outlier or anomalous values
            **{
                feature: pa.Column(
                    float, [missing_check, pa.Check.between(low, high)], nullable=True
                )
                for feature, (low, high) in VALUE_RANGES.items()
            },
        },
        # check 6: no duplicate observations (same values under another id)
        unique=["class"] + FEATURES,
        # check 2: no columns are missing, extra or in the wrong order
        strict=True,
        ordered=True,
    )

    # lazy=True: run all the checks and report every failure, not only the first
    try:
        schema.validate(cancer, lazy=True)
    except pa.errors.SchemaErrors as e:
        failures = e.failure_cases[["column", "check", "failure_case", "index"]]
        raise click.ClickException(
            f"The raw data failed validation:\n{failures.to_string(index=False)}"
        )

    # check 2: column names match the values
    # For measurements that can't be negative, the standard error is never above
    # the mean, and the mean is never above the mean of the three largest values
    # (max). If it is, the columns are probably in the wrong order.
    # (A few pairs of very similar columns could still be swapped unnoticed.)
    misordered = [
        m
        for m in MEASUREMENTS
        if (cancer[f"se_{m}"] > cancer[f"mean_{m}"]).any()
        or (cancer[f"mean_{m}"] > cancer[f"max_{m}"]).any()
    ]
    if misordered:
        raise click.ClickException(
            "Expected se <= mean <= max, but the columns of these measurements "
            f"are not (are columns swapped?): {', '.join(misordered)}"
        )

    # check 9: target follows the expected distribution
    # (reindex, so a class with no rows at all has a share of 0)
    class_shares = (
        cancer["class"].value_counts(normalize=True).reindex(["M", "B"], fill_value=0)
    )
    if class_shares.min() < MIN_CLASS_SHARE:
        raise click.ClickException(
            f"A class has less than {MIN_CLASS_SHARE:.0%} of the rows:\n"
            f"{class_shares.to_string()}"
        )

    # clean the data: drop the id, which is not a feature,
    # and give the classes readable names
    cancer = cancer.drop(columns="id")
    cancer["class"] = cancer["class"].replace({"M": "Malignant", "B": "Benign"})

    # split the data into training (70%) and test (30%) sets
    cancer_train, cancer_test = train_test_split(
        cancer, train_size=0.70, stratify=cancer["class"], random_state=seed
    )

    # The correlation checks use the training data only,
    # so we don't learn anything from the test data.
    # A constant feature has no correlation (NaN), so checks 10 and 11 can't
    # check it. It can't help to predict the target either.
    constant = [c for c in FEATURES if cancer_train[c].nunique() == 1]
    if constant:
        raise click.ClickException(
            f"These features have only one value: {', '.join(constant)}"
        )

    # check 10: no anomalous correlations between target and features
    is_malignant = (cancer_train["class"] == "Malignant").astype(int)
    target_correlations = cancer_train[FEATURES].corrwith(is_malignant).abs()
    anomalous = target_correlations[target_correlations > MAX_TARGET_CORRELATION]
    if not anomalous.empty:
        raise click.ClickException(
            "Anomalous correlations between the target and these features:\n"
            f"{anomalous.to_string()}"
        )

    # check 11: no anomalous correlations between features
    # The sizes of a nucleus may be more correlated than the other features.
    pairs = find_correlated_pairs(cancer_train[FEATURES], MAX_FEATURE_CORRELATION)
    both_sizes = pairs["first"].isin(SIZE_FEATURES) & pairs["second"].isin(
        SIZE_FEATURES
    )
    anomalous = pairs[~both_sizes | (pairs["correlation"] > MAX_SIZE_CORRELATION)]
    if not anomalous.empty:
        raise click.ClickException(
            "Anomalous correlations between these features:\n"
            + anomalous.to_string(index=False)
        )

    os.makedirs(data_to, exist_ok=True)
    cancer_train.to_csv(os.path.join(data_to, "cancer_train.csv"), index=False)
    cancer_test.to_csv(os.path.join(data_to, "cancer_test.csv"), index=False)


if __name__ == "__main__":
    main()
