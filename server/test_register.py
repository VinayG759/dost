from register import fix_register


def test_neevu_becomes_family_form():
    assert fix_register("ಹಾಗಾಗಿ ನೀವು ಚೀಟಿ ನೋಡಿ.") == "ಹಾಗಾಗಿ ನೀನು ಚೀಟಿ ನೋಡು."


def test_dayavittu_is_dropped():
    assert fix_register("ದಯವಿಟ್ಟು ಡಬ್ಬಿ ನೋಡು.") == "ಡಬ್ಬಿ ನೋಡು."


def test_word_inside_a_longer_word_is_untouched():
    # "ನೋಡಿದ್ರಾ" (did you see) contains "ನೋಡಿ" but is a different word
    assert fix_register("ಡಾಕ್ಟ್ರು ನೋಡಿದ್ರಾ?") == "ಡಾಕ್ಟ್ರು ನೋಡಿದ್ರಾ?"


def test_family_text_passes_unchanged():
    s = "ಅಜ್ಜಿ, ಡಾಕ್ಟ್ರು ಬರ್ದಿರೋ ಚೀಟಿ ನೋಡು, ಇಲ್ಲಾಂದ್ರೆ ಮನೇಲಿ ಯಾರನ್ನಾದ್ರೂ ಕೇಳು."
    assert fix_register(s) == s


def test_baala_becomes_tumba():
    assert fix_register("ಬಾಳ ಚೆನ್ನಾಗಿದೆ") == "ತುಂಬ ಚೆನ್ನಾಗಿದೆ"
