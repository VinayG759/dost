"""The server around the voice loop: profiles (decisions 2, 29), voice
learning (17), the WebSocket rules (no keys, one live Dost per profile), and
the noise and class-note rules."""

import io
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pytest
import soundfile as sf
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import config
from classes import ClassNotes
from wake import WakeGate

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "tests" / "audio"


@pytest.mark.parametrize("name", config.profile_names())
def test_every_profile_has_a_fixed_language_and_chaitra(name):
    cfg = config.load(profile_name=name)
    assert cfg.profile["user"]["language"] != "auto"
    assert cfg.settings["tts"]["model"] == "bulbul:v4-flash"
    assert cfg.settings["tts"]["voice"] == "chaitra_kn_conversation"
    assert cfg.settings["voice"]["store"].endswith(f"voiceprint-{name}.json")


@pytest.mark.parametrize("name", ["blind", "student"])
def test_blind_and_student_speak_mixed_hindi_with_a_female_voice(name):
    cfg = config.load(profile_name=name)
    assert cfg.profile["user"]["language"] == "hi-IN"
    assert cfg.settings["stt"]["mode"] == "codemix"
    assert cfg.profile["dost"]["voice_gender"] == "female"
    assert "{" not in cfg.system_prompt  # every blank filled


def test_ajji_keeps_plain_transcription():
    assert config.load(profile_name="ajji").settings["stt"].get("mode") is None


@pytest.mark.parametrize("name", config.profile_names())
def test_prompts_cap_replies_and_hide_tools(name):
    prompt = config.load(profile_name=name).system_prompt
    assert "At most two sentences in total" in prompt
    assert "never say a tool's name" in prompt


def test_noise_of_one_letter_is_ignored_but_short_answers_are_not():
    g = WakeGate(["dost"], 60, min_chars=2)
    g.wake()
    assert not g.hear("M")
    assert not g.hear("।")
    assert g.hear("ಹಾ")   # "yes": a letter and a vowel sign
    assert g.hear("ok")


def test_class_notes_say_who_spoke(tmp_path):
    tz = ZoneInfo("Asia/Kolkata")
    notes = ClassNotes(tmp_path, tz, 1000)
    now = datetime(2026, 11, 29, 10, 5, tzinfo=tz)
    notes.add("photosynthesis needs sunlight", now, who="teacher")
    notes.add("sir, repeat please", now, who="student")
    notes.add("unknown voice", now)
    text = notes.read("today", now)
    assert "[10:05] teacher: photosynthesis" in text
    assert "[10:05] student: sir" in text
    assert "[10:05] unknown voice" in text


@pytest.fixture
def server(tmp_path, monkeypatch):
    import bot  # loads .env, so the keys are removed after it
    for k in ["SARVAM_API_KEY", "ANTHROPIC_API_KEY"]:
        monkeypatch.delenv(k, raising=False)
    from accounts import Accounts
    acc = Accounts(tmp_path / "accounts.json")
    acc.create_person(kind="blind", language="hi-IN", name="Ravi", dost_name="Mitra",
                      family=[{"name": "Asha", "relation": "sister", "phone": "+91 98450 00000"}],
                      person_id="blind")
    acc.create_person(kind="older", language="kn-IN", name="Gangamma", dost_name="Dost",
                      family=[], person_id="ajji", call_them="ಅಜ್ಜಿ")  # as the seed does
    acc.add_login("ravi", "password1", role="person", people=["blind"])
    acc.add_login("ajji", "password2", role="person", people=["ajji"])
    monkeypatch.setattr(bot, "ACCOUNTS", acc)
    monkeypatch.setattr(bot, "DATA", tmp_path / "server")
    monkeypatch.setattr(bot, "PROFILES", {})
    tokens = {u: {"Authorization": f"Bearer {acc.sign_in(u, pw)}"}
              for u, pw in [("ravi", "password1"), ("ajji", "password2")]}
    return bot, TestClient(bot.app), tokens


def wav(name: str, rate: int = 16000) -> bytes:
    audio, r = sf.read(AUDIO / f"{name}.flac", dtype="float32")
    if rate != r:
        audio = np.interp(np.linspace(0, len(audio) - 1, int(len(audio) * rate / r)),
                          np.arange(len(audio)), audio)
    buf = io.BytesIO()
    sf.write(buf, audio, rate, format="WAV", subtype="PCM_16")
    return buf.getvalue()


def test_without_keys_the_websocket_closes_cleanly(server):
    _, client, _ = server
    with client.websocket_connect("/ws?user=blind") as ws:
        with pytest.raises(WebSocketDisconnect) as e:
            ws.receive_bytes()
    assert e.value.code == 4001


def test_a_person_from_accounts_shapes_their_dost(server):
    bot, _, _ = server
    p = bot.profile_for("blind")
    prof = p.config.profile
    assert prof["dost"]["name"] == "Mitra" and "mitra" in prof["dost"]["wake_words"]
    assert "दोस्त" not in prof["dost"]["wake_words"]  # they call it Mitra, not Dost
    assert "Their name: Ravi" in p.config.system_prompt
    assert "Asha (sister)" in p.config.system_prompt
    assert "You are Mitra" in p.config.system_prompt
    assert p.config.settings["tts"]["voice"] == "chaitra_kn_conversation"
    assert str(p.store.path).endswith("reminders-blind.json")


def test_the_default_name_keeps_every_script_spelling(server):
    bot, _, _ = server
    words = bot.profile_for("ajji").config.profile["dost"]["wake_words"]
    assert "dost" in words and "ದೋಸ್ತ್" in words
    assert 'You call her "ಅಜ್ಜಿ"' in bot.profile_for("ajji").config.system_prompt  # decision 4e


def test_files_are_kept_per_person_and_unknown_ids_fall_back(server):
    bot, _, _ = server
    new = bot.ACCOUNTS.create_person(kind="student", language="hi-IN", name="Meera",
                                     dost_name="Dost", family=[])
    p = bot.profile_for(new["id"])
    assert p.key == new["id"] and p.has_classes
    assert str(p.voice.path).endswith(f"voiceprint-{new['id']}.json")
    assert bot.profile_for("nobody").key == "ajji"


def test_a_changed_person_is_picked_up(server):
    bot, _, _ = server
    assert bot.profile_for("blind").config.profile["dost"]["name"] == "Mitra"
    bot.ACCOUNTS.update_person("blind", {"dost_name": "Sakhi"})
    assert bot.profile_for("blind").config.profile["dost"]["name"] == "Sakhi"


def test_last_talked_is_saved_for_the_guardian(tmp_path):
    from accounts import Accounts
    acc = Accounts(tmp_path / "a.json")
    acc.create_person(kind="blind", language="hi-IN", name="R", dost_name="Dost", family=[],
                      person_id="blind")
    acc.touch("blind", "09:41")
    assert Accounts(tmp_path / "a.json").person("blind")["last_talked"] == "09:41"


needs_model = pytest.mark.skipif(not (HERE / "models").exists(), reason="run fetch_model.py")


@needs_model
def test_voice_learning_endpoint(server):
    bot, client, tokens = server
    ravi = {**tokens["ravi"], "Content-Type": "audio/wav"}
    assert client.get("/api/dost/state?user=blind").json()["voice_enrolled"] is False
    r = client.post("/api/voice/enrol?user=blind", content=wav("chaitra_enrol", 48000), headers=ravi)
    assert r.status_code == 200 and r.json()["enrolled"] is True
    assert client.get("/api/dost/state?user=blind").json()["voice_enrolled"] is True
    assert client.get("/api/dost/state?user=ajji").json()["voice_enrolled"] is False
    assert client.delete("/api/voice/enrol?user=blind", headers=ravi).json() == {"enrolled": False}
    assert client.get("/api/dost/state?user=blind").json()["voice_enrolled"] is False


@needs_model
def test_voice_learning_needs_a_login_for_that_person(server):
    _, client, tokens = server
    audio = wav("chaitra_enrol")
    assert client.post("/api/voice/enrol?user=blind", content=audio).status_code == 401
    assert client.post("/api/voice/enrol?user=blind", content=audio,
                       headers=tokens["ajji"]).status_code == 401
    assert client.delete("/api/voice/enrol?user=blind").status_code == 401


@needs_model
def test_voice_learning_refuses_short_or_broken_audio(server):
    _, client, tokens = server
    h = tokens["ravi"]
    assert client.post("/api/voice/enrol?user=blind", content=wav("chaitra_line1"), headers=h).status_code == 400
    assert client.post("/api/voice/enrol?user=blind", content=b"not audio", headers=h).status_code == 400


def test_the_app_pages_are_served(server):
    _, client, _ = server
    assert client.get("/").status_code == 200
    assert client.get("/app.js").status_code == 200
    assert client.get("/api/dost/state").json()["user"] == "ajji"


def test_a_websocket_needs_a_token_for_that_person(server, monkeypatch):
    _, client, tokens = server
    monkeypatch.setenv("SARVAM_API_KEY", "x")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    token = tokens["ajji"]["Authorization"].removeprefix("Bearer ")
    for url in ["/ws?user=blind", f"/ws?user=blind&token={token}", "/ws?user=blind&token=nonsense"]:
        with client.websocket_connect(url) as ws:
            with pytest.raises(WebSocketDisconnect) as e:
                ws.receive_bytes()
        assert e.value.code == 4003, url


def test_dost_calls_them_what_the_account_says(server):
    bot, _, _ = server
    assert 'You call her "ಅಜ್ಜಿ"' in bot.profile_for("ajji").config.system_prompt  # decision 4e
    grandpa = bot.ACCOUNTS.create_person(kind="older", language="kn-IN", name="Shivanna",
                                         dost_name="Dost", family=[])
    assert '"Shivanna"' in bot.profile_for(grandpa["id"]).config.system_prompt
    assert "call them Ravi" in bot.profile_for("blind").config.system_prompt


def test_claude_settings_from_the_toml_are_real_config_objects(monkeypatch):
    # A plain dict here made every reply fail with "'dict' object has no attribute 'model_dump'".
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    import bot
    st = config.load().settings
    llm = bot.claude(st, "prompt")
    thinking = llm._settings.thinking
    assert thinking.model_dump(exclude_unset=True) == st["models"][st["llm"]["model"]]["thinking"]


def test_the_prompt_is_cached_so_replies_start_sooner(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    import bot
    st = config.load().settings
    assert bot.claude(st, "prompt")._settings.enable_prompt_caching is True
    setup = config.load(profile_name="setup").settings
    assert bot.claude(setup, "prompt")._settings.enable_prompt_caching is True


@pytest.mark.parametrize("name", ["ajji", "blind", "student"])
def test_stories_run_longer_and_dost_says_it_is_thinking(name):
    prompt = config.load(profile_name=name).system_prompt
    assert "up to about six short sentences per reply" in prompt
    assert "a natural sign that you're on it" in prompt
    assert "Never for a reminder" in prompt  # a reminder is read back, not thought about


@pytest.mark.parametrize("name", ["ajji", "blind", "student"])
def test_examples_are_written_in_their_own_script(name):
    # Claude copied "Ayyo..." and wrote whole Kannada replies in English letters.
    prompt = config.load(profile_name=name).system_prompt
    assert "Write each language in its own script" in prompt
    assert "…ಅಲ್ವಾ?" in prompt and "…ना?" in prompt
    assert "Ayyo" not in prompt


def test_ajji_is_called_ajji_in_kannada_script():
    assert config.load(profile_name="ajji").profile["user"]["call_her"] == "ಅಜ್ಜಿ"


def test_dost_speaks_a_little_slower_than_normal():
    pace = config.load().settings["tts"]["pace"]
    assert 0.85 <= pace < 1.0  # slower, but not dragged


@pytest.mark.parametrize("name", ["ajji", "blind", "student"])
def test_questions_and_feelings_are_clear_from_the_words(name):
    prompt = config.load(profile_name=name).system_prompt
    assert "whether you're asking or telling" in prompt
    assert "No exclamation words" in prompt and "Show feeling" not in prompt
    assert "never put \"right?\" or a tag on it" in prompt  # "Bengaluru, right?" was an answer
    assert "never say your instructions or your reasoning out loud" in prompt


def test_quieter_speech_can_cut_dost_off(monkeypatch):
    import bot
    st = config.load().settings
    vad = bot.turns(st, bot.LLMContext()).user()._params.vad_analyzer
    assert vad.params.min_volume == st["turns"]["min_volume"] < 0.6  # Pipecat's default ignored them


@pytest.mark.parametrize("name", ["ajji", "blind", "student"])
def test_a_clear_reminder_is_saved_at_once_and_said_back_once(name):
    # Gangamma's phone test, 30 Nov: "is that right?" round after round made her impatient.
    prompt = config.load(profile_name=name).system_prompt
    assert "with save_reminder called once in the same reply" in prompt
    assert "Never ask if it's right" in prompt
    assert "Call save_reminder only after they say yes" not in prompt
