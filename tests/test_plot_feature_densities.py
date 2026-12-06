import altair as alt
import pandas as pd
import pytest

from src.plot_feature_densities import plot_feature_densities


@pytest.fixture
def data():
    return pd.DataFrame(
        {
            "class": ["Benign", "Malignant", "Benign", "Malignant"],
            "mean_radius": [10.0, 20.0, 12.0, 22.0],
            "mean_area": [300.0, 1200.0, 400.0, 1500.0],
        }
    )


# Normal cases


def test_returns_facet_chart(data):
    chart = plot_feature_densities(data, "class")
    assert isinstance(chart, alt.FacetChart)
    assert chart.facet.shorthand == "predictor:N"
    assert chart.columns == 5


def test_colours_by_target(data):
    chart = plot_feature_densities(data, "class")
    assert chart.spec.encoding.color.shorthand == "class:N"


def test_one_panel_per_feature_with_readable_names(data):
    chart = plot_feature_densities(data, "class")
    assert set(chart.data["predictor"]) == {"mean radius", "mean area"}
    # one row per value of each feature
    assert len(chart.data) == 2 * len(data)


def test_features_are_standardized(data):
    chart = plot_feature_densities(data, "class")
    means = chart.data.groupby("predictor")["value"].mean()
    assert means.to_numpy() == pytest.approx([0, 0])


def test_ignores_non_numeric_columns(data):
    data["id"] = ["a", "b", "c", "d"]
    chart = plot_feature_densities(data, "class")
    assert set(chart.data["predictor"]) == {"mean radius", "mean area"}


def test_does_not_change_the_data(data):
    before = data.copy()
    plot_feature_densities(data, "class")
    pd.testing.assert_frame_equal(data, before)


def test_number_of_columns_can_change(data):
    assert plot_feature_densities(data, "class", columns=2).columns == 2


# Edge cases


def test_one_feature_gives_one_panel(data):
    chart = plot_feature_densities(data[["class", "mean_radius"]], "class")
    assert set(chart.data["predictor"]) == {"mean radius"}


def test_one_class_only(data):
    benign = data[data["class"] == "Benign"]
    chart = plot_feature_densities(benign, "class")
    assert set(chart.data["class"]) == {"Benign"}
    assert len(chart.data) == 2 * len(benign)


# Errors


def test_not_a_data_frame_raises_error():
    with pytest.raises(TypeError, match="DataFrame"):
        plot_feature_densities({"class": ["B"]}, "class")


def test_empty_data_raises_error(data):
    with pytest.raises(ValueError, match="no rows"):
        plot_feature_densities(data.iloc[0:0], "class")


def test_missing_target_raises_error(data):
    with pytest.raises(ValueError, match="diagnosis is not a column"):
        plot_feature_densities(data, "diagnosis")


def test_no_numeric_feature_raises_error(data):
    with pytest.raises(ValueError, match="no numeric feature"):
        plot_feature_densities(data[["class"]], "class")
