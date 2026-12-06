"""Characterization tests for config parsing/grouping pure helpers.

Locks the CURRENT behavior of `_optional_float`, `_optional_int` and
`_group_models_into_providers` in `config.py`.
"""
from __future__ import annotations

from encre.config import (
    ModelConfig,
    _group_models_into_providers,
    _optional_float,
    _optional_int,
)


def _model(api_key: str = "k", base_url: str = "u") -> ModelConfig:
    return ModelConfig(name="n", model_id="m", backend_type="openai",
                       api_key=api_key, base_url=base_url)


def test_optional_float_none():
    assert _optional_float(None) is None


def test_optional_float_empty_string():
    assert _optional_float("") is None


def test_optional_float_valid():
    assert _optional_float("3.14") == 3.14


def test_optional_float_invalid():
    assert _optional_float("abc") is None


def test_optional_float_inf_is_none():
    assert _optional_float(float("inf")) is None


def test_optional_int_truncates():
    assert _optional_int("5.7") == 5


def test_optional_int_empty_is_none():
    assert _optional_int("") is None


def test_optional_int_invalid_is_none():
    assert _optional_int("abc") is None


def test_grouping_same_credentials_one_provider():
    provs = _group_models_into_providers([_model(), _model()])
    assert len(provs) == 1
    assert len(provs[0].models) == 2


def test_grouping_different_api_key_two_providers():
    provs = _group_models_into_providers([_model(api_key="a"), _model(api_key="b")])
    assert len(provs) == 2
