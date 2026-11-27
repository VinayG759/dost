"""Wake on name (decisions 5 and 35): asleep, Dost ignores everything until it
hears its name; awake, it listens to everything until the room goes quiet."""

from wake import WakeGate

WORDS = ["ದೋಸ್ತ್", "ದೋಸ್ತ", "dost"]


def gate(t=0.0):
    clock = {"t": t}
    g = WakeGate(WORDS, sleep_after_secs=60, now=lambda: clock["t"])
    return g, clock


def test_starts_asleep_and_ignores_tv():
    g, _ = gate()
    assert not g.hear("ಇವತ್ತು ಮಳೆ ಬರುತ್ತೆ ಅಂತೆ")


def test_name_wakes_it_and_that_sentence_goes_through():
    g, _ = gate()
    assert g.hear("ದೋಸ್ತ್, ನಾಳೆ ಮಾತ್ರೆ ನೆನಪು ಮಾಡು")
    assert g.awake


def test_name_with_punctuation_or_latin_spelling():
    for text in ["ದೋಸ್ತ!", "Dost, are you there?", "ಏ ದೋಸ್ತ್ ಕೇಳು"]:
        g, _ = gate()
        assert g.hear(text), text


def test_awake_hears_without_the_name():
    g, c = gate()
    g.hear("ದೋಸ್ತ್")
    c["t"] = 30
    assert g.hear("ಹಾ ಸರಿ")


def test_falls_asleep_after_quiet():
    g, c = gate()
    g.hear("ದೋಸ್ತ್")
    c["t"] = 61
    assert not g.hear("ಹಾ ಸರಿ")
    assert not g.awake


def test_dost_speaking_keeps_it_awake():
    g, c = gate()
    g.hear("ದೋಸ್ತ್")
    c["t"] = 50
    g.activity()  # Dost finished a long reply at t=50
    c["t"] = 100
    assert g.hear("ಹಾ ಸರಿ")


def test_reminder_wakes_it_so_she_can_answer_without_the_name():
    g, c = gate()
    c["t"] = 500
    g.wake()  # the clock: Dost speaks first
    c["t"] = 520
    assert g.hear("ಆಯ್ತು, ತಗೊಂಡೆ")


def test_a_word_that_only_contains_the_name_does_not_wake():
    g, _ = gate()
    assert not g.hear("dostana movie on TV")
