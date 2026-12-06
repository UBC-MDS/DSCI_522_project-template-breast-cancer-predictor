import altair as alt
import pandas as pd
from sklearn.preprocessing import StandardScaler


def plot_feature_densities(data, target, columns=5):
    """Plot the density of each feature, coloured by class.

    Each feature is standardized first (mean 0, standard deviation 1),
    so that features with different units can be compared side by side.
    Underscores in the feature names become spaces in the panel titles.

    Parameters
    ----------
    data : pandas.DataFrame
        The data: one column for the class, and the other columns numeric.
    target : str
        The name of the column with the class of each row.
    columns : int, optional
        The number of panels in each row of the figure (default 5).

    Returns
    -------
    altair.FacetChart
        One density plot per feature, with the y-axis scaled
        separately in each panel.

    Raises
    ------
    TypeError
        If `data` is not a pandas DataFrame.
    ValueError
        If `data` has no rows, `target` is not one of its columns,
        or it has no numeric feature to plot.

    Examples
    --------
    >>> chart = plot_feature_densities(cancer_train, "class")
    >>> chart.save("results/figures/feature_densities_by_class.png")
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")
    if data.empty:
        raise ValueError("data has no rows.")
    if target not in data.columns:
        raise ValueError(f"{target} is not a column of data.")
    features = data.drop(columns=target).select_dtypes(include="number").columns
    if len(features) == 0:
        raise ValueError("data has no numeric feature to plot.")

    # scale a copy, so the data passed in don't change
    scaled = data[[target, *features]].copy()
    scaled[features] = StandardScaler().fit_transform(scaled[features])

    # one row per value, so that each feature can get its own panel
    long = scaled.melt(id_vars=[target], var_name="predictor", value_name="value")
    long["predictor"] = long["predictor"].str.replace("_", " ")

    return (
        alt.Chart(long, width=150, height=100)
        .transform_density("value", groupby=[target, "predictor"])
        .mark_area(opacity=0.7)
        .encode(
            x=alt.X("value:Q").title("Standardized value"),
            y=alt.Y("density:Q").stack(False).title("Density"),
            color=alt.Color(f"{target}:N").title("Diagnosis"),
        )
        .facet(alt.Facet("predictor:N").title(None), columns=columns)
        .resolve_scale(y="independent")
    )
