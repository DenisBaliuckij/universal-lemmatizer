from unilemma.normalize import dominant_script, normalise, segment_sentences, tokenize


def test_normalise_strips_zero_width_and_nfc():
    assert normalise("a​b") == "ab"
    assert normalise("é") == "é"   # combining -> NFC composed é


def test_dominant_script():
    assert dominant_script("Hello world") == "Latin"
    assert dominant_script("Привет мир") == "Cyrillic"
    assert dominant_script("日本語") == "Han"


def test_tokenize_drops_punctuation_and_lowercases():
    assert tokenize("Cats run, fast!") == ["cats", "run", "fast"]


def test_segment_sentences_spans_cover_text():
    spans = segment_sentences("One. Two three.")
    assert [s[2] for s in spans] == ["One.", "Two three."]
