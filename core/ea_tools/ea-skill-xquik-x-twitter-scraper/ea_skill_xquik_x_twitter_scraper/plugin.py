"""EA xquik-x-twitter-scraper skill plugin."""
from encre.pluginapi import EncrePlugin, PluginManifest, PluginSource


def create_plugin() -> EncrePlugin:
    return _SkillPlugin()


class _SkillPlugin(EncrePlugin):
    manifest = PluginManifest(
        name="ea-skill-xquik-x-twitter-scraper",
        display_name="Xquik X Twitter Scraper",
        icon="assets/icon.svg",
        version="0.5.1",
        description="EA (Encre Agent) system-default skill: xquik-x-twitter-scraper.",
        author="Dunimd Team <dunimd@outlook.com>",
        license="Apache-2.0",
        homepage="https://github.com/mf2023/Encre",
        source=PluginSource.BUNDLED,
        tier="system-default",
        dependencies=[],
        engines={"encre": ">=0.5"},
        tags=["system-default", "skill", "social"],
        provides_skills=["xquik-x-twitter-scraper"],
        activation_events=[],
        permissions=[],
    )
