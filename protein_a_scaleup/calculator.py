"""Cylindrical packed-bed sizing; not a hydraulic or breakthrough model."""

from dataclasses import dataclass
from math import isfinite, pi, sqrt
from numbers import Real


def _positive(value: float, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a positive finite number")
    try:
        valid = isfinite(value) and value > 0
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError(f"{name} must be a positive finite number")


def _utilization(value: float) -> None:
    _positive(value, "capacity_utilization")
    if value > 1:
        raise ValueError("capacity_utilization must be in (0, 1]")


def _cycles(value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError("cycles must be a positive integer")


@dataclass(frozen=True)
class Column:
    """Cylindrical packed bed; dimensions in cm, volume in mL (= cm³)."""

    diameter_cm: float
    bed_height_cm: float

    def __post_init__(self) -> None:
        _positive(self.diameter_cm, "diameter_cm")
        _positive(self.bed_height_cm, "bed_height_cm")

    @property
    def area_cm2(self) -> float:
        return pi * (self.diameter_cm / 2) ** 2

    @property
    def bed_volume_ml(self) -> float:
        return self.area_cm2 * self.bed_height_cm

    @classmethod
    def from_bed_volume(cls, bed_volume_ml: float, bed_height_cm: float) -> "Column":
        _positive(bed_volume_ml, "bed_volume_ml")
        _positive(bed_height_cm, "bed_height_cm")
        return cls(sqrt(4 * bed_volume_ml / (pi * bed_height_cm)), bed_height_cm)

    def flow_rate_ml_min(self, linear_velocity_cm_h: float) -> float:
        """Convert superficial velocity in cm/h to volumetric flow in mL/min."""
        _positive(linear_velocity_cm_h, "linear_velocity_cm_h")
        return linear_velocity_cm_h * self.area_cm2 / 60

    def flow_for_residence_time_ml_min(self, residence_time_min: float) -> float:
        _positive(residence_time_min, "residence_time_min")
        return self.bed_volume_ml / residence_time_min

    def residence_time_min(self, flow_rate_ml_min: float) -> float:
        """Nominal bed-volume residence time, not interstitial or pore time."""
        _positive(flow_rate_ml_min, "flow_rate_ml_min")
        return self.bed_volume_ml / flow_rate_ml_min

    def as_dict(self) -> dict:
        return {
            "diameter_cm": self.diameter_cm,
            "bed_height_cm": self.bed_height_cm,
            "area_cm2": self.area_cm2,
            "bed_volume_ml": self.bed_volume_ml,
        }


def feed_mass_g(feed_volume_l: float, titer_g_l: float) -> float:
    """Target mass in g, assuming the titer refers to the molecule of interest."""
    _positive(feed_volume_l, "feed_volume_l")
    _positive(titer_g_l, "titer_g_l")
    return feed_volume_l * titer_g_l


def binding_capacity_g(
    column: Column, dbc_mg_ml: float, capacity_utilization: float = 0.8
) -> float:
    """Allowable load per cycle; user must supply a condition-appropriate DBC."""
    _positive(dbc_mg_ml, "dbc_mg_ml")
    _utilization(capacity_utilization)
    return column.bed_volume_ml * dbc_mg_ml * capacity_utilization / 1000


def required_resin_volume_ml(
    load_mass_g: float,
    dbc_mg_ml: float,
    capacity_utilization: float = 0.8,
    cycles: int = 1,
) -> float:
    """Assume equal loading and unchanged usable capacity across planned cycles."""
    _positive(load_mass_g, "load_mass_g")
    _positive(dbc_mg_ml, "dbc_mg_ml")
    _utilization(capacity_utilization)
    _cycles(cycles)
    return load_mass_g * 1000 / (dbc_mg_ml * capacity_utilization * cycles)


@dataclass(frozen=True)
class ScaleUpResult:
    reference: Column
    target: Column
    load_mass_g: float
    dbc_mg_ml: float
    capacity_utilization: float
    residence_time_min: float
    cycles: int

    @property
    def area_scale_factor(self) -> float:
        return self.target.area_cm2 / self.reference.area_cm2

    @property
    def flow_rate_ml_min(self) -> float:
        return self.target.flow_for_residence_time_ml_min(self.residence_time_min)

    @property
    def linear_velocity_cm_h(self) -> float:
        return self.target.bed_height_cm * 60 / self.residence_time_min

    def as_dict(self) -> dict:
        return {
            "reference_column": self.reference.as_dict(),
            "target_column": self.target.as_dict(),
            "area_scale_factor": self.area_scale_factor,
            "load_mass_g": self.load_mass_g,
            "dbc_mg_ml": self.dbc_mg_ml,
            "capacity_utilization": self.capacity_utilization,
            "cycles": self.cycles,
            "load_per_cycle_g": self.load_mass_g / self.cycles,
            "capacity_per_cycle_g": binding_capacity_g(
                self.target, self.dbc_mg_ml, self.capacity_utilization
            ),
            "residence_time_min": self.residence_time_min,
            "linear_velocity_cm_h": self.linear_velocity_cm_h,
            "reference_flow_rate_ml_min": (
                self.reference.flow_for_residence_time_ml_min(self.residence_time_min)
            ),
            "target_flow_rate_ml_min": self.flow_rate_ml_min,
        }


def scale_up(
    reference: Column,
    load_mass_g: float,
    dbc_mg_ml: float,
    residence_time_min: float,
    capacity_utilization: float = 0.8,
    cycles: int = 1,
) -> ScaleUpResult:
    """Size an ideal column at the reference bed height and requested residence time.

    Both scales are evaluated at the supplied residence time. DBC is an input,
    not a predicted function of residence time, resin age, or feed composition.
    """
    _positive(residence_time_min, "residence_time_min")
    volume = required_resin_volume_ml(
        load_mass_g, dbc_mg_ml, capacity_utilization, cycles
    )
    target = Column.from_bed_volume(volume, reference.bed_height_cm)
    return ScaleUpResult(
        reference, target, load_mass_g, dbc_mg_ml,
        capacity_utilization, residence_time_min, cycles
    )
