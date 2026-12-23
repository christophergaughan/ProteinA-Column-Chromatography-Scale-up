import math
import unittest

from protein_a_scaleup import (
    Column,
    binding_capacity_g,
    feed_mass_g,
    required_resin_volume_ml,
    scale_up,
)


class ColumnTests(unittest.TestCase):
    def setUp(self):
        self.column = Column(diameter_cm=1, bed_height_cm=20)

    def test_area_and_volume(self):
        self.assertAlmostEqual(self.column.area_cm2, math.pi / 4)
        self.assertAlmostEqual(self.column.bed_volume_ml, 5 * math.pi)

    def test_volume_constructor_round_trip(self):
        rebuilt = Column.from_bed_volume(self.column.bed_volume_ml, 20)
        self.assertAlmostEqual(rebuilt.diameter_cm, 1)
        self.assertAlmostEqual(rebuilt.bed_height_cm, 20)

    def test_liter_column_volume(self):
        self.assertAlmostEqual(Column(60, 20).bed_volume_ml / 1000, 18 * math.pi)

    def test_minute_hour_conversion(self):
        self.assertAlmostEqual(self.column.flow_rate_ml_min(60), math.pi / 4)

    def test_nominal_residence_time(self):
        flow = self.column.flow_rate_ml_min(200)
        self.assertAlmostEqual(self.column.residence_time_min(flow), 6)
        self.assertAlmostEqual(self.column.flow_for_residence_time_ml_min(6), flow)

    def test_invalid_dimensions(self):
        for value in (0, -1, float("nan"), float("inf"), -float("inf"), True, "1", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    Column(value, 20)
                with self.assertRaises(ValueError):
                    Column(1, value)
                with self.assertRaises(ValueError):
                    Column.from_bed_volume(value, 20)
                with self.assertRaises(ValueError):
                    Column.from_bed_volume(100, value)

    def test_invalid_flow_and_residence_time(self):
        for value in (0, -1, float("nan"), float("inf"), False, "6", None):
            with self.subTest(value=value):
                for method in (
                    self.column.flow_rate_ml_min,
                    self.column.flow_for_residence_time_ml_min,
                    self.column.residence_time_min,
                ):
                    with self.assertRaises(ValueError):
                        method(value)


class CapacityTests(unittest.TestCase):
    def test_feed_mass(self):
        self.assertEqual(feed_mass_g(2000, 5), 10000)

    def test_mg_to_g_capacity(self):
        column = Column.from_bed_volume(1000, 20)
        self.assertAlmostEqual(binding_capacity_g(column, 50, 0.8), 40)

    def test_required_resin_volume(self):
        self.assertAlmostEqual(required_resin_volume_ml(100, 50, 0.8), 2500)

    def test_multiple_cycles(self):
        self.assertAlmostEqual(required_resin_volume_ml(100, 50, 0.8, cycles=5), 500)

    def test_full_capacity_utilization(self):
        self.assertAlmostEqual(required_resin_volume_ml(100, 50, 1), 2000)

    def test_invalid_loads_and_dbc(self):
        for value in (0, -1, float("nan"), float("inf"), True, "50", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    required_resin_volume_ml(value, 50)
                with self.assertRaises(ValueError):
                    required_resin_volume_ml(100, value)
                with self.assertRaises(ValueError):
                    binding_capacity_g(Column(1, 20), value)

    def test_invalid_utilization(self):
        for value in (0, -0.1, 1.01, float("nan"), float("inf"), True, "0.8"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    required_resin_volume_ml(100, 50, value)
                with self.assertRaises(ValueError):
                    binding_capacity_g(Column(1, 20), 50, value)

    def test_invalid_cycles(self):
        for value in (0, -1, 1.5, 2.0, True, "2", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    required_resin_volume_ml(100, 50, cycles=value)

    def test_invalid_feed_inputs(self):
        for value in (0, -1, float("inf"), float("nan"), False, "5"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    feed_mass_g(value, 5)
                with self.assertRaises(ValueError):
                    feed_mass_g(20, value)


class ScaleUpTests(unittest.TestCase):
    def test_worked_example(self):
        result = scale_up(Column(1, 20), 100, 50, 6, 0.8)
        self.assertAlmostEqual(result.target.bed_volume_ml, 2500)
        self.assertAlmostEqual(result.target.diameter_cm, math.sqrt(500 / math.pi))
        self.assertEqual(result.target.bed_height_cm, 20)
        self.assertAlmostEqual(result.flow_rate_ml_min, 2500 / 6)
        self.assertAlmostEqual(result.linear_velocity_cm_h, 200)
        self.assertAlmostEqual(result.as_dict()["capacity_per_cycle_g"], 100)

    def test_area_volume_and_flow_scale_consistently(self):
        reference = Column(1, 20)
        result = scale_up(reference, 100, 50, 6)
        factor = result.area_scale_factor
        self.assertAlmostEqual(result.target.bed_volume_ml / reference.bed_volume_ml, factor)
        self.assertAlmostEqual((result.target.diameter_cm / reference.diameter_cm) ** 2, factor)
        reference_flow = reference.flow_for_residence_time_ml_min(6)
        self.assertAlmostEqual(result.flow_rate_ml_min / reference_flow, factor)

    def test_cycles_preserve_total_load_accounting(self):
        result = scale_up(Column(1, 20), 100, 50, 6, cycles=5)
        data = result.as_dict()
        self.assertAlmostEqual(result.target.bed_volume_ml, 500)
        self.assertAlmostEqual(data["load_per_cycle_g"], 20)
        self.assertAlmostEqual(data["capacity_per_cycle_g"] * data["cycles"], 100)

    def test_can_size_a_smaller_column(self):
        result = scale_up(Column(60, 20), 100, 50, 6)
        self.assertLess(result.area_scale_factor, 1)

    def test_invalid_requested_residence_time(self):
        for value in (0, -1, float("inf"), float("nan"), True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                scale_up(Column(1, 20), 100, 50, value)


if __name__ == "__main__":
    unittest.main()
