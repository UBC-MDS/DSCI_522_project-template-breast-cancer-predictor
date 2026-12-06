import pandas as pd


def add_standard_error(cv_results, cv):
    """Add the standard error of the mean cross-validation score.

    The error bar for a mean score is its standard error
    (SE = sample standard deviation / sqrt(cv)), not the standard deviation.
    The standard deviation says how much the scores of the folds vary;
    the standard error says how uncertain their mean is, and it shrinks as
    we add folds.

    scikit-learn's `std_test_score` divides by cv instead of cv - 1,
    so it is slightly smaller than the sample standard deviation:

        sample std = std_test_score * sqrt(cv / (cv - 1))
        SE = sample std / sqrt(cv) = std_test_score / sqrt(cv - 1)

    Parameters
    ----------
    cv_results : pandas.DataFrame
        The cross-validation results, with the columns "mean_test_score" and
        "std_test_score", e.g. `pd.DataFrame(GridSearchCV(...).fit(...).cv_results_)`.
    cv : int
        The number of cross-validation folds, at least 2.

    Returns
    -------
    pandas.DataFrame
        A copy of `cv_results` with three more columns: "sem_test_score"
        (the standard error), and "sem_test_score_lower" and
        "sem_test_score_upper" (the mean score minus and plus one standard error).

    Raises
    ------
    TypeError
        If `cv_results` is not a pandas DataFrame, or `cv` is not a whole number.
    ValueError
        If `cv` is less than 2, or a column above is missing.

    Examples
    --------
    >>> results = pd.DataFrame({"mean_test_score": [0.9], "std_test_score": [0.1]})
    >>> add_standard_error(results, cv=5)
       mean_test_score  std_test_score  sem_test_score  sem_test_score_lower  sem_test_score_upper
    0              0.9             0.1            0.05                  0.85                  0.95
    """
    if not isinstance(cv_results, pd.DataFrame):
        raise TypeError("cv_results must be a pandas DataFrame.")
    # bool is a kind of int in Python, but True folds make no sense
    if not isinstance(cv, int) or isinstance(cv, bool):
        raise TypeError("cv must be a whole number.")
    if cv < 2:
        raise ValueError("cv must be at least 2.")
    missing = {"mean_test_score", "std_test_score"} - set(cv_results.columns)
    if missing:
        raise ValueError(f"cv_results has no column {', '.join(sorted(missing))}.")

    sem = cv_results["std_test_score"] / (cv - 1) ** 0.5
    return cv_results.assign(
        sem_test_score=sem,
        sem_test_score_lower=cv_results["mean_test_score"] - sem,
        sem_test_score_upper=cv_results["mean_test_score"] + sem,
    )
