import unittest
import pandas as pd
from dashboard_analytics import enrich, filter_players, sorted_rows, position_scores, team_stats, display_values, metric_label
from data_source import SNAPSHOTS, load_snapshot

class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.df=enrich(pd.DataFrame({'Name':['A','B','C','D'],'Club':['X','X','Y','Y'], 'Position':['Forward','Forward','Midfielder','Forward'], 'Appearances':[30,40,60,10], 'Goals':[20,5,100,9], 'Shots':[40,30,100,0], 'Shots_on_target':[20,10,80,0], 'Offsides':[4,5,0,0], 'Shooting_accuracy':[.5,.33,.8,None]}))
    def test_search_sort_filter(self):
        self.assertEqual(filter_players(self.df, search='a')['Name'].tolist(),['A'])
        self.assertEqual(sorted_rows(filter_players(self.df,position='Forward',minimum=20),'Goals',1)['Name'].tolist(),['A'])
        self.assertEqual(sorted_rows(self.df,'Goals',1,True)['Name'].tolist(),['B'])
    def test_position_cohort(self):
        scores,missing=position_scores(self.df,'Forward')
        self.assertFalse(missing)
        self.assertEqual(set(scores.Name),{'A','B'})
        self.assertEqual(sorted_rows(scores,'Position_Score',1).iloc[0].Name,'A')
    def test_zero_shots(self):
        self.assertTrue(pd.isna(self.df.loc[3,'Shooting_Accuracy']))
    def test_team_accuracy(self):
        self.assertAlmostEqual(team_stats(self.df).set_index('Club').loc['X','Team_Shooting_Accuracy'],30/70)
    def test_missing_stats(self):
        scores,missing=position_scores(self.df,'Midfielder')
        self.assertTrue(scores.empty); self.assertIn('Assists_Per_Appearance',missing)
    def test_percent(self):
        self.assertEqual(display_values(self.df).loc[0,'Shooting_Accuracy'],50)
        self.assertNotEqual(metric_label('Shooting_Accuracy'),metric_label('Shooting_accuracy'))
    def test_snapshots(self):
        for name in SNAPSHOTS:
            self.assertFalse(load_snapshot(name).empty)
    def test_constant_scores(self):
        d=self.df.iloc[:2].copy(); d.loc[:, 'Goals_Per_Appearance']=.4
        scores,missing=position_scores(d,'Forward')
        self.assertTrue(scores.Position_Score.notna().all())

if __name__=='__main__': unittest.main(verbosity=2)
