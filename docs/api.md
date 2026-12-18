# REST API

Install the API extra and run the local development server:

```bash
pip install -e ".[api]"
uvicorn language_detector.api:app --host 127.0.0.1 --port 8000
```

Interactive OpenAPI documentation is available at `http://127.0.0.1:8000/docs`.

## Endpoints

- `GET /health` — service health.
- `GET /coverage` — model coverage notes.
- `POST /detect/text` — JSON body: `{"text":"Bonjour tout le monde","top_k":5}`.
- `POST /detect/audio` — multipart upload field `file`, optional form fields `model_size`, `segment_analysis` and `engine`.

Set `engine=whisper` for Whisper transcription and optional transcript-segment analysis. Set `acoustic_analysis=true` to additionally run VoxLingua107 over overlapping raw-audio windows and return time-bounded acoustic language segments. This option requires `pip install -e ".[low-resource,api]"` and is independent of the transcript-derived segment heuristic. Set `engine=voxlingua107` to use the optional VoxLingua107 107-class spoken-language classifier; install `pip install -e ".[low-resource,api]"` first.

The audio upload limit defaults to 25 MiB and can be changed with `LANGUAGE_DETECTOR_MAX_UPLOAD_BYTES`. Keep the service bound to localhost unless it is deployed behind authentication, TLS, rate limiting, and an appropriately configured reverse proxy. Do not expose an unauthenticated inference endpoint directly to the public internet.

Model scores are not calibrated accuracy estimates. Segment labels are transcript-based FastText estimates. VoxLingua107 is a closed-set classifier and does not reject unsupported languages automatically.
