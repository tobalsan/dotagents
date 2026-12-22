#!/usr/bin/env python3
"""Ask a decision model typed questions. One request format for every model and route.

  decide.py -m snap -q questions.json -s "text to judge"
  decide.py -m gemini -q questions.json -f photo.jpg -s "Listing title: red mug"
  decide.py -m snap -q questions.json --batch items.jsonl > results.jsonl

Questions use the OpenRouter/Jev shape; the script converts them for Gemini.
Batch lines are {"id": ..., "state": ...}. Results keep the input order.
Exit codes: 0 all answered, 1 a call failed or a question was not answered, 2 bad usage.
"""
import argparse, base64, json, mimetypes, os, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

# alias: (OpenRouter ID, direct route, direct model ID)
MODELS = {
    "gemini": ("google/gemini-decision-2", "gemini", "gemini-decision-2"),
    "jev": ("typesafe/jev-1.16", "jev", "jev-1.16.0"),
    "snap": ("subquadratic/subq-snap-1.3", None, None),
    "celeris": ("celeris/celeris-1.1-decision", None, None),
    "liquid": ("liquid/d1.3-ultra", None, None),
    "pplx": ("perplexity/pplx-decider-v1.3:free", None, None),
    "nemotron": ("nvidia/nemotron-3.5-decision-8b", None, None),
}
ROUTES = {
    "openrouter": ("https://openrouter.ai/api/v1/decisions", "OPENROUTER_API_KEY"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/decisions", "GEMINI_API_KEY"),
    "jev": ("https://api.typesafe.ai/v1/systemone", "TYPESAFE_API_KEY"),
}
RETRY = {0, 408, 429, 500, 502, 503, 504, 529}
FALLBACK = RETRY | {401, 402, 403}  # never on 400: the request itself is wrong


class CallError(Exception):
    def __init__(self, status, body):
        super().__init__(f"HTTP {status}: {body}")
        self.status = status


def media(path):
    mime = mimetypes.guess_type(path)[0] or ""
    mime = {"audio/x-wav": "audio/wav", "audio/mp4a-latm": "audio/m4a", "audio/mp4": "audio/m4a",
            "audio/x-aiff": "audio/aiff", "video/quicktime": "video/mov"}.get(mime, mime)
    kind = "document" if mime == "application/pdf" else mime.split("/")[0]
    if kind not in ("image", "audio", "video", "document"):
        sys.exit(f"Unsupported file type: {path}")
    with open(path, "rb") as f:
        return kind, mime, base64.b64encode(f.read()).decode(), os.path.basename(path)


def text(v):
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def check(questions):
    """Enforce the strictest model's rules, so one question file works on every model."""
    out = {}
    for key, q in questions.items():
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key):
            raise CallError(400, f"question key {key!r}: use 1-64 of A-Z a-z 0-9 _ -")
        if not q.get("type"):
            raise CallError(400, f"question {key!r}: type is required")
        if not q.get("instructions"):
            raise CallError(400, f"question {key!r}: instructions are required")
        if q.get("type") in ("choice", "score") and not q.get("criteria"):
            raise CallError(400, f"question {key!r}: criteria are required")
        out[key] = {**q, "type": "noul"} if q.get("type") == "predicate" else q
    return out


def build(route, model, state, questions, files, zdr=False):
    headers = {}
    if route == "gemini":
        qs = {}
        for key, q in questions.items():
            q = dict(q)
            q["instructions"] = text(q["instructions"])
            c = q.get("criteria")
            if q["type"] == "noul" and c:
                q["criteria"] = {f"{k}_description": text(v) for k, v in c.items()}
            elif q["type"] == "choice":
                q["criteria"] = {k: "" if v is None else text(v) for k, v in c.items()}
            qs[key] = q
        blocks = [{"type": "text", "text": text(state)}] if state else []
        blocks += [{"type": k, "data": d, "mime_type": m} for k, m, d, _ in files]
        return {"model": model, "input": blocks, "questions": qs}, headers

    body = {"model": model, "state": state, "questions": questions}
    if route == "jev":
        headers["TypeSafe-Danger-Zone-Long-Context"] = "true"
        if any(kind != "image" for kind, *_ in files):
            raise CallError(400, "jev reads images only; use -m gemini for PDF, audio or video")
        if files:
            refs = [f"asset-{i}-{os.urandom(6).hex()}" for i in range(len(files))]
            body["assets"] = {r: {"type": "image", "format": m.split("/")[1], "data_base64": d}
                              for r, (_, m, d, _) in zip(refs, files)}
            body["state"] = ([text(state)] if state else []) + refs
        if files or any(q["type"] == "box" for q in questions.values()):
            headers["TypeSafe-Danger-Zone-Images"] = "true"
        return body, headers

    # OpenRouter: never route to a host that trains on prompts
    body["provider"] = {"data_collection": "deny", **({"zdr": True} if zdr else {})}
    if files:
        parts = [text(state)] if state else []
        for kind, mime, data, name in files:
            url = f"data:{mime};base64,{data}"
            if kind == "image":
                parts.append({"type": "image_url", "image_url": {"url": url}})
            elif kind == "video":
                parts.append({"type": "video_url", "video_url": {"url": url}})
            elif kind == "audio":
                parts.append({"type": "input_audio", "input_audio": {"data": data, "format": mime.split("/")[1]}})
            else:
                parts.append({"type": "file", "file": {"filename": name, "file_data": url}})
        body["state"] = parts
    return body, headers


def post(route, body, headers):
    url, env = ROUTES[route]
    key = os.environ.get(env)
    if not key:
        raise CallError(401, f"{env} is not set")
    auth = {"x-goog-api-key": key} if route == "gemini" else {"Authorization": f"Bearer {key}"}
    req = urllib.request.Request(url, json.dumps(body).encode(),
                                 {**auth, **headers, "Content-Type": "application/json", "User-Agent": "decide.py"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:800]
            # Google reports a bad key as 400
            err, wait = CallError(401 if "API_KEY_INVALID" in msg else e.code, msg), e.headers.get("retry-after")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            err, wait = CallError(0, repr(e)), None
        if err.status not in RETRY or attempt == 3:
            raise err
        delay = min(int(wait), 60) if wait and wait.isdigit() else 2 ** attempt
        print(f"retry in {delay}s: {route} {str(err)[:120]}", file=sys.stderr)
        time.sleep(delay)


def decide(model, state, questions, files=(), route=None, zdr=False):
    """Return {model, route, answers, usage, ms}, plus fallback and unanswered when they apply."""
    or_id, direct, direct_id = MODELS.get(model, (model, None, None))
    if zdr:
        if route not in (None, "openrouter"):
            raise CallError(400, "--zdr works only on the openrouter route")
        route = "openrouter"
    first = route or direct or "openrouter"
    if first != "openrouter" and first != direct:
        raise CallError(400, f"{model} has no direct route; use openrouter")
    questions = check(questions)
    out, start = {}, time.time()
    try:
        used = first
        res = post(used, *build(used, or_id if used == "openrouter" else direct_id, state, questions, files, zdr))
    except CallError as e:
        if route or first == "openrouter" or e.status not in FALLBACK:
            raise
        out["fallback"] = f"{first} failed ({str(e)[:200]}); switched to OpenRouter credits"
        print(f"WARNING: {out['fallback']}", file=sys.stderr)
        used = "openrouter"
        res = post(used, *build(used, or_id, state, questions, files))
    answers = res.get("answers", {})
    out = {"model": res.get("model") or direct_id, "route": used, **out, "answers": answers,
           "usage": res.get("usage", {}), "ms": int((time.time() - start) * 1000)}
    missing = [k for k, q in questions.items() if answers.get(k, {}).get("type") != q["type"]]
    if missing:
        out["unanswered"] = missing
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-m", "--model", default="snap", help=f"{', '.join(MODELS)}, or any OpenRouter decision model ID")
    p.add_argument("-q", "--questions", required=True, help="JSON file, or inline JSON")
    p.add_argument("-s", "--state", help="text or JSON to judge; @path reads a file; - reads stdin")
    p.add_argument("-f", "--file", action="append", default=[], help="image, PDF, audio or video; repeatable")
    p.add_argument("--batch", help="JSONL file of {id, state}")
    p.add_argument("--route", choices=list(ROUTES), help="force one route and turn fallback off")
    p.add_argument("--zdr", action="store_true", help="only hosts that keep no data; uses OpenRouter")
    p.add_argument("-j", "--jobs", type=int, default=8, help="parallel calls in batch mode")
    a = p.parse_args()

    raw = a.questions if a.questions.lstrip().startswith("{") else open(a.questions).read()
    questions = json.loads(raw)
    if a.batch:
        if a.file or a.state:
            p.error("--batch cannot be combined with --state or --file")
        items = [line for line in open(a.batch) if line.strip()]

        def one(line):
            item = {}
            try:
                item = json.loads(line)
                return {"id": item["id"], **decide(a.model, item["state"], questions, route=a.route, zdr=a.zdr)}
            except CallError as e:
                return {"id": item["id"], "error": str(e)}
            except (ValueError, KeyError, TypeError) as e:
                return {"id": item.get("id") if isinstance(item, dict) else None,
                        "error": f"bad batch line ({e!r}): {line.strip()[:100]}"}

        bad = 0
        with ThreadPoolExecutor(a.jobs) as pool:
            for r in pool.map(one, items):
                bad += "error" in r or "unanswered" in r
                print(json.dumps(r, ensure_ascii=False), flush=True)
        print(f"{len(items) - bad}/{len(items)} fully answered", file=sys.stderr)
        sys.exit(1 if bad else 0)

    state = a.state
    if state == "-":
        state = sys.stdin.read()
    elif state and state.startswith("@"):
        state = open(state[1:]).read()
    if state and state.lstrip()[:1] in "{[":
        try:
            state = json.loads(state)
        except ValueError:
            pass
    if not state and not a.file:
        p.error("give --state, --file or --batch")
    try:
        r = decide(a.model, state, questions, [media(f) for f in a.file], a.route, a.zdr)
    except CallError as e:
        sys.exit(f"ERROR: {e}")
    print(json.dumps(r, ensure_ascii=False, indent=2))
    sys.exit(1 if "unanswered" in r else 0)


if __name__ == "__main__":
    main()
