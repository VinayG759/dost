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


def test_missing_guide_section_stops_with_message(tmp_path):
    (tmp_path / "guide.md").write_text("## Something else\nx", encoding="utf-8")
    (tmp_path / "p.md").write_text("{call_her}{city}{language_name}{family}{style_guide}", encoding="utf-8")
    (tmp_path / "profile.toml").write_text(
        '[user]\ncall_her="A"\ncity="B"\nlanguage="kn-IN"\nlanguage_name="K"\ntimezone="Asia/Kolkata"\n'
        '[dost]\nname="D"\nwake_words=["d"]\n[family]\nmembers=[]\n[style]\nguide="guide.md"\nguide_sections=["Rules"]\nautofix_section="Auto-fix"\n',
        encoding="utf-8",
    )
    s = (config.HERE / "settings.toml").read_text(encoding="utf-8")
    s = s.replace('prompt = "dost-prompt.md"', 'prompt = "p.md"')
    (tmp_path / "settings.toml").write_text(s, encoding="utf-8")
    with pytest.raises(config.ConfigError, match="no section '## Rules'"):
        config.load(tmp_path / "settings.toml")
