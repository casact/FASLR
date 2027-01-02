"""Define the fictional ABC Insurance portfolio in 2013 US dollars."""

from dataclasses import dataclass

ASSUMPTION_VERSION = 1
SEED = 20270101
BASE_YEAR = 2013
ANNUAL_EXPOSURE_GROWTH = 0.025
ANNUAL_RATE_CHANGE = 0.04
ANNUAL_SEVERITY_TREND = 0.04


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
