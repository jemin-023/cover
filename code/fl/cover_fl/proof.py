"""Proof that the shared model really changes: a fingerprint of the global LoRA weights and a few greedy text samples.

Used at round 0 and at every evaluation round. It is a SIDE channel: it appends one JSON line per call to a
`proof.ndjson` file and never touches the event stream, the model state, or any random number generator.

    {"round": 6, "run_id": ..., "arm": ..., "seed": ..., "fingerprint": "3fa9c01b22de", "a_fingerprint": ...,
     "theta_norm": 0.41, "samples": {"news": "...", ...}, "ids": {"news": [..], ...}, "base_samples": {...}  # round 0 only
     "tokenizer": "asset" | "hf" | "none", "decode_s": 0.7}

Where the file goes: $COVER_FL_PROOF, else the directory of $COVER_FL_EVENTS + /proof.ndjson; with neither set, on_eval
does nothing. NOT *.jsonl on purpose: stream.py reads every *.jsonl beside events.jsonl as an archived run, and demo_driver
treats any /events/*.jsonl other than events.jsonl as "an arm has finished". Any exception inside on_eval is caught and printed to stderr, never raised.

Wiring (done by the owner of core.py, not here): see `on_eval` below.

Tokenizer. The cover-fl images ship GPT-2 weights but no tokenizer files, and the data pools are pre-tokenized. Text needs
GPT-2's BPE vocabulary: put its `tokenizer.json` at cover_fl/assets/gpt2_tokenizer.json (the stage override mounts
cover_fl read-only into the server, so the file is visible there). Without it the prompts are the first tokens of a fixed
test sequence of each domain and the samples are reported as token ids (`text` = "#464 #1893 ...").
"""
import hashlib
import json
import os
import pathlib
import random
import sys
import time

import numpy as np

EVERY = int(os.environ.get("COVER_FL_PROOF_EVERY", "5"))       # write a proof line at round 0 and every EVERY rounds
N_NEW = int(os.environ.get("COVER_FL_PROOF_TOKENS", "12"))   # tokens decoded per prompt: ~90 ms each for all 5 prompts on 2 CPU threads
PAD_ID = 50256                  # GPT-2 <|endoftext|>
ASSET = pathlib.Path(__file__).resolve().parent / "assets" / "gpt2_tokenizer.json"
DOMAINS = ["news", "wiki", "dialog", "legal", "code"]     # client order of fedlora.DOMAINS
PROMPTS = {                      # one fixed prompt per client domain
    "news": "The government announced on Monday that",
    "wiki": "The history of the city begins in",
    "dialog": "A: Hi, how are you doing today?\nB:",
    "legal": "The parties hereby agree that the Licensee shall",
    "code": "for i in range(10):\n    print(",       # "def fibonacci(n):" only ever decoded to indentation
}
FALLBACK_PROMPT_TOKENS = 8
_TOK = {}


def _log(msg):
    print(f"[proof] {msg}", file=sys.stderr, flush=True)


# ------------------------------------------------------------------ tokenizer
class _Tok:
    kind = "none"

    def encode(self, text):
        raise NotImplementedError

    def decode(self, ids):
        raise NotImplementedError


class _AssetTok(_Tok):
    kind = "asset"

    def __init__(self, path):
        from tokenizers import Tokenizer
        self.t = Tokenizer.from_file(str(path))

    def encode(self, text):
        return list(self.t.encode(text).ids)

    def decode(self, ids):
        return self.t.decode(list(ids))


class _HFTok(_Tok):
    kind = "hf"

    def __init__(self):
        from transformers import AutoTokenizer
        self.t = AutoTokenizer.from_pretrained("gpt2", local_files_only=True)

    def encode(self, text):
        return list(self.t.encode(text))

    def decode(self, ids):
        return self.t.decode(list(ids))


def tokenizer():
    """The GPT-2 tokenizer, or None when neither the asset file nor a local Hugging Face cache has one."""
    if "t" in _TOK:
        return _TOK["t"]
    tok = None
    for make in (lambda: _AssetTok(ASSET) if ASSET.is_file() else None, _HFTok):
        try:
            cand = make()
            if cand is not None and cand.encode("The cat") and cand.decode(cand.encode("The cat")).strip() == "The cat":
                tok = cand
                break
        except Exception:                      # missing files, no tokenizers package, offline: all mean "not available"
            continue
    _TOK["t"] = tok
    return tok


# ------------------------------------------------------------------ pieces
def fingerprint(blocks):
    """First 12 hex chars of SHA-256 over the float32 bytes of `blocks` ([[tensor] x L], e.g. ServerLogic.theta, or
    fed.A). Reads only; the same weights always give the same string, any change gives a different one."""
    h = hashlib.sha256()
    for layer in blocks:
        for t in layer:
            a = np.ascontiguousarray(t.detach().float().cpu().numpy(), dtype=np.float32)
            h.update(str(a.shape).encode())
            h.update(a.tobytes())
    return h.hexdigest()[:12]


class _RngGuard:
    """Saves and restores the torch (CPU and CUDA), numpy-global and python RNG states around a block."""

    def __enter__(self):
        import torch
        self.py, self.np, self.torch = random.getstate(), np.random.get_state(), torch.get_rng_state()
        self.cuda = torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None
        return self

    def __exit__(self, *exc):
        import torch
        random.setstate(self.py)
        np.random.set_state(self.np)
        torch.set_rng_state(self.torch)
        if self.cuda is not None:
            torch.cuda.set_rng_state_all(self.cuda)
        return False


def _prompt_ids(server, tok):
    """{domain: [token ids]}: the fixed text prompts (tokenizer available) or the head of a fixed test sequence."""
    if tok is not None:
        return {d: tok.encode(PROMPTS[d]) for d in DOMAINS}
    return {d: [int(x) for x in np.asarray(server.test[k][0])[:FALLBACK_PROMPT_TOKENS]] for k, d in enumerate(DOMAINS)}


def _render(tok, ids):
    return tok.decode(ids) if tok is not None else " ".join(f"#{i}" for i in ids)


def samples(fed, theta, prompts_ids, tok=None, n_new=N_NEW):
    """Greedy-decode n_new tokens for each prompt with the model whose LoRA B blocks are `theta`.
    Returns ({domain: text}, {domain: generated ids}). Batched with left padding. torch.no_grad, no sampling, RNG states
    restored, and the model's B blocks are put back as they were."""
    import torch
    model = getattr(fed.model, "_orig_mod", fed.model)
    keep = [[b.detach().clone() for b in layer] for layer in fed.B]
    doms = list(prompts_ids)
    width = max(len(prompts_ids[d]) for d in doms)
    ids = torch.full((len(doms), width), PAD_ID, dtype=torch.long)
    mask = torch.zeros((len(doms), width), dtype=torch.long)
    for i, d in enumerate(doms):
        p = prompts_ids[d]
        ids[i, width - len(p):] = torch.tensor(p, dtype=torch.long)
        mask[i, width - len(p):] = 1
    try:
        with _RngGuard(), torch.no_grad():
            fed.set(theta)
            out = model.generate(input_ids=ids.to(fed.dev), attention_mask=mask.to(fed.dev), max_new_tokens=n_new,
                                 min_new_tokens=n_new, do_sample=False, num_beams=1, temperature=None, top_p=None,
                                 top_k=None, pad_token_id=PAD_ID, use_cache=True)
        gen = out[:, width:].cpu().tolist()
    finally:
        with torch.no_grad():
            for layer, saved in zip(fed.B, keep):
                for b, v in zip(layer, saved):
                    b.copy_(v)
    texts = {d: _render(tok, gen[i]) for i, d in enumerate(doms)}
    return texts, {d: gen[i] for i, d in enumerate(doms)}


# ------------------------------------------------------------------ hook
def proof_path():
    p = os.environ.get("COVER_FL_PROOF")
    if p:
        return p
    ev = os.environ.get("COVER_FL_EVENTS")
    return os.path.join(os.path.dirname(os.path.abspath(ev)), "proof.ndjson") if ev else None


def on_eval(server, rnd):
    """Append the proof line for round `rnd` (0 = the untrained model, t + 1 after round index t) to proof.ndjson.

    Call it AFTER the server has evaluated the global model for that round (fed.evaluate leaves the global B blocks in the
    model, which this function does not rely on or change). `server` is a core.ServerLogic: it reads server.fed,
    server.theta, server.test, server.cfg. No-op without COVER_FL_PROOF / COVER_FL_EVENTS; never raises."""
    try:
        if EVERY > 1 and int(rnd) % EVERY != 0:   # the stage show evaluates every round; samples stay every 5
            return
        path = proof_path()
        if not path:
            return
        t0 = time.time()
        tok = tokenizer()
        prompts = _prompt_ids(server, tok)
        texts, gen = samples(server.fed, server.theta, prompts, tok)
        line = {
            "round": int(rnd), "run_id": str(getattr(server, "run_id", "")), "arm": str(getattr(server.cfg, "arm", "")),
            "seed": int(getattr(server.cfg, "seed", -1)), "time": float(t0),
            "fingerprint": fingerprint(server.theta), "a_fingerprint": fingerprint(server.fed.A),
            "theta_norm": float(sum(float((v.float() ** 2).sum()) for th in server.theta for v in th) ** 0.5),
            "n_new": N_NEW, "samples": texts, "ids": gen, "prompts": {d: _render(tok, prompts[d]) for d in DOMAINS},
            "tokenizer": tok.kind if tok else "none",
        }
        if int(rnd) == 0:
            line["base_samples"] = texts        # theta = 0 (B = 0): the model is plain GPT-2
        line["decode_s"] = round(time.time() - t0, 3)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(line, ensure_ascii=False, allow_nan=False) + "\n")
    except Exception as e:                      # the run must never fail because of a proof line
        _log(f"on_eval({rnd}) skipped: {e!r}")
