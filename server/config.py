"""Loads everything Dost needs from files (decision 30: nothing hardcoded).

settings.toml  -> technical settings (model, voice, timings)
profile.toml   -> who Dost talks to, and which style guide to follow
dost-prompt.md -> Dost's personality, with blanks filled from the profile
the style guide (docs/spoken-kannada-guide.md) -> style rules + auto-fix table

Anything missing or malformed stops the server with a message naming the
file and the problem, so a typo can't make Dost speak wrongly in silence.
"""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent


class ConfigError(Exception):
    pass


@dataclass
class Config:
    settings: dict
    profile: dict
    system_prompt: str
    autofix: list[tuple[str, str]]  # (wrong, right); right "" means drop


def _toml(path: Path) -> dict:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"missing file: {path}")
    except tomllib.TOMLDecodeError as e:
        raise ConfigError(f"{path}: {e}")


def _need(d: dict, dotted: str, where: Path):
    cur = d
    for key in dotted.split("."):
        if not isinstance(cur, dict) or key not in cur:
            raise ConfigError(f"{where}: missing '{dotted}'")
        cur = cur[key]
    return cur


def markdown_sections(text: str) -> dict[str, str]:
    """Split a markdown doc into {"## heading": body}."""
    sections, current, lines = {}, None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if current is not None:
                sections[current] = "\n".join(lines).strip()
            current, lines = line[3:].strip(), []
        elif current is not None:
            lines.append(line)
    if current is not None:
        sections[current] = "\n".join(lines).strip()
    return sections


def parse_autofix(body: str, where: str) -> list[tuple[str, str]]:
    rows = [l for l in body.splitlines() if l.strip().startswith("|")]
    if len(rows) < 3:
        raise ConfigError(f"{where}: auto-fix table has no rows")
    swaps = []
    for n, row in enumerate(rows[2:], start=1):  # skip header + |---|
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[0] or not cells[1]:
            raise ConfigError(f"{where}: auto-fix row {n} is broken: {row.strip()}")
        wrong, right = cells[0], cells[1]
        if re.search(r"\s", wrong):
            raise ConfigError(f"{where}: auto-fix row {n}: 'Wrong' must be one word: {wrong!r}")
        swaps.append((wrong, "" if right == "(drop)" else right))
    return swaps


def load(settings_path: Path = HERE / "settings.toml") -> Config:
    settings = _toml(settings_path)
    for key in ["llm.model", "llm.thinking", "stt.model", "tts.model", "tts.voice",
                "tts.pace", "turns.speech_start_secs", "files.prompt", "files.profile",
                "reminders.store", "reminders.check_every_secs", "wake.sleep_after_secs"]:
        _need(settings, key, settings_path)

    base = settings_path.parent
    profile_path = base / settings["files"]["profile"]
    profile = _toml(profile_path)
    for key in ["user.call_her", "user.city", "user.language", "user.language_name", "user.timezone",
                "dost.name", "dost.wake_words",
                "family.members", "style.guide", "style.guide_sections", "style.autofix_section"]:
        _need(profile, key, profile_path)

    guide_path = (profile_path.parent / profile["style"]["guide"]).resolve()
    try:
        sections = markdown_sections(guide_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"missing style guide: {guide_path}")

    picked = []
    for name in profile["style"]["guide_sections"] + [profile["style"]["autofix_section"]]:
        if name not in sections:
            raise ConfigError(f"{guide_path}: no section '## {name}' (named in {profile_path})")
    for name in profile["style"]["guide_sections"]:
        picked.append(f"## {name}\n{sections[name]}")

    autofix = parse_autofix(sections[profile["style"]["autofix_section"]], str(guide_path))

    prompt_path = base / settings["files"]["prompt"]
    try:
        template = prompt_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ConfigError(f"missing file: {prompt_path}")
    user = profile["user"]
    try:
        system_prompt = template.format(
            call_her=user["call_her"],
            city=user["city"],
            language_name=user["language_name"],
            family=", ".join(profile["family"]["members"]) or "not known yet",
            style_guide="\n\n".join(picked),
        )
    except KeyError as e:
        raise ConfigError(f"{prompt_path}: unknown blank {e}")

    return Config(settings=settings, profile=profile, system_prompt=system_prompt, autofix=autofix)
