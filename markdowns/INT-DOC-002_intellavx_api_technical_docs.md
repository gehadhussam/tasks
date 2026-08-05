intella Technical Doc · INT-DOC-002
intella — Internal Knowledge Base (training/simulation use) Page 1

# intellaVX — ASR API Technical Documentation
Developer reference for the intellaVX Speech-to-Text API · v2.4

## Overview
intellaVX is intella's Arabic speech-to-text (ASR) API, delivering 95.73% accuracy across 25+ dialects. It underpins Ziila and intellaCX internally, and is also sold standalone to developers building voice products. It supports both batch (file-based) and real-time streaming transcription.

## Authentication
All requests require a bearer token. Keys are generated from the dashboard under Settings → API Keys. Sandbox keys are prefixed `sk_test_` and do not count against production quota; live keys are prefixed `sk_live_`.

```
Authorization: Bearer sk_live_49fa2c8e7b1d4a...
Content-Type: application/json
```

## Base URL
```
https://api.intella.me/v1
```

## Core Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/v1/transcribe` | Submit an audio file (batch) for transcription |
| GET | `/v1/transcribe/{job_id}` | Retrieve transcription result / job status |
| WSS | `wss://api.intella.me/v1/stream` | Real-time streaming transcription |
| GET | `/v1/usage` | Return current billing-period usage in minutes |
| GET | `/v1/languages` | List supported language/dialect codes |

## Batch Transcription Example

```bash
curl -X POST https://api.intella.me/v1/transcribe \
-H "Authorization: Bearer sk_live_..." \
-H "Content-Type: application/json" \
-d '{
"audio_url": "https://storage.example.com/call.wav",
"language": "ar-EG",
"diarization": true,
"profanity_filter": false
}'
```

### Response Schema

```json
{
  "job_id": "vx_job_8e2f1a",
  "status": "completed",
  "language": "ar-EG",
  "confidence": 0.94,
  "transcript": "...",
  "words": [ { "text": "...", "start": 0.42, "end": 0.61, "confidence": 0.97 } ]
}
```

intella Technical Doc · INT-DOC-002
intella — Internal Knowledge Base (training/simulation use) Page 2

## Real-Time Streaming Transcription (WebSocket)

### Connection & Query Parameters
```
wss://api.intella.me/v1/stream?encoding=linear16&sample_rate=16000&channels=1&language=ar-SA&interim_results=true&punctuate=true
```

| Parameter | Type | Required | Default | Allowed Values |
|---|---|---|---|---|
| `encoding` | string | Required | none | `linear16` (raw PCM), `mulaw`, `alaw`, `opus`, `flac` |
| `sample_rate` | integer | Required | none | `8000`, `16000`, `24000`, `44100`, `48000` |
| `channels` | integer | Optional | `1` | `1` (mono), `2` (stereo) |
| `language` | string | Optional | `ar-AUTO` | `ar-EG`, `ar-SA`, `ar-AE`, `ar-LEV`, `ar-MSA`, `ar-AUTO` |
| `interim_results` | boolean | Optional | `true` | `true` (streams partial hypotheses), `false` (final only) |
| `punctuate` | boolean | Optional | `true` | Inserts sentence punctuation on final results |
| `vad_silence_ms` | integer | Optional | `500` | Silence (ms) before an utterance boundary is forced |
| `keepalive_interval_ms` | integer | Optional | `10000` | Interval for server-sent ping frames (see Keepalive below) |

### Client-to-Server: Audio Frames
Audio must be sent as raw **binary** WebSocket messages (opcode `0x2`), chunked between 100ms–250ms of audio per frame (e.g. 3,200 bytes per frame for 16kHz/16-bit mono PCM). Do not wrap audio in JSON — binary frames only. JSON text frames (opcode `0x1`) are reserved for control messages (see below).

### Client-to-Server: Control Messages (JSON text frames)
```json
{ "type": "keepalive" }
```
```json
{ "type": "finalize" }
```
```json
{ "type": "close_stream" }
```
`finalize` forces the server to flush and return a final result for any buffered audio without closing the socket — useful when a caller goes silent but the call is still active. `close_stream` performs a graceful shutdown; the server responds with a final `metadata` message before terminating.

### Server-to-Client: Interim Result
```json
{
  "type": "results",
  "message_id": "msg_901283",
  "is_final": false,
  "language": "ar-SA",
  "start": 12.40,
  "duration": 1.20,
  "transcript": "أبي أستفسر عن حجز",
  "confidence": 0.89
}
```

### Server-to-Client: Final Result
```json
{
  "type": "results",
  "message_id": "msg_901284",
  "is_final": true,
  "language": "ar-SA",
  "start": 12.40,
  "duration": 2.80,
  "transcript": "أبي أستفسر عن حجز الفندق في الرياض الشهر الجاي.",
  "confidence": 0.97,
  "speaker": "speaker_1"
}
```

### Server-to-Client: Metadata (sent on connect and on close)
```json
{
  "type": "metadata",
  "request_id": "req_7f2a9c",
  "session_started": "2026-07-29T17:45:12Z",
  "encoding": "linear16",
  "sample_rate": 16000,
  "language": "ar-SA"
}
```

## Ping / Pong Keepalive & Timeout Handling
The server sends a WebSocket `ping` control frame every `keepalive_interval_ms` (default 10s). Clients must respond with a `pong` frame — most WebSocket libraries do this automatically at the protocol level. If no `pong` is received within 15 seconds of a `ping`, or no audio/control frame is received from the client for 20 consecutive seconds, the server closes the connection with close code `1006` and reason `"idle_timeout"`. Sending the `{"type": "keepalive"}` JSON control message resets the idle timer without requiring audio, and is the recommended approach for calls with expected silence gaps (e.g. hold music, IVR menus).

## Dialect Code-Switching in Streaming
When `language=ar-AUTO` (or any dialect code with `code_switching` enabled at the account level), intellaVX runs a parallel decoding graph and tags detected language shifts inline. A code-switched final result includes a `segments` array:

```json
{
  "type": "results",
  "is_final": true,
  "transcript": "أنا محتاج أعمل reset للـ password بتاعي",
  "segments": [
    { "text": "أنا محتاج أعمل", "language": "ar-EG", "start": 0.0, "end": 1.1 },
    { "text": "reset", "language": "en-US", "start": 1.1, "end": 1.4 },
    { "text": "للـ password بتاعي", "language": "ar-EG", "start": 1.4, "end": 2.3 }
  ],
  "confidence": 0.95
}
```

intella Technical Doc · INT-DOC-002
intella — Internal Knowledge Base (training/simulation use) Page 3

## Supported Audio
* Formats: WAV, MP3, FLAC, linear16 (PCM), mulaw
* Sample rates: 8kHz (telephony) or 16kHz (recommended for highest accuracy)
* Max batch file size: 500MB / up to 4 hours duration
* **Streaming session limit: 30 minutes per WebSocket connection** — reconnect required for longer sessions (see Known Limitations and Ticket #INT-1042 for a worked reconnect pattern)

## Supported Dialect Codes (subset)

| Code | Dialect |
|---|---|
| ar-EG | Egyptian Arabic |
| ar-SA | Saudi / Najdi Arabic |
| ar-AE | Emirati Gulf Arabic |
| ar-LEV | Levantine (Jordan, Lebanon, Syria, Palestine) |
| ar-MSA | Modern Standard Arabic |
| en-US / en-GB | English (code-switching supported) |

## Error Codes

| Code | HTTP/Close Status | Meaning | Resolution |
|---|---|---|---|
| VX-4001 | 400 | Invalid or unsupported audio format | Convert to WAV/MP3/FLAC before upload |
| VX-4002 | 400 | Unsupported language code | Check `GET /v1/languages` for valid codes |
| VX-4010 | 401 | Invalid or missing API key | Verify key and environment (test vs live) |
| VX-4290 | 429 | Rate limit exceeded | Back off and retry; see Rate Limits below |
| VX-5001 | 500 | Processing timeout on very large files | Split file or contact support |
| VX-5031 | 503 | Streaming region temporarily unavailable | Retry with exponential backoff |
| VX-1006 | WS close 1006 | Idle timeout — no pong/audio within window | Implement keepalive; see Ping/Pong section |
| VX-1011 | WS close 1011 | Server error mid-stream | Reconnect and resume from last confirmed timestamp |

## Rate Limits

| Plan | Requests/min | Concurrent streams |
|---|---|---|
| Starter | 20 | 2 |
| Growth | 60 | 8 |
| Scale | 300 | 30 |
| Enterprise | Custom / dedicated capacity | Custom |

## Known Limitations
* Streaming WebSocket sessions auto-terminate at 30 minutes; client must reconnect and resume for longer calls. This is the single most common cause of "unexpected disconnect" tickets — see Ticket #INT-1042.
* First-byte streaming latency SLA of <800ms applies to Scale and Enterprise only; Starter/Growth are best-effort and may see 1.5–2.5s latency under load.
* Heavy background noise (e.g. open-floor call centers without noise suppression) can reduce accuracy by 5-12 points; enabling the optional `noise_profile: "callcenter"` parameter mitigates most of this.
* Code-switching `segments` output is only available on streaming connections with `interim_results=true`; batch transcription code-switching returns a flat transcript without segment boundaries.
