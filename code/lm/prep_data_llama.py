"""Llama-tokenised twin of prep_data.py (exploratory TinyLlama scale check, WORKLOG 2026-11-28).
Same five domains, same HF streams (same documents in the same order), same keep() filters, same constants (SEQ = 128,
CAP = 512 tokens per document, N_TEST = 300 / N_TRAIN = 2400 blocks, test documents first, no document straddles the
split, EOS after every document) - only the tokenizer differs: TinyLlama's (Llama-2 SentencePiece, vocab 32000, so uint16
holds the ids). Each document is encoded as [BOS] + tokens[:CAP-1] + [EOS] (BOS = Llama's document marker; GPT-2 has none),
so a document is at most CAP + 1 tokens, as in prep_data.py.
Run once: .venv-lm/bin/python code/lm/prep_data_llama.py  ->  code/lm/data_llama/{domain}_{train,test}.npy (uint16)
"""
import os
import numpy as np
from datasets import load_dataset
from transformers import AutoTokenizer

import prep_data as P

TOK = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_llama")


def main():
    os.makedirs(OUT, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(TOK)
    SEQ, CAP, N_TEST, N_TRAIN = P.SEQ, P.CAP, P.N_TEST, P.N_TRAIN
    for d, (name, cfg, field) in P.DOMAINS.items():
        if os.path.exists(os.path.join(OUT, f"{d}_train.npy")):
            print(d, "exists, skipping", flush=True)
            continue
        blocks = {"test": [], "train": []}
        buf, split, ndocs = [], "test", 0
        for ex in load_dataset(name, cfg, split="train", streaming=True):
            text = ex[field]
            if not isinstance(text, str) or not P.keep(d, text):
                continue
            buf += tok(text)["input_ids"][:CAP] + [tok.eos_token_id]       # BOS + first CAP-1 tokens, then EOS
            ndocs += 1
            while len(buf) >= SEQ:
                blocks[split].append(buf[:SEQ])
                buf = buf[SEQ:]
            if split == "test" and len(blocks["test"]) >= N_TEST:
                blocks["test"], buf, split = blocks["test"][:N_TEST], [], "train"
            elif split == "train" and len(blocks["train"]) >= N_TRAIN:
                break
        for s in ("test", "train"):
            a = np.array(blocks[s][:N_TRAIN if s == "train" else N_TEST], dtype=np.uint16)
            assert a.max() < 32000 and a.shape[1] == SEQ
            np.save(os.path.join(OUT, f"{d}_{s}.npy"), a)
        print(f"{d}: {ndocs} docs -> test {len(blocks['test'])}, train {len(blocks['train'])} blocks", flush=True)


if __name__ == "__main__":
    main()
