"""Check the starting economics and development assumptions for ABC Insurance."""

from faslr.samples.db.assumptions import (
    ANNUAL_TRENDS,
    AUTO_DAMAGE,
    AUTO_INJURY,
    BASE_YEAR,
    FLEET_INJURY,
    PORTFOLIO,
)


def test_base_year_controls() -> None:
    """Reconcile annual premium, expected claim count and losses before shocks."""
    controls = {
        "ca-auto-bi": (31_000_000, 1_200, 19_200_000),
        "ca-auto-pd": (15_000_000, 3_000, 9_000_000),
        "ca-fleet-bi": (5_120_000, 128, 3_200_000),
    }
    assert len(PORTFOLIO) == len(controls)
    for segment in PORTFOLIO:
        premium, claims, losses = controls.pop(segment.segment_id)
        assert segment.vehicle_years * segment.rate == premium
        assert segment.vehicle_years * segment.frequency == claims
        assert claims * segment.severity == losses


def test_development_profiles() -> None:
    """Compare settlement speeds for the same personal auto risks and the fleet."""
    assert AUTO_DAMAGE.vehicle_years == AUTO_INJURY.vehicle_years
    assert (
        0
        < FLEET_INJURY.settlement_probability
        < AUTO_INJURY.settlement_probability
        < AUTO_DAMAGE.settlement_probability
        <= 1
    )


def test_annual_trends() -> None:
    """Check the full history and the timing of the frequency and pricing shocks."""
    assert set(ANNUAL_TRENDS) == set(range(BASE_YEAR + 1, 2028))
    for series in zip(*ANNUAL_TRENDS.values(), strict=True):
        assert min(series) > -1
        assert len(set(series)) > 1
    assert ANNUAL_TRENDS[2020].frequency < ANNUAL_TRENDS[2020].exposure < 0
    assert ANNUAL_TRENDS[2021].severity > ANNUAL_TRENDS[2021].rate
    assert ANNUAL_TRENDS[2024].rate > ANNUAL_TRENDS[2024].severity
