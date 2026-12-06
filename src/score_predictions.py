import pandas as pd
from sklearn.metrics import accuracy_score, fbeta_score


def score_predictions(true_class, predicted_class, pos_label, beta=2):
    """Score predictions with their accuracy and F-beta score.

    Parameters
    ----------
    true_class : array-like
        The true class of each observation.
    predicted_class : array-like
        The predicted class of each observation, in the same order.
    pos_label : str
        The class that counts as positive for the F-beta score,
        e.g. "Malignant".
    beta : float, optional
        How many times more weight recall gets than precision in the F-beta
        score (default 2, the F2 score). It must be positive.

    Returns
    -------
    pandas.DataFrame
        One row, named "Test set", with the columns "Accuracy" and
        "F2 score (beta = 2)" (named after the value of `beta`).

    Raises
    ------
    ValueError
        If the two classes have different lengths, are empty,
        `pos_label` is in neither of them, or `beta` is not positive.

    Examples
    --------
    >>> score_predictions(["M", "B", "M"], ["M", "B", "B"], pos_label="M")
              Accuracy  F2 score (beta = 2)
    Test set  0.666667             0.555556
    """
    true_class = pd.Series(true_class).reset_index(drop=True)
    predicted_class = pd.Series(predicted_class).reset_index(drop=True)
    if len(true_class) != len(predicted_class):
        raise ValueError(
            f"true_class has {len(true_class)} values, "
            f"but predicted_class has {len(predicted_class)}."
        )
    if true_class.empty:
        raise ValueError("There are no predictions to score.")
    if pos_label not in set(true_class) | set(predicted_class):
        raise ValueError(f"{pos_label} is not one of the classes.")
    if beta <= 0:
        raise ValueError("beta must be positive.")

    accuracy = accuracy_score(true_class, predicted_class)
    f_score = fbeta_score(true_class, predicted_class, beta=beta, pos_label=pos_label)
    return pd.DataFrame(
        {"Accuracy": [accuracy], f"F{beta:g} score (beta = {beta:g})": [f_score]},
        index=["Test set"],
    )
