"""Check the starting economics and development assumptions for ABC Insurance."""

from faslr.samples.db.assumptions import (
    AUTO_DAMAGE,
    AUTO_INJURY,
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
