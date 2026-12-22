# Gemini Decisions API (direct)

`POST https://generativelanguage.googleapis.com/v1beta/decisions` with `x-goog-api-key: $GEMINI_API_KEY`

```bash
curl -s https://generativelanguage.googleapis.com/v1beta/decisions \
  -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-decision-2",
    "input": "Charged twice, please refund me.",
    "questions": {
      "refund": {
        "type": "noul",
        "instructions": "Is the customer asking for a refund?",
        "criteria": {"true_description": "Asks for money back.", "false_description": "Only mentions a charge."}
      }
    }
  }'
```

Response:

```json
{"answers": {
  "refund": {"type": "noul", "noul": 0.99, "confidence": 0.99},
  "queue": {"type": "choice", "choice": "billing", "probabilities": {"billing": 0.96, "other": 0.04}, "confidence": 0.96}
}, "usage": {"total_input_tokens": 91}}
```

## Differences from OpenRouter

| | OpenRouter | Gemini direct |
|---|---|---|
| Content field | `state` | `input` |
| JSON content | object | serialize it to a string |
| Yes/no criteria | `true`, `false` | `true_description`, `false_description` |
| Choice option without description | `null` | `""` |
| Types | also `predicate` | `noul`, `choice`, `score` only |
| `instructions` | text or JSON | text only, required |
| Cost in the response | `usage.cost` | none, tokens only |

## Media

`input` is then a list of blocks. Give `data` (base64) or `uri`, and always the real `mime_type`.

```json
"input": [
  {"type": "text", "text": "Support call"},
  {"type": "audio", "data": "<base64>", "mime_type": "audio/mp3"},
  {"type": "video", "uri": "https://www.youtube.com/watch?v=...", "mime_type": "video/mp4"}
]
```

- Block types: `text`, `image`, `audio`, `video`, `document` (PDF).
- `uri` accepts Files API links, public YouTube links and HTTPS links up to 15 MB. It does not accept `gs://`.
- Inline limit: 100 MB per request, 50 MB for a PDF.
- `resolution` (`low`, `medium`, `high`; also `ultra_high` for images) trades detail for tokens.

`decide.py` sends local files only. Call the API yourself for a URL or YouTube link.

## Limits

- 262,144 tokens per request, 1 to 1,000 questions, 2 to 255 options or levels.
- No context caching and no Batch API. Send parallel requests instead.

## Behavior to know

- `confidence` for a choice is the probability of the winner. Jev uses another formula.
- Adding or removing questions can shift the numbers slightly. Tune thresholds with the same set of questions you will run.
- On about 32k tokens of random words, it gave 0.12 to 0.84 to a claim that was not in the text. Send the relevant section, not the whole file.
- A safety block returns HTTP 400 with code `safety`, `prohibited_content`, `blocklist`, `image_safety` or `content_blocked`. Do not retry; send the item to a person.
- An invalid key also returns 400, with `API_KEY_INVALID` in the body.

Docs: https://ai.google.dev/gemini-api/docs/decisions.md.txt
