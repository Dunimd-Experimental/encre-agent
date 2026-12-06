"""Plugin skill discovery must work for Chinese requests and aliases."""

from __future__ import annotations

from types import SimpleNamespace

from encre.builtin_plugins.manage.tool import _match_skills, _search_terms


class _Registry:
    def __init__(self, skills: list[SimpleNamespace]) -> None:
        self._skills = skills

    def list_all(self) -> list[SimpleNamespace]:
        return self._skills


def _loop(skills: list[SimpleNamespace]) -> SimpleNamespace:
    return SimpleNamespace(skill_registry=_Registry(skills))


def _plugin_skill() -> SimpleNamespace:
    return SimpleNamespace(
        name="plugin-development",
        description="Build or modify an Encre Agent plugin end to end.",
        aliases=["插件", "开发插件", "番茄钟插件"],
        when_to_use="The user wants a new Encre Agent plugin.",
    )


def test_search_terms_splits_cjk_bigrams() -> None:
    terms = _search_terms("番茄钟插件")
    assert "番茄钟插件" in terms
    assert "番茄" in terms
    assert "插件" in terms


def test_match_skills_finds_chinese_alias() -> None:
    found = _match_skills(_loop([_plugin_skill()]), "帮我做一个番茄钟插件", 5)
    assert [item["name"] for item in found] == ["plugin-development"]


def test_match_skills_keeps_english_queries() -> None:
    found = _match_skills(_loop([_plugin_skill()]), "write a plugin", 5)
    assert [item["name"] for item in found] == ["plugin-development"]
