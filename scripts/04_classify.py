"""Label every work in the frozen corpus with Claude Haiku 5.5 through the Message Batches API.

Requests go to the local LiteLLM proxy's Anthropic pass-through (localhost:4000), which holds the provider key;
the script holds only the proxy's local key (Keychain item LITELLM_LOCAL_KEY). Elsewhere, set ANTHROPIC_BASE
to https://api.anthropic.com and LITELLM_LOCAL_KEY is not used: ANTHROPIC_API_KEY is sent instead.

usage: python3 04_classify.py submit | status | fetch
Out:   local/batches.json      batch ids
       data/labels_raw.jsonl.gz every raw response, as returned (committed: model output, no abstract text)
"""
import gzip, hashlib, json, os, sys, urllib.request
from lib import DATA, LOCAL, keychain

MODEL = "claude-haiku-5-5"
CHUNK = 20_000  # requests per batch: well under the API limits of 100,000 requests and 256 MB
BASE = os.environ.get("ANTHROPIC_BASE", "http://localhost:4000/anthropic")
RUN = os.environ.get("RUN", "v4")  # v3: the first full run (narrow definition of empirical), prompt_v3.txt
PROMPT = open(os.path.join(os.path.dirname(__file__), "prompt.txt" if RUN == "v4" else f"prompt_{RUN}.txt")).read() + \
    ('\nAnswer with JSON only: {"style": "theoretical|empirical|econometric|essay|not_research", "confidence": "high|medium|low", "model_and_data": true|false}'
     if RUN == "v4" else '\nAnswer with JSON only: {"style": "theoretical|empirical|econometric|essay|not_research", "confidence": "high|medium|low"}')
PROMPT_SHA = hashlib.sha256(PROMPT.encode()).hexdigest()[:12]


def headers():
    h = {"anthropic-version": "2023-06-01", "Content-Type": "application/json"}
    if "localhost" in BASE:
        h["Authorization"] = f"Bearer {keychain('LITELLM_LOCAL_KEY')}"
    else:
        h["x-api-key"] = keychain("ANTHROPIC_API_KEY")
    return h


def call(path, data=None):
    req = urllib.request.Request(f"{BASE}/v1/messages/batches{path}", headers=headers(),
                                 data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req, timeout=1200) as r:
        return r.read().decode()


def corpus():
    raw = sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1]
    with gzip.open(raw, "rt") as f:
        for line in f:
            yield json.loads(line)


def request(w):
    body = (f"JOURNAL: {w['journal']}\nYEAR: {w['year']}\nTITLE: {w['title']}\nPAGES: {w['pages'] or 'unknown'}\n"
            f"ABSTRACT: {w['abstract'] or '(none available)'}")
    return {"custom_id": w["id"], "params": {
        "model": MODEL, "max_tokens": 200, "thinking": {"type": "disabled"},
        "system": PROMPT, "messages": [{"role": "user", "content": body}]}}


def submit():
    state_path = LOCAL / f"batches_{RUN}.json"
    state = json.load(open(state_path)) if state_path.exists() else {"prompt_sha": PROMPT_SHA, "model": MODEL, "batches": []}
    if state["prompt_sha"] != PROMPT_SHA:
        raise SystemExit("prompt changed since earlier batches; start a new run")
    done = {i for b in state["batches"] for i in b.get("ids", [])}
    todo = [request(w) for w in corpus() if w["id"] not in done]
    for k in range(0, len(todo), CHUNK):
        chunk = todo[k:k + CHUNK]
        d = json.loads(call("", {"requests": chunk}))
        state["batches"].append({"id": d["id"], "n": len(chunk), "ids": [r["custom_id"] for r in chunk]})
        json.dump(state, open(state_path, "w"))
        print("submitted", d["id"], len(chunk), flush=True)


def status():
    state = json.load(open(LOCAL / f"batches_{RUN}.json"))
    ended = True
    for b in state["batches"]:
        d = json.loads(call(f"/{b['id']}"))
        print(b["id"], d["processing_status"], d["request_counts"])
        ended &= d["processing_status"] == "ended"
    return ended


def fetch():
    state = json.load(open(LOCAL / f"batches_{RUN}.json"))
    with gzip.open(DATA / f"labels_raw_{RUN}.jsonl.gz", "wt") as out:
        for b in state["batches"]:
            for line in call(f"/{b['id']}/results").splitlines():
                r = json.loads(line)
                out.write(json.dumps({"batch": b["id"], "model": MODEL, "prompt_sha": PROMPT_SHA, **r}) + "\n")
    print("written", DATA / f"labels_raw_{RUN}.jsonl.gz")


if __name__ == "__main__":
    {"submit": submit, "status": lambda: sys.exit(0 if status() else 1), "fetch": fetch}[sys.argv[1]]()
