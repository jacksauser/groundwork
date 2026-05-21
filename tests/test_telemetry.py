import pytest

from groundwork.telemetry import parse_otlp_headers, setup_otlp


def test_parse_headers_keeps_base64_values():
    parsed = parse_otlp_headers("Authorization=Basic YWJjOmRlZg==,stream-name=default")
    assert parsed == {"Authorization": "Basic YWJjOmRlZg==", "stream-name": "default"}


def test_parse_headers_ignores_blanks_and_malformed():
    assert parse_otlp_headers("") == {}
    assert parse_otlp_headers(" , noequals , k=v ") == {"k": "v"}


def test_disabled_is_a_noop():
    assert setup_otlp(enabled=False, endpoint="http://x", service_name="svc") is False


def test_enabled_without_endpoint_is_a_noop():
    assert setup_otlp(enabled=True, endpoint="", service_name="svc") is False


def test_activation_runs_instrumentors():
    pytest.importorskip("opentelemetry")
    calls: list[str] = []
    activated = setup_otlp(
        enabled=True,
        endpoint="http://localhost:4318",
        service_name="test-svc",
        headers="Authorization=Basic abc==",
        instrumentors=[lambda: calls.append("ran")],
    )
    assert activated is True
    assert calls == ["ran"]
