""" "
Folium Colormap Module
----------------------
"""

import json
import pickle
import re
import shutil
import subprocess

import pytest

import branca.colormap as cm
from branca.element import Figure


def test_simple_step():
    step = cm.StepColormap(
        ["green", "yellow", "red"],
        vmin=3.0,
        vmax=10.0,
        index=[3, 4, 8, 10],
        caption="step",
    )
    step = cm.StepColormap(["r", "y", "g", "c", "b", "m"])
    step._repr_html_()


def test_simple_linear():
    linear = cm.LinearColormap(["green", "yellow", "red"], vmin=3.0, vmax=10.0)
    linear = cm.LinearColormap(
        ["red", "orange", "yellow", "green"],
        index=[0, 0.1, 0.9, 1.0],
    )
    linear._repr_html_()


black = "#000000ff"
red = "#ff0000ff"
green = "#00ff00ff"
blue = "#0000ffff"


def test_step_color_indexing():
    step = cm.StepColormap(colors=["black", "red", "lime", "blue"], index=[1, 2, 4, 5])
    assert step(0.99) == black
    assert step(1) == black
    assert step(1.01) == black
    assert step(1.99) == black
    assert step(2) == red
    assert step(2.01) == red
    assert step(3.99) == red
    assert step(4) == green
    assert step(4.01) == green
    assert step(4.99) == green
    assert step(5) == blue
    assert step(5.01) == blue


def test_step_color_indexing_larger_index():
    # add an upper bound to the last color, which doesn't do much but shouldn't fail
    step = cm.StepColormap(
        colors=["black", "red", "lime", "blue"],
        index=[1, 2, 4, 5, 10],
    )
    assert step(4.99) == green
    assert step(5) == blue
    assert step(10) == blue
    assert step(20) == blue


def test_linear_color_indexing():
    linear = cm.LinearColormap(
        colors=["black", "red", "lime", "blue"],
        index=[1, 2, 4, 5],
    )
    assert linear(1) == black
    assert linear(2) == red
    assert linear(4) == green
    assert linear(5) == blue
    assert linear(3) == "#7f7f00ff"


def test_linear_to_step():
    some_list = [30.6, 50, 51, 52, 53, 54, 55, 60, 70, 100]
    lc = cm.linear.YlOrRd_06
    lc.to_step(n=12)
    lc.to_step(index=[0, 2, 4, 6, 8, 10])
    lc.to_step(data=some_list, n=12)
    lc.to_step(data=some_list, n=12, method="linear")
    lc.to_step(data=some_list, n=12, method="log")
    lc.to_step(data=some_list, n=30, method="quantiles")
    lc.to_step(data=some_list, quantiles=[0, 0.3, 0.7, 1])
    lc.to_step(data=some_list, quantiles=[0, 0.3, 0.7, 1], round_method="int")
    lc.to_step(data=some_list, quantiles=[0, 0.3, 0.7, 1], round_method="log10")


def test_step_to_linear():
    step = cm.StepColormap(
        ["green", "yellow", "red"],
        vmin=3.0,
        vmax=10.0,
        index=[3, 4, 8, 10],
        caption="step",
    )
    step.to_linear()


def test_linear_object():
    cm.linear.OrRd_06._repr_html_()
    cm.linear.PuBu_06.to_step(12)
    cm.linear.YlGn_06.scale(3, 12)
    cm.linear._repr_html_()


def test_step_object():
    cm.step.OrRd_06._repr_html_()
    cm.step.PuBu_06.to_linear()
    cm.step.YlGn_06.scale(3, 12)
    cm.step._repr_html_()


@pytest.mark.parametrize(
    "max_labels,expected",
    [
        (10, [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]),
        (5, [0.0, "", 2.0, "", 4.0, "", 6.0, "", 8.0, ""]),
        (3, [0.0, "", "", "", 4.0, "", "", "", 8.0, "", "", ""]),
    ],
)
def test_max_labels_linear(max_labels, expected):
    colorbar = cm.LinearColormap(["red"] * 10, vmin=0, vmax=9, max_labels=max_labels)
    try:
        colorbar.render()
    except AssertionError:  # rendering outside parent Figure raises error
        pass
    assert colorbar.tick_labels == expected


@pytest.mark.parametrize(
    "max_labels,expected",
    [
        (10, [0.0, "", 2.0, "", 4.0, "", 6.0, "", 8.0, "", 10.0, ""]),
        (5, [0.0, "", "", 3.0, "", "", 6.0, "", "", 9.0, "", ""]),
        (3, [0.0, "", "", "", 4.0, "", "", "", 8.0, "", "", ""]),
    ],
)
def test_max_labels_step(max_labels, expected):
    colorbar = cm.StepColormap(
        ["red", "blue"] * 5,
        vmin=0,
        vmax=10,
        max_labels=max_labels,
    )
    try:
        colorbar.render()
    except AssertionError:  # rendering outside parent Figure raises error
        pass
    assert colorbar.tick_labels == expected


def _render_in_figure(colormap):
    figure = Figure()
    figure.add_child(colormap)
    return figure.render()


@pytest.mark.parametrize("cls", [cm.LinearColormap, cm.StepColormap])
def test_tick_locale_default_unchanged(cls):
    colormap = cls(["red", "blue"], vmin=0, vmax=1234.56)
    assert colormap.tick_locale is None
    out = _render_in_figure(colormap)
    assert ".tickFormat(" not in out
    assert "Intl.NumberFormat" not in out


@pytest.mark.parametrize("cls", [cm.LinearColormap, cm.StepColormap])
@pytest.mark.parametrize(
    "locale",
    ["en-US", "fr-FR", "de-DE", "es-419", "ar-EG-u-nu-latn"],
)
def test_tick_locale_rendered(cls, locale):
    colormap = cls(["red", "blue"], vmin=0, vmax=1234.56, tick_locale=locale)
    out = _render_in_figure(colormap)
    name = colormap.get_name()
    assert f"{name}.xAxis.tickFormat(" in out
    assert f"new Intl.NumberFormat({json.dumps(locale)})" in out
    assert "d3.locale" not in out


@pytest.mark.parametrize(
    "locale",
    [
        "",
        "   ",
        "en_US",
        "en-",
        "-en",
        "en--US",
        "en US",
        "123",
        "<script>alert(1)</script>",
        "a-foo",
        123,
        True,
        ["fr-FR"],
    ],
)
def test_tick_locale_invalid(locale):
    with pytest.raises(ValueError, match="tick_locale must be a BCP 47"):
        cm.LinearColormap(["red", "blue"], tick_locale=locale)
    with pytest.raises(ValueError, match="tick_locale must be a BCP 47"):
        cm.StepColormap(["red", "blue"], tick_locale=locale)

    colormap = cm.LinearColormap(["red", "blue"])
    with pytest.raises(ValueError, match="tick_locale must be a BCP 47"):
        colormap.tick_locale = locale
    assert colormap.tick_locale is None


def test_tick_locale_setter_and_reset():
    colormap = cm.StepColormap(["red", "blue"], vmin=0, vmax=1000)
    colormap.tick_locale = "fr-FR"
    assert colormap.tick_locale == "fr-FR"
    assert 'new Intl.NumberFormat("fr-FR")' in _render_in_figure(colormap)

    colormap.tick_locale = None
    assert colormap.tick_locale is None
    assert "Intl.NumberFormat" not in _render_in_figure(colormap)


def test_tick_locale_propagates_across_conversions_and_scaling():
    linear = cm.LinearColormap(["red", "blue"], tick_locale="fr-FR")
    step = cm.StepColormap(["red", "blue"], tick_locale="de-DE")

    assert linear.to_step(3).tick_locale == "fr-FR"
    assert linear.scale(0, 1000).tick_locale == "fr-FR"
    assert step.to_linear().tick_locale == "de-DE"
    assert step.scale(0, 1000).tick_locale == "de-DE"

    # Mutating after construction should also propagate.
    linear.tick_locale = "en-US"
    assert linear.to_step(3).tick_locale == "en-US"
    assert linear.scale(0, 1000).tick_locale == "en-US"

    # Setting tick_locale on a scaled built-in colormap must not mutate the built-in.
    scaled = cm.linear.YlOrRd_06.scale(0, 1000)
    scaled.tick_locale = "fr-FR"
    assert cm.linear.YlOrRd_06.tick_locale is None


def test_tick_locale_multiple_colormaps_isolated_and_pickleable():
    figure = Figure()
    cm_en = cm.LinearColormap(["red", "blue"], vmin=0, vmax=1000, tick_locale="en-US")
    cm_fr = cm.StepColormap(["red", "blue"], vmin=0, vmax=1000, tick_locale="fr-FR")
    cm_default = cm.LinearColormap(["red", "blue"], vmin=0, vmax=1000)
    cm_en.add_to(figure)
    cm_fr.add_to(figure)
    cm_default.add_to(figure)

    out = figure.render()
    assert f"{cm_en.get_name()}.xAxis.tickFormat(" in out
    assert f"{cm_fr.get_name()}.xAxis.tickFormat(" in out
    assert f"{cm_default.get_name()}.xAxis.tickFormat(" not in out
    assert "d3.locale" not in out

    restored = pickle.loads(pickle.dumps(cm_fr))
    assert restored.tick_locale == "fr-FR"
    assert 'new Intl.NumberFormat("fr-FR")' in _render_in_figure(restored)


@pytest.mark.parametrize(
    "locale,expected",
    [
        ("en-US", ["0", "-1,234.56", "1,234.56", "1,234,567.89", "", "", "", "low"]),
        (
            "fr-FR",
            [
                "0",
                "-1\u202f234,56",
                "1\u202f234,56",
                "1\u202f234\u202f567,89",
                "",
                "",
                "",
                "low",
            ],
        ),
        ("de-DE", ["0", "-1.234,56", "1.234,56", "1.234.567,89", "", "", "", "low"]),
    ],
)
@pytest.mark.parametrize("cls", [cm.LinearColormap, cm.StepColormap])
def test_tick_locale_js_formatter_execution(cls, locale, expected):
    if shutil.which("node") is None:
        pytest.skip("node is not installed")

    colormap = cls(["red", "blue"], vmin=-1234.56, vmax=1234567.89, tick_locale=locale)
    name = colormap.get_name()
    rendered = _render_in_figure(colormap)
    match = re.search(
        rf"({re.escape(name)}\.xAxis\.tickFormat\(.*?\)\);)",
        rendered,
        flags=re.DOTALL,
    )
    assert match is not None

    script = f"""
    const {name} = {{
        xAxis: {{
            fn: null,
            tickFormat(fn) {{ this.fn = fn; return this; }},
        }},
    }};
    {match.group(1)}
    const samples = [0, -1234.56, 1234.56, 1234567.89, "", null, undefined, "low"];
    console.log(JSON.stringify(samples.map({name}.xAxis.fn)));
    """
    result = subprocess.run(
        ["node", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(result.stdout) == expected


def test_tick_locale_multiple_colormaps_js_isolation():
    if shutil.which("node") is None:
        pytest.skip("node is not installed")

    figure = Figure()
    cm_en = cm.LinearColormap(["red", "blue"], vmin=0, vmax=10000, tick_locale="en-US")
    cm_fr = cm.StepColormap(["red", "blue"], vmin=0, vmax=10000, tick_locale="fr-FR")
    cm_en.add_to(figure)
    cm_fr.add_to(figure)
    rendered = figure.render()

    snippets = []
    for colormap in (cm_en, cm_fr):
        name = colormap.get_name()
        match = re.search(
            rf"({re.escape(name)}\.xAxis\.tickFormat\(.*?\)\);)",
            rendered,
            flags=re.DOTALL,
        )
        assert match is not None
        snippets.append((name, match.group(1)))

    n1, s1 = snippets[0]
    n2, s2 = snippets[1]
    script = f"""
    const makeStub = () => ({{
        xAxis: {{ fn: null, tickFormat(fn) {{ this.fn = fn; return this; }} }},
    }});
    const {n1} = makeStub();
    const {n2} = makeStub();
    {s1}
    {s2}
    console.log(JSON.stringify([
        {n1}.xAxis.fn(1234.5),
        {n2}.xAxis.fn(1234.5),
        {n1}.xAxis.fn(""),
        {n2}.xAxis.fn(""),
    ]));
    """
    result = subprocess.run(
        ["node", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(result.stdout) == ["1,234.5", "1\u202f234,5", "", ""]


def test_tick_locale_empty_string_placeholders_from_legend_scaler():
    if shutil.which("node") is None:
        pytest.skip("node is not installed")

    colorbar = cm.StepColormap(
        ["red", "blue"] * 5,
        vmin=0,
        vmax=10000,
        max_labels=5,
        tick_locale="fr-FR",
    )
    rendered = _render_in_figure(colorbar)
    assert "" in colorbar.tick_labels
    name = colorbar.get_name()
    match = re.search(
        rf"({re.escape(name)}\.xAxis\.tickFormat\(.*?\)\);)",
        rendered,
        flags=re.DOTALL,
    )
    assert match is not None
    script = f"""
    const {name} = {{
        xAxis: {{ fn: null, tickFormat(fn) {{ this.fn = fn; return this; }} }},
    }};
    {match.group(1)}
    const ticks = {json.dumps(list(colorbar.tick_labels))};
    console.log(JSON.stringify(ticks.map({name}.xAxis.fn)));
    """
    result = subprocess.run(
        ["node", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    formatted = json.loads(result.stdout)
    for raw, out in zip(colorbar.tick_labels, formatted):
        if raw == "":
            assert out == ""
        else:
            assert out != ""
            assert "\u202f" in out or raw < 1000
