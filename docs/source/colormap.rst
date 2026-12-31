:mod:`branca.colormap`
----------------------

.. automodule:: branca.colormap
   :members:
   :undoc-members:
   :show-inheritance:

Choosing tick positions
~~~~~~~~~~~~~~~~~~~~~~~

A color scale has two sets of positions. The *index* determines how
values map to colors. The *ticks* determine which values appear along
the legend. You can change one without changing the other.

For example, a temperature map might use three colors with white at
freezing. The legend can show intermediate temperatures too.

.. code-block:: python

    from branca.colormap import LinearColormap
    from branca.element import Figure

    temperature = LinearColormap(
        ["blue", "white", "red"],
        index=[-10, 0, 10],
        vmin=-10,
        vmax=10,
        tick_labels=[-10, -5, 0, 5, 10],
    )
    assert temperature(0) == "#ffffffff"

Converting to steps
^^^^^^^^^^^^^^^^^^^

Suppose the classes of interest are separated at -2 and 2 degrees.
Use the boundaries as the step index. Explicit tick positions stay the
same when converting between continuous and stepped colors on this scale.

.. code-block:: python

    breaks = [-10, -2, 2, 10]
    bands = temperature.to_step(index=breaks)
    assert bands.index == breaks
    assert bands.tick_labels == [-10, -5, 0, 5, 10]

To label the boundaries instead, set the new legend to automatic mode.
The positions are calculated when the map is rendered.

.. code-block:: python

    bands.tick_labels = None
    figure = Figure()
    bands.add_to(figure)
    html = figure.render()
    assert bands.tick_labels == breaks

An empty list and ``None`` serve different purposes. Use ``[]`` to
suppress ticks, or ``None`` to let the legend choose them.

Reusing a rendered scale
^^^^^^^^^^^^^^^^^^^^^^^^

You can display a continuous scale first and then use it to create
several stepped legends. Each automatic legend uses its own boundaries
and label budget, even if the original scale has already been drawn.

.. code-block:: python

    continuous = LinearColormap(
        ["blue", "white", "red"], vmin=-10, vmax=10
    )
    first = Figure()
    continuous.add_to(first)
    first.render()

    second = Figure()
    detailed = continuous.to_step(n=4, max_labels=5)
    detailed.add_to(second)
    second.render()

    assert continuous.tick_labels == [-10, 0, 10]
    assert detailed.tick_labels == [-10, -5, 0, 5, 10]

For many bins, reduce ``max_labels`` to leave space between labels.
The legend can skip intermediate labels without removing any bins.
To select particular values after rendering, assign a new sequence to
``tick_labels``. The next render will use those positions.
