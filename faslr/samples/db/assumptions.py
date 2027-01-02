"""Define ABC Insurance base values and synthetic annual changes."""

from dataclasses import dataclass
from typing import NamedTuple

ASSUMPTION_VERSION = 1
SEED = 20270101
BASE_YEAR = 2013


class AnnualTrend(NamedTuple):
    """
    Specify proportional changes from the preceding accident year.

    Attributes
    ----------
    exposure : float
        Change in insured vehicle-years.
    rate : float
        Change in premium per vehicle-year.
    frequency : float
        Change in claims per vehicle-year.
    severity : float
        Change in mean cost per claim.
    """

    exposure: float
    rate: float
    frequency: float
    severity: float


# The year identifies the resulting level, so 2014 is the first adjustment.
ANNUAL_TRENDS = {
    2014: AnnualTrend(0.025, 0.020, -0.010, 0.030),
    2015: AnnualTrend(0.030, 0.025, 0.015, 0.035),
    2016: AnnualTrend(0.035, 0.040, 0.010, 0.040),
    2017: AnnualTrend(0.040, 0.055, -0.005, 0.025),
    2018: AnnualTrend(0.045, 0.045, -0.020, 0.055),
    2019: AnnualTrend(0.030, 0.025, -0.010, 0.045),
    2020: AnnualTrend(-0.010, -0.020, -0.180, 0.065),
    2021: AnnualTrend(0.015, 0.000, 0.080, 0.100),
    2022: AnnualTrend(0.025, 0.030, 0.035, 0.085),
    2023: AnnualTrend(0.020, 0.075, 0.025, 0.060),
    2024: AnnualTrend(0.010, 0.115, 0.010, 0.055),
    2025: AnnualTrend(0.015, 0.085, -0.010, 0.050),
    2026: AnnualTrend(0.030, 0.050, -0.005, 0.045),
    2027: AnnualTrend(0.035, 0.035, -0.015, 0.040),
}


@dataclass(frozen=True, kw_only=True)
class SegmentAssumptions:
    """
    Describe one coverage in the base accident year.

    Parameters
    ----------
    segment_id : str
        Stable sample identifier independent of the display name and folder.
    name : str
        Display name in the Project Tree.
    vehicle_years : int
        Annual earned exposure for this coverage.
    rate : int
        Earned premium in dollars per vehicle-year.
    frequency : float
        Expected claims per vehicle-year.
    severity : int
        Mean gross loss per claim in dollars, excluding expenses.
    log_sigma : float
        Standard deviation of the natural log of the underlying claim cost.
    settlement_probability : float
        Chance of settlement per open quarter, starting at report.
    """

    segment_id: str
    name: str
    vehicle_years: int
    rate: int
    frequency: float
    severity: int
    log_sigma: float
    settlement_probability: float


AUTO_INJURY = SegmentAssumptions(
    segment_id="ca-auto-bi",
    name="CA Auto injury",
    vehicle_years=100_000,
    rate=310,
    frequency=0.012,
    severity=16_000,
    log_sigma=1.1,
    settlement_probability=0.18,
)

# Both personal auto coverages apply to the same vehicles.
AUTO_DAMAGE = SegmentAssumptions(
    segment_id="ca-auto-pd",
    name="CA Auto damage",
    vehicle_years=AUTO_INJURY.vehicle_years,
    rate=150,
    frequency=0.03,
    severity=3_000,
    log_sigma=0.8,
    settlement_probability=0.75,
)

FLEET_INJURY = SegmentAssumptions(
    segment_id="ca-fleet-bi",
    name="CA Fleet injury",
    vehicle_years=8_000,
    rate=640,
    frequency=0.016,
    severity=25_000,
    log_sigma=1.3,
    settlement_probability=0.12,
)

PORTFOLIO = (
    AUTO_INJURY,
    AUTO_DAMAGE,
    FLEET_INJURY,
)
