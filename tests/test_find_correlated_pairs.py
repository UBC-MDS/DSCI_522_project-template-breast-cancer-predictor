import pandas as pd
import pytest

from src.find_correlated_pairs import find_correlated_pairs


@pytest.fixture
def data():
    # a and b go up together, c goes down as a goes up, d is unrelated
    return pd.DataFrame(
        {
            "a": [1.0, 2.0, 3.0, 4.0, 5.0],
            "b": [2.0, 4.0, 6.0, 8.0, 10.0],
            "c": [5.0, 4.0, 3.0, 2.0, 1.1],
            "d": [1.0, -1.0, 1.0, -1.0, 1.0],
        }
    )


# Normal cases


def test_finds_positive_and_negative_correlations(data):
    pairs = find_correlated_pairs(data, 0.9)
    assert list(pairs.columns) == ["first", "second", "correlation"]
    assert set(zip(pairs["first"], pairs["second"])) == {
        ("a", "b"),
        ("a", "c"),
        ("b", "c"),
    }
    assert (pairs["correlation"] > 0.9).all()


def test_sorted_from_highest_correlation(data):
    pairs = find_correlated_pairs(data, 0.9)
    assert pairs.loc[0, ["first", "second"]].tolist() == ["a", "b"]
    assert pairs.loc[0, "correlation"] == pytest.approx(1.0)
    assert pairs["correlation"].is_monotonic_decreasing


def test_does_not_change_the_data(data):
    before = data.copy()
    find_correlated_pairs(data, 0.9)
    pd.testing.assert_frame_equal(data, before)


# Edge cases


def test_threshold_is_not_included():
    # a and b are perfectly correlated, so their correlation is exactly 1
    data = pd.DataFrame({"a": [1.0, 2.0, 3.0], "b": [2.0, 4.0, 6.0]})
    assert find_correlated_pairs(data, 1).empty
    assert len(find_correlated_pairs(data, 0.99)) == 1


def test_no_pairs_returns_empty_data_frame(data):
    pairs = find_correlated_pairs(data[["a", "d"]], 0.9)
    assert pairs.empty
    assert list(pairs.columns) == ["first", "second", "correlation"]


def test_one_column_has_no_pairs(data):
    assert find_correlated_pairs(data[["a"]], 0.5).empty


# Errors


def test_not_a_data_frame_raises_error():
    with pytest.raises(TypeError, match="DataFrame"):
        find_correlated_pairs([[1, 2], [3, 4]], 0.9)


def test_non_numeric_column_raises_error(data):
    data["class"] = ["B", "M", "B", "M", "B"]
    with pytest.raises(TypeError, match="class"):
        find_correlated_pairs(data, 0.9)


@pytest.mark.parametrize("threshold", [-0.1, 1.5])
def test_threshold_out_of_range_raises_error(data, threshold):
    with pytest.raises(ValueError, match="between 0 and 1"):
        find_correlated_pairs(data, threshold)
