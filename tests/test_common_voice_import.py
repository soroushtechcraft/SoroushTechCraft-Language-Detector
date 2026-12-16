from evaluation.import_common_voice import speaker_split


def test_common_voice_speaker_split_is_deterministic_and_valid():
    first = speaker_split("speaker-token", "test-seed")
    second = speaker_split("speaker-token", "test-seed")

    assert first == second
    assert first in {"train", "validation", "test"}
