import pytest

from src.observability.alerting.rules import (
    AlertRule,
    DEFAULT_ALERT_RULES,
)


def test_high_latency_rule_triggers():
    rule = DEFAULT_ALERT_RULES[0]

    assert rule.evaluate(1200) is True
    assert rule.evaluate(800) is False


def test_high_error_rate_rule_triggers():
    rule = DEFAULT_ALERT_RULES[1]

    assert rule.evaluate(0.08) is True
    assert rule.evaluate(0.03) is False


def test_rule_supports_greater_than_or_equal():
    rule = AlertRule(
        name="test",
        metric="latency",
        threshold=100,
        comparison="gte",
        severity="warning",
        description="Test rule",
    )

    assert rule.evaluate(100) is True


def test_rule_supports_less_than():
    rule = AlertRule(
        name="test",
        metric="latency",
        threshold=100,
        comparison="lt",
        severity="warning",
        description="Test rule",
    )

    assert rule.evaluate(99) is True
    assert rule.evaluate(100) is False


def test_rule_supports_less_than_or_equal():
    rule = AlertRule(
        name="test",
        metric="latency",
        threshold=100,
        comparison="lte",
        severity="warning",
        description="Test rule",
    )

    assert rule.evaluate(100) is True


def test_unsupported_comparison_raises_error():
    rule = AlertRule(
        name="test",
        metric="latency",
        threshold=100,
        comparison="invalid",
        severity="warning",
        description="Test rule",
    )

    with pytest.raises(ValueError, match="Unsupported comparison"):
        rule.evaluate(120)