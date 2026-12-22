# Jev API (TypeSafe, direct)

`POST https://api.typesafe.ai/v1/systemone` with `Authorization: Bearer $TYPESAFE_API_KEY`

```bash
curl -s https://api.typesafe.ai/v1/systemone \
  -H "Authorization: Bearer $TYPESAFE_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "model": "jev-1.16.0",
    "state": {"message": "Charged twice, please refund me."},
    "questions": {"refund": {"type": "noul", "instructions": "Is the customer asking for a refund in `message`?"}}
  }'
```

The format matches OpenRouter except for media and `predicate`, which Jev rejects. Pin `jev-1.16.0`: `jev-latest` moves to new versions and your thresholds may stop fitting.

## Opt-in headers

| Header | Needed for |
|---|---|
| `TypeSafe-Danger-Zone-Long-Context: true` | More than 32k tokens per question or 64k per request; raises both to 262k |
| `TypeSafe-Danger-Zone-Images: true` | Any image or `box` question |

`decide.py` sends them when needed. TypeSafe does not consider images and `box` ready for production.

## Images

List each image once in `assets`, then write its key where the image belongs: in `state`, `instructions` or `criteria`.

```json
{
  "model": "jev-1.16.0",
  "state": {"photo": "a3f1-found"},
  "assets": {
    "a3f1-found": {"type": "image", "format": "jpg", "data_base64": "..."},
    "77b0-poster": {"type": "image", "format": "jpg", "data_base64": "..."}
  },
  "questions": {
    "same_dog": {"type": "noul", "instructions": "Is the dog in `photo` the dog in this picture: 77b0-poster?"},
    "dog": {"type": "box", "instructions": "the dog in `photo`"}
  }
}
```

- PNG and JPEG only. No PDF, audio or video.
- Use keys that cannot appear in normal text, and use every asset at least once.
- A 160x120 image was rejected with "Invalid image dimensions". Enlarge small images first.
- `decide.py -f` puts images in the state. Call the API yourself to put one inside a question.

`box` returns `top`, `bottom`, `left`, `right` as fractions of the image size. Treat it as approximate: in our test the edges were off by up to 3% of the image, with a confidence of 0.46.

## Limits and errors

- Body: 32 MiB at most.
- `noul` answers have no `confidence` field. For a choice with n options, `confidence` is `(n x top probability - 1) / (n - 1)`.
- 400 or 422: fix the request. 401: bad key. 429 or 529: retry with backoff.
- `api.us.typesafe.ai` keeps processing in the US at 1.1x the price.

Docs: https://docs.typesafe.ai/llms.txt
