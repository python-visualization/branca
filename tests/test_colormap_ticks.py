"""A map's legend should be independent of the order in which maps render."""

from unittest import TestCase

from branca.colormap import LinearColormap, StepColormap
from branca.element import Figure


def palette(**kwargs):
    return LinearColormap(
        ["blue", "white", "red"],
        index=[0, 5, 10],
        vmin=0,
        vmax=10,
        **kwargs,
    )


def render(colormap):
    figure = Figure()
    colormap.add_to(figure)
    figure.render()
    return colormap.tick_labels


class TestAutomaticTicks(TestCase):
    def test_render_before_conversion(self):
        source = palette()
        before = source.to_step(n=4)
        self.assertEqual(render(source), [0, 5, 10])
        after = source.to_step(n=4)

        self.assertIsNone(after.tick_labels)
        self.assertEqual(render(before), render(after))
        self.assertEqual(after.tick_labels, [0, 2.5, 5, 7.5, 10])
        self.assertEqual(source.tick_labels, [0, 5, 10])

    def test_custom_breaks_are_used_after_render(self):
        source = palette()
        render(source)
        breaks = [0, 1, 3, 9, 10]

        step = source.to_step(index=breaks)

        self.assertEqual(render(step), breaks)
        self.assertEqual(source.index, [0, 5, 10])

    def test_new_data_domain_replaces_old_legend(self):
        source = palette()
        render(source)

        step = source.to_step(data=[20, 30, 40], n=2)

        self.assertEqual(render(step), [20, 30, 40])
        self.assertEqual(step.vmin, 20)
        self.assertEqual(step.vmax, 40)

    def test_source_label_budget_does_not_leak(self):
        source = palette(max_labels=2)
        labels = render(source)
        self.assertIn("", labels)

        step = source.to_step(n=5, max_labels=10)

        self.assertEqual(render(step), [0, 2, 4, 6, 8, 10])
        self.assertIs(source.tick_labels, labels)

    def test_target_label_budget_is_applied(self):
        source = palette()
        render(source)
        step = source.to_step(n=5, max_labels=3)

        self.assertEqual(render(step), [0, "", 4, "", 8, ""])

    def test_render_again_after_changing_label_budget(self):
        for source in (palette(), palette().to_step(n=4)):
            with self.subTest(colormap=type(source)):
                render(source)
                source.max_labels = 2
                self.assertIn("", render(source))
                source.max_labels = 10
                self.assertEqual(render(source), source.index)

    def test_render_again_after_changing_breaks(self):
        step = palette().to_step(n=3)
        render(step)
        step.index = [0, 2, 7, 10]

        self.assertEqual(render(step), [0, 2, 7, 10])


class TestExplicitTicks(TestCase):
    def test_explicit_ticks_survive_conversion(self):
        for labels in ([0, 4, 10], (0, 5, 10), []):
            with self.subTest(labels=labels):
                source = palette(tick_labels=labels)
                render(source)
                step = source.to_step(n=4)
                self.assertEqual(step.tick_labels, labels)
                self.assertEqual(render(step), labels)

    def test_explicit_ticks_after_first_render(self):
        source = palette()
        render(source)
        source.tick_labels = [1, 6, 9]

        self.assertEqual(render(source), [1, 6, 9])
        self.assertEqual(render(source.to_step(n=4)), [1, 6, 9])

    def test_explicit_values_equal_to_previous_automatic_ticks(self):
        source = palette()
        source.tick_labels = list(render(source))

        step = source.to_step(n=4)

        self.assertEqual(render(step), [0, 5, 10])

    def test_reset_to_automatic(self):
        source = palette(tick_labels=[1, 9])
        render(source)
        source.tick_labels = None

        self.assertEqual(render(source), [0, 5, 10])
        self.assertEqual(render(source.to_step(n=2)), [0, 5, 10])

    def test_step_to_linear_preserves_explicit_positions(self):
        step = StepColormap(
            ["red", "blue"],
            index=[0, 5, 10],
            vmin=0,
            vmax=10,
            tick_labels=[2, 8],
        )
        render(step)

        linear = step.to_linear()

        self.assertEqual(render(linear), [2, 8])
