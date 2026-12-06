"""EA travel-itinerary skill plugin."""
from encre.pluginapi import EncrePlugin, PluginManifest, PluginSource


def create_plugin() -> EncrePlugin:
    return _SkillPlugin()


class _SkillPlugin(EncrePlugin):
    manifest = PluginManifest(
        name="ea-skill-travel-itinerary",
        display_name="Travel Itinerary",
        icon="route",
        version="0.5.1",
        description="EA (Encre Agent) system-default skill: travel-itinerary.",
        author="Dunimd Team <dunimd@outlook.com>",
        license="Apache-2.0",
        homepage="https://github.com/mf2023/Encre",
        source=PluginSource.BUNDLED,
        tier="system-default",
        dependencies=[],
        engines={"encre": ">=0.5"},
        tags=["system-default", "skill", "travel"],
        provides_skills=["travel-itinerary"],
        activation_events=[],
        permissions=[],
    )
