import json

from branca.element import Element, Figure


def test_figure_serialization_depth():
    figure = Figure()
    Element().add_to(figure.html, name="content")

    assert set(figure.to_dict(depth=0)) == {"name", "id"}
    shallow = json.loads(figure.to_json(depth=1))
    for section in ("header", "html", "script"):
        assert set(shallow[section]) == {"name", "id"}

    assert "content" in figure.to_dict()["html"]["children"]
