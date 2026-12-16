# Language coverage and low-resource language strategy

## Current model inventory

| Modality | Model | Documented coverage | Important qualification |
|---|---|---:|---|
| Text | FastText `lid.176.ftz` | 176 labels | Unequal performance; short and code-switched text are difficult |
| Speech | Multilingual Whisper | Multilingual model family | Performance varies substantially by language, variety, audio quality and model size |

The two inventories are not interchangeable. The FastText model's 176 labels are not equivalent to 176 well-supported spoken languages.

## Low-resource expansion procedure

1. Identify uncovered languages from the target user community and a documented language inventory.
2. Locate a licensed, representative dataset with verified language labels and speaker/source metadata.
3. Create speaker-disjoint development, validation and held-out test splits.
4. Measure baseline Whisper and FastText performance separately.
5. Evaluate candidate models only on the same held-out split and label policy.
6. Add routing or fallback models only when reproducible results show a benefit.
7. Publish per-language support, recall, macro-F1, uncertainty and known failure modes.

## Segment-level mixed-language detection

The current segment analysis transcribes speech with Whisper, then applies FastText to each transcript segment. This can surface likely language changes, but it is a text-derived heuristic. It is not acoustic language identification, speaker diarization, or word-level detection. Very short segments are marked `und` (undetermined) rather than assigned a fabricated label.
