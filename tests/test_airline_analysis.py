import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import airline_analysis as a


def example():
    rows = []
    for i, (cabin, dep, arr, sat, wifi) in enumerate([
        ("Business", 0, 0, "satisfied", 0),
        ("Business", 2, 3, "neutral or dissatisfied", 3),
        ("Eco Plus", 0, 0, "satisfied", 5),
        ("Eco Plus", 8, 0, "neutral or dissatisfied", 1),
        ("Eco", 0, 0, "satisfied", 4),
        ("Eco", 1, 0, "neutral or dissatisfied", 2),
    ]):
        row = dict(id=i, Gender="Female", Age=30, Class=cabin)
        row.update({"Customer Type":"Loyal Customer", "Type of Travel":"Business travel",
                    "Flight Distance":1000, a.DEP:dep, a.ARR:arr, "satisfaction":sat})
        row.update({s: (4 if sat == "satisfied" else 2) for s in a.SERVICES})
        row["Inflight wifi service"] = wifi
        rows.append(row)
    return pd.DataFrame(rows)


class AnalysisTests(unittest.TestCase):
    def test_engineering(self):
        d = a.engineer(example())
        self.assertEqual(d[a.TARGET].tolist(), [1,0,1,0,1,0])
        self.assertEqual(d.Total_Delay.tolist(), [0,5,0,8,0,1])
        self.assertEqual(d.Delay_Flag.tolist(), [0,1,0,1,0,1])
        self.assertNotIn("id", d)

    def test_missing_arrival(self):
        raw = example()
        raw.loc[1, a.ARR] = np.nan
        self.assertEqual(len(a.engineer(raw)), 5)

    def test_duplicate_id(self):
        raw = example()
        raw.loc[1, "id"] = raw.loc[0, "id"]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            a.engineer(raw)

    def test_unexpected_missing(self):
        raw = example()
        raw.loc[1, "Seat comfort"] = np.nan
        with self.assertRaisesRegex(ValueError, "Unexpected missing"):
            a.engineer(raw)

    def test_invalid_service_rating(self):
        raw = example()
        raw.loc[0, "Seat comfort"] = 6
        with self.assertRaisesRegex(ValueError, "service rating"):
            a.engineer(raw)

    def test_published_aggregates(self):
        root = Path(__file__).resolve().parents[1]
        tables = {n: pd.read_csv(root / "results" / (n + ".csv")) for n in a.TABLES}
        a.verify_reference(tables)
        rates = tables["class_satisfaction"].set_index("cabin")
        self.assertEqual(rates.loc["Overall", "satisfied"], 56262)
        delay = tables["delay_satisfaction"].pivot(index="cabin",columns="delay_flag",values="rate_pct")
        self.assertAlmostEqual(delay.loc["Eco Plus", 0] - delay.loc["Eco Plus", 1], 10.2483148266, places=8)
        wifi = tables["wifi_zero_sensitivity"].set_index("cabin")
        self.assertTrue((wifi.n_all == wifi.n_wifi_zero + wifi.n_wifi_rated).all())
        self.assertEqual(wifi.loc["Overall","n_wifi_zero"],3908)
        self.assertTrue((wifi.pearson_r_zero_excluded > wifi.pearson_r_zero_retained).all())
        services = tables["service_associations"]
        s = services[(services.cabin == "Eco") & services.variable.isin(a.SERVICES)]
        self.assertEqual(s.sort_values("pearson_r", ascending=False).iloc[2].variable, "Ease of Online booking")


if __name__ == "__main__":
    unittest.main()
