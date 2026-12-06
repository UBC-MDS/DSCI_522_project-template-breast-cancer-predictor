import numpy as np
import pandas as pd
import pytest

from src.score_predictions import score_predictions

# Normal cases


def test_perfect_predictions_score_1():
    classes = ["Malignant", "Benign", "Benign"]
    scores = score_predictions(classes, classes, pos_label="Malignant")
    assert scores.loc["Test set", "Accuracy"] == 1
    assert scores.loc["Test set", "F2 score (beta = 2)"] == 1


def test_scores_with_a_false_negative():
    # 1 true positive, 1 false negative, 2 true negatives:
    # precision = 1, recall = 1/2, F2 = 5 * 1 * 0.5 / (4 * 1 + 0.5) = 5/9
    true_class = ["Malignant", "Malignant", "Benign", "Benign"]
    predicted_class = ["Malignant", "Benign", "Benign", "Benign"]
    scores = score_predictions(true_class, predicted_class, pos_label="Malignant")
    assert scores.loc["Test set", "Accuracy"] == pytest.approx(3 / 4)
    assert scores.loc["Test set", "F2 score (beta = 2)"] == pytest.approx(5 / 9)


def test_shape_and_names():
    scores = score_predictions(["M", "B"], ["M", "B"], pos_label="M")
    assert scores.shape == (1, 2)
    assert scores.index.tolist() == ["Test set"]
    assert scores.columns.tolist() == ["Accuracy", "F2 score (beta = 2)"]


def test_other_beta_changes_score_and_name():
    true_class = ["M", "M", "B", "B"]
    predicted_class = ["M", "B", "B", "B"]
    scores = score_predictions(true_class, predicted_class, pos_label="M", beta=1)
    # F1 = 2 * 1 * 0.5 / (1 + 0.5) = 2/3
    assert scores.loc["Test set", "F1 score (beta = 1)"] == pytest.approx(2 / 3)


def test_accepts_series_with_different_indexes():
    # e.g. a column of the test data and a numpy array of predictions
    true_class = pd.Series(["M", "B", "B"], index=[10, 20, 30])
    predicted_class = np.array(["M", "B", "M"])
    scores = score_predictions(true_class, predicted_class, pos_label="M")
    assert scores.loc["Test set", "Accuracy"] == pytest.approx(2 / 3)


# Edge cases


def test_no_positive_predicted_or_true_scores_0():
    scores = score_predictions(["M", "B"], ["B", "B"], pos_label="M")
    assert scores.loc["Test set", "F2 score (beta = 2)"] == 0


# Errors


def test_different_lengths_raise_error():
    with pytest.raises(ValueError, match="3 values"):
        score_predictions(["M", "B", "B"], ["M", "B"], pos_label="M")


def test_no_predictions_raise_error():
    with pytest.raises(ValueError, match="no predictions"):
        score_predictions([], [], pos_label="M")


def test_unknown_pos_label_raises_error():
    with pytest.raises(ValueError, match="Malignant is not one of the classes"):
        score_predictions(["M", "B"], ["M", "B"], pos_label="Malignant")


@pytest.mark.parametrize("beta", [0, -1])
def test_beta_not_positive_raises_error(beta):
    with pytest.raises(ValueError, match="positive"):
        score_predictions(["M", "B"], ["M", "B"], pos_label="M", beta=beta)
