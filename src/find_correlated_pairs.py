import pandas as pd


def find_correlated_pairs(data, threshold):
    """Find the pairs of columns whose correlation is above a threshold.

    Uses the absolute value of the Pearson correlation, so a strong negative
    correlation counts too. Each pair is listed once.

    Parameters
    ----------
    data : pandas.DataFrame
        The data, with only numeric columns.
    threshold : float
        Report the pairs with an absolute correlation above this value,
        between 0 and 1.

    Returns
    -------
    pandas.DataFrame
        One row per pair, with the columns "first", "second" (the names of the
        two columns, in the order they appear in `data`) and "correlation"
        (the absolute correlation), from the highest correlation to the
        lowest. It has no rows if no pair is above the threshold.

    Raises
    ------
    TypeError
        If `data` is not a pandas DataFrame, or has a column that is not numeric.
    ValueError
        If `threshold` is not between 0 and 1.

    Examples
    --------
    >>> data = pd.DataFrame({"a": [1, 2, 3], "b": [2, 4, 7], "c": [3, 1, 2]})
    >>> find_correlated_pairs(data, 0.9)
      first second  correlation
    0     a      b     0.993399
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")
    non_numeric = data.select_dtypes(exclude="number").columns
    if len(non_numeric) > 0:
        raise TypeError(f"These columns are not numeric: {', '.join(non_numeric)}")
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1.")

    correlations = data.corr().abs()
    columns = list(data.columns)
    pairs = [
        (first, second, correlations.loc[first, second])
        for i, first in enumerate(columns)
        for second in columns[i + 1 :]
        if correlations.loc[first, second] > threshold
    ]
    return (
        pd.DataFrame(pairs, columns=["first", "second", "correlation"])
        .sort_values("correlation", ascending=False)
        .reset_index(drop=True)
    )
