"""EA hook-analyzer-skill skill plugin."""
from encre.pluginapi import EncrePlugin, PluginManifest, PluginSource


def create_plugin() -> EncrePlugin:
    return _SkillPlugin()


class _SkillPlugin(EncrePlugin):
    manifest = PluginManifest(
        name="ea-skill-hook-analyzer-skill",
        display_name="Hook Analyzer Skill",
        icon="webhook",
        version="0.5.1",
        description="EA (Encre Agent) system-default skill: hook-analyzer-skill.",
        author="Dunimd Team <dunimd@outlook.com>",
        license="Apache-2.0",
        homepage="https://github.com/mf2023/Encre",
        source=PluginSource.BUNDLED,
        tier="system-default",
        dependencies=[],
        engines={"encre": ">=0.5"},
        tags=["system-default", "skill", "media"],
        provides_skills=["hook-analyzer-skill"],
        activation_events=[],
        permissions=[],
    )
