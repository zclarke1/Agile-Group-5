import unittest
import numpy as np
import pandas as pd
from Analytics.Best_Midfielders import top_midfielders
from Analytics.Best_Defenders import top_defenders


def sample(position='Midfielder'):
    return pd.DataFrame({
        'Name': ['A', 'B'], 'Club': ['Club A', 'Club B'],
        'Position': [position, position], 'Appearances': [20, 20],
        'Assists': [20, 0], 'Big_chances_created': [20, 0],
        'Tackles': [20, 0], 'Goals': [20, 0],
        'Interceptions': [20, 0], 'Clearances': [20, 0],
        'Errors_leading_to_goal': [0, 20]})


class PositionTests(unittest.TestCase):
    def test_known_midfielder_scores(self):
        # All four z-scores are +1 for A and -1 for B.
        result = top_midfielders(sample())
        self.assertEqual(result.Name.tolist(), ['A', 'B'])
        np.testing.assert_allclose(result.Midfielder_Score, [1, -1])

    def test_known_defender_scores(self):
        result = top_defenders(sample('Defender'))
        np.testing.assert_allclose(result.Defender_Score, [1, -1])

    def test_errors_reduce_score(self):
        df = sample('Defender')
        df[['Tackles', 'Interceptions', 'Clearances']] = 20
        result = top_defenders(df)
        self.assertEqual(result.Name.tolist(), ['A', 'B'])
        np.testing.assert_allclose(result.Defender_Score, [.15, -.15])

    def test_positions_and_appearance_threshold(self):
        for position, fn in [('Midfielder', top_midfielders), ('Defender', top_defenders)]:
            df = pd.concat([sample(position)] * 2, ignore_index=True)
            df['Name'] = ['Eligible', 'Too few', 'Wrong position', 'Zero games']
            df.loc[1, 'Appearances'] = 19
            df.loc[2, 'Position'] = 'Forward'
            df.loc[3, 'Appearances'] = 0
            self.assertEqual(fn(df).Name.tolist(), ['Eligible'])

    def test_equal_rates_are_equal_scores(self):
        df = sample()
        df.loc[1, 'Appearances'] = 40
        for c in ['Assists', 'Big_chances_created', 'Tackles', 'Goals']:
            df[c] = [10, 20]
        np.testing.assert_allclose(top_midfielders(df).Midfielder_Score, 0)

    def test_empty_and_single_player(self):
        for position, fn, score in [('Midfielder', top_midfielders, 'Midfielder_Score'),
                                     ('Defender', top_defenders, 'Defender_Score')]:
            self.assertTrue(fn(sample(position).iloc[:0]).empty)
            self.assertEqual(fn(sample(position).iloc[:1])[score].iloc[0], 0)

    def test_invalid_metrics_excluded(self):
        for bad in [None, 'NULL', '', 'bad', np.inf, -1]:
            df = sample().astype({'Tackles': object})
            df.loc[1, 'Tackles'] = bad
            self.assertEqual(top_midfielders(df).Name.tolist(), ['A'])

    def test_csv_headers_and_numeric_strings(self):
        df = sample().rename(columns=lambda c: c.replace('_', ' '))
        df['Appearances'] = ['20', '20']
        np.testing.assert_allclose(top_midfielders(df).Midfielder_Score, [1, -1])

    def test_missing_column_explained(self):
        with self.assertRaisesRegex(ValueError, 'Assists'):
            top_midfielders(sample().drop(columns='Assists'))

    def test_top_ten_and_stable_ties(self):
        df = pd.concat([sample().iloc[:1]] * 12, ignore_index=True)
        df['Name'] = [str(i) for i in range(12)]
        self.assertEqual(top_midfielders(df).Name.tolist(), [str(i) for i in range(10)])

    def test_input_not_changed(self):
        df = sample()
        before = df.copy(deep=True)
        top_midfielders(df)
        pd.testing.assert_frame_equal(df, before)


if __name__ == '__main__':
    unittest.main()
