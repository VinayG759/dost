"""Loads everything Dost needs from files (decision 30: nothing hardcoded).

settings.toml       -> technical settings (model, voice, timings) and the profiles
profile*.toml       -> who Dost talks to: language, name, prompt, optional voice
                       and optional style guide (only Ajji's has one)
prompts/<user>.md   -> Dost's personality for that user, blanks filled from it
prompts/shared.md   -> rules every user shares (reminders, safety)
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


def apply_person(profile: dict, person: dict, language_names: dict, extra_wake_words=()) -> dict:
    """A person from accounts (decision 37) on top of the base profile for their
    kind: their language, name, what they call Dost, what Dost calls them
    (call_them; "Ajji" for her, decision 4e), and family."""
    lang = person["language"]
    if lang not in language_names:
        raise ConfigError(f"person {person['id']}: no name for language {lang!r} in [languages]")
    dost_name = person["dost_name"].strip()
    words = list(person.get("wake_words") or [dost_name.lower()]) + list(extra_wake_words)
    if dost_name.lower() == profile["dost"]["name"].lower():
        words += profile["dost"]["wake_words"]  # the base spellings in every script
    members = [f"{f['name']} ({f['relation']})" for f in person.get("family", [])]
    return {**profile,
            "user": {**profile["user"], "language": lang, "language_name": language_names[lang],
                     "name": person["name"],
                     "call_her": person.get("call_them") or profile["user"].get("call_her")
                                 or person["name"]},
            "dost": {**profile["dost"], "name": dost_name, "wake_words": list(dict.fromkeys(words))},
            "family": {**profile.get("family", {}), "members": members}}


def load(settings_path: Path = HERE / "settings.toml", profile_name: str | None = None,
         person: dict | None = None, key: str | None = None, extra_wake_words=()) -> Config:
    """Everything one profile needs. profile_name None means the default.
    person: an accounts person, applied on top. key: names this user's files
    (reminders, voiceprint, class notes); defaults to the profile name."""
    settings = _toml(settings_path)
    for k in ["llm.model", "stt.model", "tts.model", "tts.voice",
                "tts.pace", "turns.speech_start_secs", "files.shared_prompt", "files.speech_prompt", "profiles.default",
                "reminders.store", "reminders.check_every_secs", "reminders.repeat_after_minutes", "wake.sleep_after_secs",
                "wake.min_chars", "audio.in_rate", "audio.out_rate", "server.host", "server.port",
                "voice.model", "voice.store", "voice.threshold", "voice.min_secs",
                "voice.preroll_secs", "voice.enrol_min_secs"]:
        _need(settings, k, settings_path)

    base = settings_path.parent
    name = profile_name or settings["profiles"]["default"]
    if name == "default" or name not in settings["profiles"]:
        raise ConfigError(f"{settings_path}: no profile '{name}' under [profiles]")
    profile_path = base / settings["profiles"][name]
    profile = _toml(profile_path)
    for k in ["user.language", "user.timezone", "dost.name", "dost.wake_words", "files.prompt"]:
        _need(profile, k, profile_path)
    if person:
        profile = apply_person(profile, person, settings.get("languages", {}), extra_wake_words)
    key = key or name

    # A profile can override speech-to-text, the voice and the model, table by
    # table (e.g. mixed-speech mode, or Sonnet for setup).
    settings = {**settings, **{t: {**settings[t], **profile.get(t, {})} for t in ("stt", "tts", "llm")},
                "voice": {**settings["voice"],
                          "store": settings["voice"]["store"].format(profile=key)}}
    settings["reminders"] = {**settings["reminders"],
                             "store": settings["reminders"]["store"].format(profile=key)}
    settings["chats"] = {**settings["chats"], "folder": settings["chats"]["folder"].format(profile=key)}
    if profile.get("features", {}).get("class_notes"):
        _need(settings, "classes.folder", settings_path)
        settings["classes"] = {**settings["classes"],
                               "folder": settings["classes"]["folder"].format(profile=key)}

    # Word-by-word style is optional (decision 4a: only Ajji has it).
    picked, autofix = [], []
    if "style" in profile:
        for k in ["style.guide", "style.guide_sections", "style.autofix_section"]:
            _need(profile, k, profile_path)
        guide_path = (profile_path.parent / profile["style"]["guide"]).resolve()
        try:
            sections = markdown_sections(guide_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise ConfigError(f"missing style guide: {guide_path}")
        for section in profile["style"]["guide_sections"] + [profile["style"]["autofix_section"]]:
            if section not in sections:
                raise ConfigError(f"{guide_path}: no section '## {section}' (named in {profile_path})")
        picked = [f"## {sec}\n{sections[sec]}" for sec in profile["style"]["guide_sections"]]
        autofix = parse_autofix(sections[profile["style"]["autofix_section"]], str(guide_path))

    def read(path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise ConfigError(f"missing file: {path}")

    # How Dost speaks (every user, and setup), then the rules every user shares.
    speech = read(base / settings["files"]["speech_prompt"]).strip()
    prompt_path = profile_path.parent / profile["files"]["prompt"]
    template = read(prompt_path)
    blanks = {**profile["user"], **profile["dost"],
              "name": profile["user"].get("name", "not known yet"),
              "call_her": profile["user"].get("call_her") or profile["user"].get("name")
                          or "by their name, once they tell you",
              "name_of_dost": profile["dost"]["name"],
              "family": ", ".join(profile.get("family", {}).get("members", [])) or "not known yet",
              "style_guide": "\n\n".join(picked),
              "speech": speech,
              "languages": ", ".join(f"{n} ({c})" for c, n in settings.get("languages", {}).items()),
              "shared": speech + "\n\n" + read(base / settings["files"]["shared_prompt"]).strip()}
    try:
        system_prompt = template.format(**blanks)
    except KeyError as e:
        raise ConfigError(f"{prompt_path}: unknown blank {e}")

    return Config(settings=settings, profile=profile, system_prompt=system_prompt, autofix=autofix)


def profile_names(settings_path: Path = HERE / "settings.toml") -> list[str]:
    return [k for k in _toml(settings_path).get("profiles", {}) if k != "default"]


def default_profile(settings_path: Path = HERE / "settings.toml") -> str:
    return _toml(settings_path)["profiles"]["default"]
