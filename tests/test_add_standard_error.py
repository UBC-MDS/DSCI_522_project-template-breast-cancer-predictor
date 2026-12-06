import pandas as pd
import pytest

from src.add_standard_error import add_standard_error


@pytest.fixture
def cv_results():
    return pd.DataFrame(
        {
            "param_n_neighbors": [1, 4, 7],
            "mean_test_score": [0.90, 0.95, 0.80],
            "std_test_score": [0.10, 0.20, 0.0],
        }
    )


# Normal cases


def test_standard_error_divides_by_sqrt_of_cv_minus_1(cv_results):
    result = add_standard_error(cv_results, cv=5)
    # sqrt(5 - 1) = 2
    assert result["sem_test_score"].tolist() == pytest.approx([0.05, 0.10, 0.0])


def test_bounds_are_mean_plus_and_minus_one_standard_error(cv_results):
    result = add_standard_error(cv_results, cv=5)
    assert result["sem_test_score_lower"].tolist() == pytest.approx([0.85, 0.85, 0.80])
    assert result["sem_test_score_upper"].tolist() == pytest.approx([0.95, 1.05, 0.80])


def test_matches_the_standard_error_of_the_fold_scores():
    # fold scores of one K; numpy's std divides by n, like scikit-learn's
    scores = pd.Series([0.8, 0.9, 1.0, 0.7])
    cv_results = pd.DataFrame(
        {"mean_test_score": [scores.mean()], "std_test_score": [scores.std(ddof=0)]}
    )
    result = add_standard_error(cv_results, cv=len(scores))
    assert result.loc[0, "sem_test_score"] == pytest.approx(scores.sem())


def test_keeps_the_other_columns_and_does_not_change_the_input(cv_results):
    before = cv_results.copy()
    result = add_standard_error(cv_results, cv=5)
    assert list(result.columns) == list(cv_results.columns) + [
        "sem_test_score",
        "sem_test_score_lower",
        "sem_test_score_upper",
    ]
    pd.testing.assert_frame_equal(cv_results, before)


# Edge cases


def test_smallest_number_of_folds(cv_results):
    # with cv = 2, the standard error equals the std from scikit-learn
    result = add_standard_error(cv_results, cv=2)
    assert result["sem_test_score"].tolist() == pytest.approx([0.10, 0.20, 0.0])


def test_no_rows_returns_no_rows(cv_results):
    assert add_standard_error(cv_results.iloc[0:0], cv=5).empty


# Errors


def test_not_a_data_frame_raises_error():
    with pytest.raises(TypeError, match="DataFrame"):
        add_standard_error({"mean_test_score": [0.9], "std_test_score": [0.1]}, cv=5)


@pytest.mark.parametrize("cv", [5.0, "5", True])
def test_cv_not_a_whole_number_raises_error(cv_results, cv):
    with pytest.raises(TypeError, match="whole number"):
        add_standard_error(cv_results, cv=cv)


@pytest.mark.parametrize("cv", [1, 0, -3])
def test_cv_below_2_raises_error(cv_results, cv):
    with pytest.raises(ValueError, match="at least 2"):
        add_standard_error(cv_results, cv=cv)


def test_missing_column_raises_error(cv_results):
    with pytest.raises(ValueError, match="std_test_score"):
        add_standard_error(cv_results.drop(columns="std_test_score"), cv=5)
