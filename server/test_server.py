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
    assert "Never say a tool's name" in prompt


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
    for k in ["SARVAM_API_KEY", "ANTHROPIC_API_KEY"]:
        monkeypatch.delenv(k, raising=False)
    import bot
    for p in bot.PROFILES.values():
        monkeypatch.setattr(p.voice, "path", tmp_path / f"voiceprint-{p.name}.json")
        monkeypatch.setattr(p.voice, "print", None)
    return bot, TestClient(bot.app)


def wav(name: str, rate: int = 16000) -> bytes:
    audio, r = sf.read(AUDIO / f"{name}.flac", dtype="float32")
    if rate != r:
        audio = np.interp(np.linspace(0, len(audio) - 1, int(len(audio) * rate / r)),
                          np.arange(len(audio)), audio)
    buf = io.BytesIO()
    sf.write(buf, audio, rate, format="WAV", subtype="PCM_16")
    return buf.getvalue()


def test_without_keys_the_websocket_closes_cleanly(server):
    _, client = server
    with client.websocket_connect("/ws?user=blind") as ws:
        with pytest.raises(WebSocketDisconnect) as e:
            ws.receive_bytes()
    assert e.value.code == 4001


needs_model = pytest.mark.skipif(not (HERE / "models").exists(), reason="run fetch_model.py")


@needs_model
def test_voice_learning_endpoint(server):
    bot, client = server
    assert client.get("/api/dost/state?user=blind").json()["voice_enrolled"] is False
    r = client.post("/api/voice/enrol?user=blind", content=wav("chaitra_enrol", 48000),
                    headers={"Content-Type": "audio/wav"})
    assert r.status_code == 200 and r.json()["enrolled"] is True
    assert client.get("/api/dost/state?user=blind").json()["voice_enrolled"] is True
    assert client.get("/api/dost/state?user=ajji").json()["voice_enrolled"] is False
    assert client.delete("/api/voice/enrol?user=blind").json() == {"enrolled": False}
    assert client.get("/api/dost/state?user=blind").json()["voice_enrolled"] is False


@needs_model
def test_voice_learning_refuses_short_or_broken_audio(server):
    _, client = server
    assert client.post("/api/voice/enrol?user=blind", content=wav("chaitra_line1")).status_code == 400
    assert client.post("/api/voice/enrol?user=blind", content=b"not audio").status_code == 400
