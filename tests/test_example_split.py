import unittest

import pandas as pd

from scripts.run_example_pipeline import split_example


class ExampleSplitTests(unittest.TestCase):
    def test_training_labels_end_before_first_test_date(self):
        dates = pd.bdate_range("2024-01-01", periods=12)
        frame = pd.DataFrame({"date": dates[[0, 1, 2, 4, 5, 6, 8, 9, 10, 11]]})
        train, test = split_example(frame, dates, horizon=3)

        # Day 5's label ends on day 8. Day 6's ends on the first test day (9).
        self.assertEqual(list(train["date"]), list(dates[[0, 1, 2, 4, 5]]))
        self.assertEqual(list(test["date"]), list(dates[[9, 10, 11]]))
