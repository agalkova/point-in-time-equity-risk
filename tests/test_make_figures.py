import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd

from scripts import make_figures as figures


class FigureTests(unittest.TestCase):
    def test_annual_footnote_requires_a_shared_cutoff_in_the_last_year(self):
        annual = pd.DataFrame(
            {
                "universe": ["S&P 500", "S&P 400"],
                "year": [2027, 2027],
                "mean_daily_rank_ic": [0.1, 0.2],
            }
        )
        for cutoffs, marked in [
            (None, False),
            (["2027-06-15", None], False),
            (["2027-06-15", "2027-06-16"], False),
            (["2026-08-04"] * 2, False),
            (["2027-06-15"] * 2, True),
        ]:
            table = annual if cutoffs is None else annual.assign(cutoff_date=cutoffs)
            for narrow in (False, True):
                with (
                    self.subTest(cutoffs=cutoffs, narrow=narrow),
                    patch.object(figures.fs, "save") as save,
                ):
                    figures.annual_figure(table, narrow=narrow)
                    fig = save.call_args.args[0]
                    self.addCleanup(figures.plt.close, fig)
                    axis = fig.axes[0]
                    self.assertEqual(axis.get_xticklabels()[-1].get_text().endswith("*"), marked)
                    self.assertEqual(axis.get_xlabel(), "*Through 2027-06-15" if marked else "")
                    self.assertFalse(any("2026" in text.get_text() for text in fig.texts))

    def test_redraw_uses_published_tables_even_with_local_outputs(self):
        with TemporaryDirectory() as tmp, patch.object(figures, "TABLES", Path(tmp)):
            for spec in figures.UNIVERSES.values():
                for key in ("predictions", "annual"):
                    (Path(tmp) / spec[key]).touch()
            deciles, annual = figures.load_tables()
            for table, filename in [
                (deciles, "decile_event_rates.csv"),
                (annual, "annual_rank_ic.csv"),
            ]:
                pd.testing.assert_frame_equal(table, pd.read_csv(figures.OUT / "data" / filename))

    def test_partial_rebuild_lists_missing_inputs(self):
        with TemporaryDirectory() as tmp, patch.object(figures, "TABLES", Path(tmp)):
            (Path(tmp) / "modern_model_annual.csv").touch()
            with self.assertRaises(FileNotFoundError) as error:
                figures.load_tables(rebuild=True)
            for filename in (
                "modern_model_predictions.csv.gz",
                "v08_sp400_predictions.csv.gz",
                "v08_sp400_annual.csv",
            ):
                self.assertIn(filename, str(error.exception))

    def test_annual_chart_shows_negative_and_positive_values(self):
        annual = pd.DataFrame(
            {
                "universe": ["S&P 500", "S&P 400"],
                "year": [2026, 2026],
                "mean_daily_rank_ic": [-0.2, 0.45],
            }
        )
        with patch.object(figures.fs, "save") as save:
            figures.annual_figure(annual, narrow=False)
        fig, _, _, description = save.call_args.args
        self.addCleanup(figures.plt.close, fig)
        low, high = fig.axes[0].get_ylim()
        self.assertLessEqual(low, -0.2)
        self.assertGreaterEqual(high, 0.45)
        self.assertIn("-0.20 to 0.45", description)
