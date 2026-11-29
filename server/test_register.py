"""Tests run against the REAL auto-fix table in the style guide, so a bad edit
to the guide shows up here."""

import pytest

import config
from register import Register

fix = Register(config.load().autofix).fix


def test_neevu_becomes_family_form():
    assert fix("ನೀವು ಊಟ ಮಾಡಿ.") == "ನೀನು ಊಟ ಮಾಡಿ."


def test_nodi_meaning_having_seen_is_kept():
    # 26 Nov bug: "ಚೀಟಿ ನೋಡಿ ಹೇಳು" (look and tell me) became "ಚೀಟಿ ನೋಡು ಹೇಳು"
    assert fix("ಚೀಟಿ ನೋಡಿ ಹೇಳು.") == "ಚೀಟಿ ನೋಡಿ ಹೇಳು."


def test_bookish_or_and_nanage_become_spoken():
    assert fix("ನನಗೆ ಚೀಟಿ ಅಥವಾ ಬಾಕ್ಸ್ ತೋರ್ಸು") == "ನಂಗೆ ಚೀಟಿ ಇಲ್ಲಾ ಬಾಕ್ಸ್ ತೋರ್ಸು"


def test_dayavittu_is_dropped():
    assert fix("ದಯವಿಟ್ಟು ಡಬ್ಬಿ ನೋಡು.") == "ಡಬ್ಬಿ ನೋಡು."


def test_word_inside_a_longer_word_is_untouched():
    assert fix("ಡಾಕ್ಟ್ರು ನೋಡಿದ್ರಾ?") == "ಡಾಕ್ಟ್ರು ನೋಡಿದ್ರಾ?"


def test_real_files_load_and_fill_the_prompt():
    c = config.load()
    assert "{" not in c.system_prompt  # every blank filled
    assert c.profile["user"]["call_her"] in c.system_prompt
    assert "Never say" in c.system_prompt  # guide sections included


def test_broken_autofix_row_stops_with_message():
    with pytest.raises(config.ConfigError, match="row 1 is broken"):
        config.parse_autofix("| Wrong | Right |\n|---|---|\n| ನೀವು | |", "guide")


def write_profile_setup(tmp_path, style: str):
    """A minimal settings + profile in tmp_path, with the given [style] block."""
    (tmp_path / "p.md").write_text("{call_her}{shared}{style_guide}", encoding="utf-8")
    (tmp_path / "shared.md").write_text("shared rules", encoding="utf-8")
    (tmp_path / "speech.md").write_text("speech rules", encoding="utf-8")
    (tmp_path / "profile.toml").write_text(
        '[user]\ncall_her="A"\nlanguage="kn-IN"\ntimezone="Asia/Kolkata"\n'
        '[dost]\nname="D"\nwake_words=["d"]\n[files]\nprompt="p.md"\n' + style,
        encoding="utf-8",
    )
    s = (config.HERE / "settings.toml").read_text(encoding="utf-8")
    s = s.replace('shared_prompt = "prompts/shared.md"', 'shared_prompt = "shared.md"')
    s = s.replace('speech_prompt = "prompts/speech.md"', 'speech_prompt = "speech.md"')
    (tmp_path / "settings.toml").write_text(s, encoding="utf-8")
    return tmp_path / "settings.toml"


def test_missing_guide_section_stops_with_message(tmp_path):
    (tmp_path / "guide.md").write_text("## Something else\nx", encoding="utf-8")
    settings = write_profile_setup(
        tmp_path, '[style]\nguide="guide.md"\nguide_sections=["Rules"]\nautofix_section="Auto-fix"\n')
    with pytest.raises(config.ConfigError, match="no section '## Rules'"):
        config.load(settings)


def test_profile_without_style_guide_loads_with_no_word_fixes(tmp_path):
    # Decision 4a: only Ajji gets word-by-word tuning.
    c = config.load(write_profile_setup(tmp_path, ""))
    assert c.autofix == [] and "shared rules" in c.system_prompt


def test_every_real_profile_loads():
    for name in config.profile_names():
        c = config.load(profile_name=name)
        assert "save_reminder" in c.system_prompt, name
        assert "{" not in c.system_prompt, name  # every blank filled


def test_ajji_keeps_her_kannada_care():
    c = config.load(profile_name="ajji")
    assert c.settings["tts"]["voice"] == "chaitra_kn_conversation"
    assert c.autofix and "Never say" in c.system_prompt


def test_unknown_profile_is_refused():
    with pytest.raises(config.ConfigError, match="no profile"):
        config.load(profile_name="nobody")


