# OpenRouter decisions API

`POST https://openrouter.ai/api/v1/decisions` with `Authorization: Bearer $OPENROUTER_API_KEY`

```bash
curl -s https://openrouter.ai/api/v1/decisions \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "model": "subquadratic/subq-snap-1.3",
    "state": "Charged twice, please refund me.",
    "questions": {"refund": {"type": "noul", "instructions": "Is the customer asking for a refund?"}},
    "provider": {"data_collection": "deny"}
  }'
```

`state` is a string, a JSON object or a list of parts. `usage.cost` in the response is the price in dollars.

## Model IDs

| Alias | ID |
|---|---|
| `snap` | `subquadratic/subq-snap-1.3` |
| `gemini` | `google/gemini-decision-2` |
| `jev` | `typesafe/jev-1.16` |
| `liquid` | `liquid/d1.3-ultra` |
| `celeris` | `celeris/celeris-1.1-decision` |
| `pplx` | `perplexity/pplx-decider-v1.3:free` (no paid version) |
| `nemotron` | `nvidia/nemotron-3.5-decision-8b` |

List all current models: `GET /api/v1/models?output_modalities=all`, then keep those whose output modality is `decisions`.

## Media

Put media parts at the top level of the `state` list. Only Jev accepts them inside a question.

```json
"state": [
  "Listing title: red mug",
  {"type": "image_url", "image_url": {"url": "data:image/png;base64,..."}},
  {"type": "input_audio", "input_audio": {"data": "<base64>", "format": "mp3"}},
  {"type": "video_url", "video_url": {"url": "data:video/mp4;base64,..."}},
  {"type": "file", "file": {"filename": "a.pdf", "file_data": "data:application/pdf;base64,..."}}
]
```

Images: `gemini`, `jev`, `snap`, `liquid`, `pplx`. Audio, video and PDF: `gemini` only.

## Question types

- All seven models: `noul`, `choice`, `score`.
- `box` (find something in an image): `jev` only.
- `predicate` is `noul` written as a statement. The direct Gemini and Jev APIs reject it. `decide.py` converts it.
- `extract_text`: `pplx` only among these seven. `multi_choice`: none of them; ask one `noul` per label instead.

## Privacy

- `"provider": {"data_collection": "deny"}` blocks hosts that train on prompts. All seven models work with it.
- `"provider": {"zdr": true}` requires zero data retention. `snap` and `celeris` then return 404.
- `nvidia/nemotron-3.5-decision-8b:free` runs on NVIDIA, which trains on prompts. Use the paid ID.

## Model quirks

- **nemotron** bills the state once per question: a 2k-token text cost 2k tokens with 1 question and 41k with 20. Accuracy fell above about 80k tokens per question, and at 117k it missed a sentence it had found at 80k.
- **liquid** rejects prompts over 65,536 tokens or 250,000 bytes with a 422.
- **snap** and **liquid** return 422 if `instructions` is missing.
- **pplx** free tier: 20 requests/min, and 1,000/day with at least $10 of credits ever bought, otherwise 50/day. The daily limit is shared by all `:free` models on the account.

## Errors

| Status | Action |
|---|---|
| 400, 422 | Fix the request. The message names the bad field |
| 401, 402, 403 | Key, credits or permission. Tell the user |
| 404 | Wrong ID, or no host matches the privacy setting |
| 408, 429, 5xx | Retry with backoff; follow `Retry-After` |

Docs: https://openrouter.ai/docs/guides/features/decisions-schema.md and https://openrouter.ai/docs/guides/community/multimodal-decisions.md
