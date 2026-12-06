"""Regression: the INITIAL backend must honour the active model's wire protocol.

``EncreAgent.rebuild_backend()`` already forwarded ``ModelConfig.protocol``,
but ``loop/wiring.py`` built the first backend without it. A chat-only relay
therefore talked to ``/responses`` on turn 1 and only switched after a
settings rebuild. These tests lock both paths.
"""
from __future__ import annotations

import asyncio

from encre.agent import EncreAgent
from encre.config import EncreConfig, ModelConfig


def _agent(protocol: str) -> EncreAgent:
    cfg = EncreConfig(
        model="chat-only-model",
        backend_type="openai_compatible",
        api_key="sk-test",
        base_url="https://relay.test/v1",
    )
    cfg.models = [ModelConfig(
        name="chat-only-model",
        model_id="chat-only-model",
        backend_type="openai_compatible",
        api_key="sk-test",
        base_url="https://relay.test/v1",
        protocol=protocol,
    )]
    return EncreAgent(config=cfg)


def test_initial_backend_uses_explicit_chat_protocol():
    agent = _agent("openai-chat")
    try:
        assert agent.loop.backend.protocol == "openai-chat"
    finally:
        asyncio.run(agent.aclose())


def test_initial_backend_keeps_family_default_when_unset():
    agent = _agent("")
    try:
        assert agent.loop.backend.protocol == "openai-responses"
    finally:
        asyncio.run(agent.aclose())
