"""Makes the test clips for owner-voice matching (decision 17), with Sarvam TTS.

Three speakers, each saying an enrolment passage (3 sentences, like the app's
voice-learning step) and a few short Kannada and Hindi lines:
- chaitra: bulbul:v4-flash chaitra_kn_conversation (Dost's own voice)
- shubh:   bulbul:v3, male
- priya:   bulbul:v3, female (the harder case: woman vs woman)

Run once; the clips are committed under tests/audio/ so tests need no key.
    python tests/make_voice_clips.py <path to .env>
"""

import base64
import io
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from dotenv import dotenv_values
from sarvamai import SarvamAI

OUT = Path(__file__).resolve().parent / "audio"
RATE = 16000

SPEAKERS = {
    "chaitra": ("bulbul:v4-flash", "chaitra_kn_conversation"),
    "shubh": ("bulbul:v3", "shubh"),
    "priya": ("bulbul:v3", "priya"),
}

ENROL = ("hi-IN", "नमस्ते, मेरा नाम दोस्त है और मैं आपकी मदद करने के लिए यहाँ हूँ। "
                  "आज सुबह मैंने चाय पी और थोड़ी देर बगीचे में टहलने गई। "
                  "शाम को मुझे बाज़ार जाना है, दूध और सब्ज़ी लेनी है।")

LINES = [
    ("kn-IN", "ನಾಳೆ ಬೆಳಿಗ್ಗೆ ಎಂಟು ಗಂಟೆಗೆ ನೆನಪು ಮಾಡು."),
    ("kn-IN", "ಇವತ್ತು ಊಟ ಆಯ್ತು, ಈಗ ಸ್ವಲ್ಪ ಮಲಗ್ತೀನಿ."),
    ("kn-IN", "ಮಗ ಫೋನ್ ಮಾಡಿದ್ನಾ?"),
    ("hi-IN", "कल सुबह नौ बजे बिजली का बिल भरना याद दिला देना।"),
    ("hi-IN", "हाँ, हो गया, दवाई ले ली।"),
    ("hi-IN", "आज की class समझाओ, थोड़ा धीरे से।"),
]


def speak(client, model, voice, lang, text) -> np.ndarray:
    r = client.text_to_speech.convert(text=text, target_language_code=lang, speaker=voice,
                                      model=model, speech_sample_rate=RATE)
    audio, rate = sf.read(io.BytesIO(base64.b64decode("".join(r.audios))), dtype="float32")
    assert rate == RATE, rate
    return audio if audio.ndim == 1 else audio.mean(axis=1)


def main(env_path: str):
    key = dotenv_values(env_path).get("SARVAM_API_KEY")
    if not key:
        sys.exit(f"SARVAM_API_KEY not set in {env_path}")
    client = SarvamAI(api_subscription_key=key)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (model, voice) in SPEAKERS.items():
        clips = {"enrol": ENROL} | {f"line{i + 1}": l for i, l in enumerate(LINES)}
        for clip, (lang, text) in clips.items():
            audio = speak(client, model, voice, lang, text)
            path = OUT / f"{name}_{clip}.flac"
            sf.write(path, audio, RATE, subtype="PCM_16")
            print(f"{path.name}: {len(audio) / RATE:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".env")
