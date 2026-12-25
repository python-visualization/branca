:mod:`branca.colormap`
----------------------

Formatting legend tick numbers
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Pass a BCP 47 locale tag via ``tick_locale`` (or assign
``colormap.tick_locale`` after construction, for example on a Folium
``Choropleth.color_scale``) to format rendered legend tick numbers with
``Intl.NumberFormat`` without changing the system locale:

.. code-block:: python

    import branca.colormap as cm
    from branca.element import Figure

    figure = Figure()
    cmap = cm.LinearColormap(
        ["blue", "red"],
        vmin=0,
        vmax=1234.56,
        tick_locale="fr-FR",
    )
    cmap.add_to(figure)
    html = figure.render()

When ``tick_locale`` is ``None`` (the default), the legend keeps D3's default
tick formatting.

.. automodule:: branca.colormap
   :members:
   :undoc-members:
   :show-inheritance:
