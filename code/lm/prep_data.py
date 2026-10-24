"""Stream five text domains from the HF hub and pack them into 128-token GPT-2 blocks (one .npy per domain and split).
Documents are split before packing (test docs first, then train docs), so no document spans the train/test boundary.
Each document contributes at most CAP tokens, so a few long files cannot fill a domain's pool.
Run once: .venv-lm/bin/python code/lm/prep_data.py  →  code/lm/data/{domain}_{train,test}.npy (uint16, rows of SEQ)
"""
import os
import re
import numpy as np
from datasets import load_dataset
from transformers import AutoTokenizer

SEQ, CAP = 128, 512
N_TEST, N_TRAIN = 300, 2400
OUT = os.path.join(os.path.dirname(__file__), "data")
DOMAINS = {                                   # client index in world X = position in this dict
    "news":   ("vblagoje/cc_news", None, "text"),
    "wiki":   ("Salesforce/wikitext", "wikitext-103-raw-v1", "text"),
    "dialog": ("knkarthick/dialogsum", None, "dialogue"),
    "legal":  ("FiscalNote/billsum", None, "text"),
    "code":   ("codeparrot/codeparrot-clean-valid", None, "content"),
}


def keep(domain, text):
    if domain == "wiki":                      # wikitext rows are paragraphs; drop headings and short lines
        return len(text) > 300 and not text.lstrip().startswith("=")
    if domain == "code":                      # drop minified or data-blob files
        lines = text.splitlines()
        return len(text) > 300 and max(map(len, lines)) < 200 and len(re.findall(r"[A-Za-z]", text)) > 0.3 * len(text)
    return len(text) > 200


def main():
    os.makedirs(OUT, exist_ok=True)
    tok = AutoTokenizer.from_pretrained("gpt2")
    for d, (name, cfg, field) in DOMAINS.items():
        if os.path.exists(os.path.join(OUT, f"{d}_train.npy")):
            print(d, "exists, skipping", flush=True)
            continue
        blocks = {"test": [], "train": []}
        buf, split, ndocs = [], "test", 0
        for ex in load_dataset(name, cfg, split="train", streaming=True):
            text = ex[field]
            if not isinstance(text, str) or not keep(d, text):
                continue
            buf += tok(text)["input_ids"][:CAP] + [tok.eos_token_id]
            ndocs += 1
            while len(buf) >= SEQ:
                blocks[split].append(buf[:SEQ])
                buf = buf[SEQ:]
            if split == "test" and len(blocks["test"]) >= N_TEST:
                blocks["test"], buf, split = blocks["test"][:N_TEST], [], "train"   # docs never straddle splits
            elif split == "train" and len(blocks["train"]) >= N_TRAIN:
                break
        for s in ("test", "train"):
            a = np.array(blocks[s][:N_TRAIN if s == "train" else N_TEST], dtype=np.uint16)
            np.save(os.path.join(OUT, f"{d}_{s}.npy"), a)
        print(f"{d}: {ndocs} docs -> test {len(blocks['test'])}, train {len(blocks['train'])} blocks", flush=True)


if __name__ == "__main__":
    main()
