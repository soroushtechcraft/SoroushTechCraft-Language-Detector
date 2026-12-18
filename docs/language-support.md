# Language coverage and low-resource language strategy

## Current model inventory

| Modality | Model | Documented coverage | Important qualification |
|---|---|---:|---|
| Text | FastText `lid.176.ftz` | 176 labels | Unequal performance; short and code-switched text are difficult |
| Speech | Multilingual Whisper | Multilingual model family | Performance varies by language, variety, audio quality and model size |
| Speech (optional) | SpeechBrain VoxLingua107 ECAPA-TDNN | 107 language classes | Closed-set utterance classifier; smaller-language accuracy is not guaranteed |

The FastText and speech inventories are not interchangeable. The VoxLingua107 model card documents 107 language classes and an Apache-2.0 licence. It also notes limitations for smaller languages, accented speech, children's speech and other populations. See the [official model card](https://huggingface.co/speechbrain/lang-id-voxlingua107-ecapa).

## Install the additional speech model

```bash
pip install -e ".[low-resource]"
```

The first inference downloads model artefacts. Configure `VOXLINGUA_DEVICE=cpu` or `cuda` if needed. The classifier is closed-set and always ranks one of its 107 known labels; it is not an unknown-language detector.

## Low-resource expansion procedure

1. Identify uncovered languages from the target user community and a documented language inventory.
2. Locate a licensed, representative dataset with verified language labels and speaker/source metadata.
3. Create speaker-disjoint development, validation and held-out test splits.
4. Measure baseline Whisper, VoxLingua107 and text model performance separately.
5. Evaluate candidate models only on the same held-out split and label policy.
6. Add routing or fallback models only when reproducible results show a benefit.
7. Publish per-language support, recall, macro-F1, uncertainty and known failure modes.

## Two distinct mixed-language analysis paths

### Transcript-derived estimates

Whisper transcribes speech, then FastText estimates a language for each sufficiently long transcript segment. This is a text-derived heuristic, not acoustic identification, speaker diarization or word-level detection. Very short segments are marked `und`.

### Raw-audio acoustic windows

The optional VoxLingua107 path classifies overlapping raw-audio windows without requiring a transcript. It can estimate broad language changes at window resolution. Its classifier is closed-set, and window boundaries are approximate; it is not a word-level or open-set language detector. Natural code-switching requires separate human-annotated validation.

See [dataset register](../evaluation/DATASETS.md) and [release gates](RELEASE-GATES.md).
