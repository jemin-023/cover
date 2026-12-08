"""Task A2 (D10): Empirical Privacy Probe (CPU, read-only w.r.t. core/fedlora).

Runs:
  1. Experiment A: Membership Inference Assessment (MIA) on trained global models
     (COVER-clip vs FedAvg-n, world=X, profile=tiny, T=6, seeds 100,101,102).
     Evaluates per-example cross-entropy loss on client train members vs domain-matched
     held-out non-members, reporting generalization gap, raw-loss ROC-AUC, and
     base-normalized (theta - theta_0) ROC-AUC + TPR@10%FPR.
  2. Experiment B1: Update-level sample-alignment exposure (honest-but-curious server
     computing cosine similarity between transmitted client_sketch / client_fit updates
     and candidate sequence gradients).
  3. Experiment B2: Controlled single-sequence embedding-inversion probe (DLG-style
     continuous embedding optimization matching W[0] sketch grad vs B[0] LoRA-B update)
     measuring token recovery rate on a permitted tiny test sequence.

All outputs are written under research/d10/. Does not modify any project source files.
"""
import json
import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FL_DIR = os.path.join(ROOT, "code", "fl")
if FL_DIR not in sys.path:
    sys.path.insert(0, FL_DIR)

from cover_fl import core, profiles  # noqa: E402
from cover_fl.profiles import FL      # noqa: E402


def roc_auc_and_tpr_at_fpr(scores_pos, scores_neg, target_fpr=0.10):
    """Exact ROC-AUC (higher score = more likely member) and TPR at target FPR."""
    pos = np.asarray(scores_pos, dtype=np.float64)
    neg = np.asarray(scores_neg, dtype=np.float64)
    # Mann-Whitney U with tie handling
    diff = pos[:, None] - neg[None, :]
    auc = float(np.mean((diff > 0) + 0.5 * (diff == 0)))
    # Threshold at (1 - target_fpr) quantile of negatives
    thresh = float(np.quantile(neg, 1.0 - target_fpr))
    tpr = float(np.mean(pos >= thresh))
    return auc, tpr


def per_example_ce(fed, theta, seqs, bs=16):
    """Mean next-token cross-entropy (nats/token) for each sequence in seqs."""
    fed.set(theta)
    losses = []
    with torch.no_grad():
        for i in range(0, len(seqs), bs):
            ids = fed.ids(seqs[i:i + bs])
            lg = fed.model(input_ids=ids).logits[:, :-1].float()
            tgt = ids[:, 1:]
            # per-token CE -> mean over sequence tokens
            tok_ce = F.cross_entropy(
                lg.reshape(-1, lg.size(-1)), tgt.reshape(-1), reduction="none"
            ).reshape(ids.size(0), -1)
            losses.extend(tok_ce.mean(dim=1).cpu().numpy().tolist())
    return np.asarray(losses, dtype=np.float64)


def run_experiment_a(seeds=(100, 101, 102), arms=("COVER-clip", "FedAvg-n"), T=6):
    print("=== Experiment A: Membership Inference Assessment ===", flush=True)
    profiles.apply_profile("tiny")
    pools = profiles.load_pools("tiny")
    raw_pools = FL.load_pools()  # full pools to get >=200 non-member test sequences per domain

    records = []
    for arm in arms:
        for seed in seeds:
            cfg = core.RunConfig(
                world="X", arm=arm, seed=seed, T=T, eval_every=2,
                lr0=0.2, decay=20.0, profile="tiny", device="cpu",
            )
            train, _ = core.prepare(cfg)
            fed = core.make_fed(cfg)

            # Base model (theta = 0) losses for reference-normalized MIA
            theta0 = fed.zeros()
            evs, srv = core.simulate_inprocess(cfg, return_server=True)
            assert evs[-1]["ok"], f"Run failed: {arm} seed={seed}"

            rng = np.random.default_rng([seed, 999])
            for k in range(FL.K):
                dom = FL.DOMAINS[k]
                tr_k = train[k]
                # Subsample up to 200 member sequences from train[k]
                n_mem = min(200, len(tr_k))
                mem_idx = rng.choice(len(tr_k), n_mem, replace=False)
                mem_seqs = tr_k[mem_idx]

                # Non-member sequences from held-out domain test split (sliced to SEQ_CUT=32)
                te_pool = raw_pools[dom][1][:, :32]
                n_non = min(200, len(te_pool))
                non_idx = rng.choice(len(te_pool), n_non, replace=False)
                non_seqs = te_pool[non_idx]

                ce_mem_tr = per_example_ce(fed, srv.theta, mem_seqs)
                ce_non_tr = per_example_ce(fed, srv.theta, non_seqs)
                ce_mem_0 = per_example_ce(fed, theta0, mem_seqs)
                ce_non_0 = per_example_ce(fed, theta0, non_seqs)

                # Lower loss = member -> negate loss for MIA score
                auc_raw, tpr_raw = roc_auc_and_tpr_at_fpr(-ce_mem_tr, -ce_non_tr)
                # Reference-normalized: larger drop (ce_0 - ce_tr) = member
                drop_mem = ce_mem_0 - ce_mem_tr
                drop_non = ce_non_0 - ce_non_tr
                auc_norm, tpr_norm = roc_auc_and_tpr_at_fpr(drop_mem, drop_non)

                rec = {
                    "arm": arm,
                    "seed": int(seed),
                    "cid": int(k),
                    "domain": dom,
                    "n_train": int(FL.N_TRAIN[k]),
                    "n_mem_eval": int(n_mem),
                    "n_non_eval": int(n_non),
                    "train_loss_mean": float(ce_mem_tr.mean()),
                    "train_loss_std": float(ce_mem_tr.std()),
                    "test_loss_mean": float(ce_non_tr.mean()),
                    "test_loss_std": float(ce_non_tr.std()),
                    "gen_gap": float(ce_non_tr.mean() - ce_mem_tr.mean()),
                    "auc_raw_loss": auc_raw,
                    "tpr10_raw_loss": tpr_raw,
                    "auc_ref_norm": auc_norm,
                    "tpr10_ref_norm": tpr_norm,
                }
                records.append(rec)
                print(
                    f"  {arm:10s} s={seed} c{k}({dom:6s}): gap={rec['gen_gap']:+.4f} "
                    f"AUC_raw={auc_raw:.3f} AUC_norm={auc_norm:.3f}",
                    flush=True,
                )
    return records


def _flat_grad_dict(d):
    return np.concatenate([np.asarray(a, dtype=np.float64).ravel() for l in sorted(d) for a in d[l]])


def _cos(a, b):
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def run_experiment_b1(seed=100):
    """Update-level sample-alignment exposure: client_sketch (W) vs client_fit (B)."""
    print("=== Experiment B1: Update-Level Sample Alignment Exposure ===", flush=True)
    cfg = core.RunConfig(
        world="X", arm="COVER-clip", seed=seed, T=2, eval_every=1,
        lr0=0.2, decay=20.0, profile="tiny", device="cpu",
    )
    train, _ = core.prepare(cfg)
    fed = core.make_fed(cfg)
    raw_pools = FL.load_pools()
    srv = core.ServerLogic(cfg, fed, engine="inprocess")
    ins = srv.sketch_instructions()

    # Probe target: weak client k=4 (code, N_TRAIN=200, lowest=0 under COVER-clip)
    k = 4
    dom = FL.DOMAINS[k]
    sketch_idx = ins[k]["idx"]  # N_SKETCH=2 sequences
    sketch_out = core.client_sketch(fed, train[k], sketch_idx, lowest=0)
    g_sketch_flat = _flat_grad_dict(sketch_out)

    # Non-member pool
    te_pool = raw_pools[dom][1][:, :32]
    rng_eval = np.random.default_rng([seed, 777])
    non_idx = rng_eval.choice(len(te_pool), 40, replace=False)

    # Single-example sketch W-gradient alignment
    mem_cos_sketch, non_cos_sketch = [], []
    for idx in sketch_idx:
        ex_g = core.client_sketch(fed, train[k], np.array([idx]), lowest=0)
        mem_cos_sketch.append(_cos(g_sketch_flat, _flat_grad_dict(ex_g)))
    for idx in non_idx:
        ex_g = core.client_sketch(fed, te_pool, np.array([idx]), lowest=0)
        non_cos_sketch.append(_cos(g_sketch_flat, _flat_grad_dict(ex_g)))
    auc_sketch, tpr_sketch = roc_auc_and_tpr_at_fpr(mem_cos_sketch, non_cos_sketch)

    # Now finish sketch and run client_fit at round t=0 for k=4
    grads = {j: core.client_sketch(fed, train[j], ins[j]["idx"], ins[j]["lowest"]) for j in range(FL.K)}
    srv.finish_sketch(grads)
    srv.begin()
    plan = srv.plan_round(0)
    # Ensure k=4 is probed even if absent in this seed's plan; use deterministic steps=2, lowest=0
    p4 = plan.get(k) or {
        "seed": seed, "t": 0, "k": k, "steps": 2, "lowest": 0, "lr": 0.2,
        "theta": core.pack_blocks(srv.theta), "A": srv.A_arrays(), "crashed": False,
    }
    fit_out = core.client_fit(fed, train[k], p4)
    # Reconstruct exact batch indices used by fed.local: rng = default_rng([seed, 0, k, 7])
    fit_rng = np.random.default_rng([seed, 0, k, 7])
    fit_indices = np.concatenate([fit_rng.integers(0, len(train[k]), FL.BATCH) for _ in range(int(p4["steps"]))])
    fit_indices = np.unique(fit_indices)

    raw_fit_flat = np.concatenate([np.asarray(a, dtype=np.float64).ravel() for a in fit_out["raw"]])
    # Attacker computes 1-step LoRA-B gradient at theta_0 for candidate sequences
    theta0 = core.unpack_blocks(p4["theta"], range(FL.L), fed.dev)
    theta0_list = [theta0[l] for l in range(FL.L)]

    def single_b_update_flat(dataset, idx_one):
        gs = fed.grads(theta0_list, dataset, np.array([idx_one]), int(p4["lowest"]))
        # Gradient descent step direction is -g
        return -np.concatenate([g.detach().double().cpu().numpy().ravel() for g in gs])

    mem_cos_fit, non_cos_fit = [], []
    for idx in fit_indices:
        mem_cos_fit.append(_cos(raw_fit_flat, single_b_update_flat(train[k], idx)))
    for idx in non_idx:
        non_cos_fit.append(_cos(raw_fit_flat, single_b_update_flat(te_pool, idx)))
    auc_fit, tpr_fit = roc_auc_and_tpr_at_fpr(mem_cos_fit, non_cos_fit)

    res = {
        "seed": int(seed),
        "cid": int(k),
        "domain": dom,
        "sketch": {
            "n_examples": int(len(sketch_idx)),
            "n_non_members": int(len(non_idx)),
            "n_elements": int(len(g_sketch_flat)),
            "mem_cos_mean": float(np.mean(mem_cos_sketch)),
            "mem_cos_vals": [float(x) for x in mem_cos_sketch],
            "non_cos_mean": float(np.mean(non_cos_sketch)),
            "non_cos_std": float(np.std(non_cos_sketch)),
            "auc": auc_sketch,
            "tpr10": tpr_sketch,
        },
        "fit": {
            "steps": int(p4["steps"]),
            "batch": int(FL.BATCH),
            "lowest": int(p4["lowest"]),
            "n_unique_examples": int(len(fit_indices)),
            "n_non_members": int(len(non_idx)),
            "n_elements_raw": int(len(raw_fit_flat)),
            "mem_cos_mean": float(np.mean(mem_cos_fit)),
            "mem_cos_vals": [float(x) for x in mem_cos_fit],
            "non_cos_mean": float(np.mean(non_cos_fit)),
            "non_cos_std": float(np.std(non_cos_fit)),
            "auc": auc_fit,
            "tpr10": tpr_fit,
        },
    }
    print(f"  sketch (N={len(sketch_idx)}, D={len(g_sketch_flat)}): mem_cos={res['sketch']['mem_cos_mean']:.4f} vs non={res['sketch']['non_cos_mean']:.4f} AUC={auc_sketch:.3f}", flush=True)
    print(f"  fit    (N={len(fit_indices)}, D={len(raw_fit_flat)}): mem_cos={res['fit']['mem_cos_mean']:.4f} vs non={res['fit']['non_cos_mean']:.4f} AUC={auc_fit:.3f}", flush=True)
    return res


def run_experiment_b2(seed=100, seq_len=16, opt_steps=120):
    """Controlled single-sequence embedding-inversion probe on layer-0 c_attn."""
    print("=== Experiment B2: Controlled Single-Sequence Embedding Inversion Probe ===", flush=True)
    profiles.apply_profile("tiny")
    raw_pools = FL.load_pools()
    fed = FL.Fed(dev="cpu", amp=False, compile_model=False)
    # Use 1 permitted test sequence from legal_test.npy sliced to seq_len=16
    target_ids = torch.from_numpy(raw_pools["legal"][1][:1, :seq_len].astype(np.int64))

    base_model = getattr(fed.model, "_orig_mod", fed.model).base_model.model
    wte = base_model.transformer.wte.weight.detach()  # (vocab, 768)
    wpe = base_model.transformer.wpe.weight.detach()  # (1024, 768)
    pos_ids = torch.arange(seq_len, dtype=torch.long).unsqueeze(0)
    pos_emb = wpe[pos_ids]  # (1, seq_len, 768)

    # Layer-0 c_attn tensors: W[0][0] (768, 2304), B[0][0] (2304, 8)
    fed.set(fed.zeros())
    w0 = fed.W[0][0]
    b0 = fed.B[0][0]

    # Ground-truth gradients on target_ids
    w0.requires_grad_(True)
    loss_w = fed.loss(target_ids)
    g_w0_true = torch.autograd.grad(loss_w, [w0])[0].detach() / float(FL.LOSS_SCALE)
    w0.requires_grad_(False)

    # Initialize A via SVD of g_w0_true (same 1-client sketch spirit) so B0 gradient is non-zero
    U, _, _ = torch.linalg.svd(g_w0_true.float(), full_matrices=False)
    with torch.no_grad():
        fed.A[0][0].copy_(U[:, :FL.R].T)

    b0.requires_grad_(True)
    loss_b = fed.loss(target_ids)
    g_b0_true = torch.autograd.grad(loss_b, [b0])[0].detach() / float(FL.LOSS_SCALE)
    b0.requires_grad_(False)

    def invert(target_param, target_grad, label):
        torch.manual_seed(seed)
        # Initialize dummy token embeddings near mean embedding scale
        emb_scale = float(wte.std().item())
        dummy_tok_emb = torch.randn((1, seq_len, wte.shape[1]), requires_grad=True)
        with torch.no_grad():
            dummy_tok_emb.mul_(emb_scale)
        opt = torch.optim.Adam([dummy_tok_emb], lr=0.1)
        target_param.requires_grad_(True)
        hist = []
        with torch.nn.attention.sdpa_kernel(torch.nn.attention.SDPBackend.MATH):
            for step in range(opt_steps):
                opt.zero_grad()
                inp_embeds = dummy_tok_emb + pos_emb
                logits = fed.model(inputs_embeds=inp_embeds).logits
                ce = F.cross_entropy(logits[:, :-1].float().reshape(-1, logits.size(-1)), target_ids[:, 1:].reshape(-1))
                g_pred = torch.autograd.grad(ce, [target_param], create_graph=True)[0]
                # Cosine + L2 matching loss
                grad_loss = 1.0 - F.cosine_similarity(g_pred.reshape(-1), target_grad.reshape(-1), dim=0)
                grad_loss.backward()
                opt.step()
                if step in (0, opt_steps // 2, opt_steps - 1):
                    hist.append({"step": step, "cos_loss": float(grad_loss.item())})
        target_param.requires_grad_(False)

        # Nearest-neighbor projection to GPT-2 vocab embeddings
        with torch.no_grad():
            e_norm = F.normalize(dummy_tok_emb[0], dim=-1)
            wte_norm = F.normalize(wte, dim=-1)
            sim = e_norm @ wte_norm.T
            rec_ids = sim.argmax(dim=-1).cpu().numpy()
            true_ids = target_ids[0].cpu().numpy()
            exact_acc = float(np.mean(rec_ids == true_ids))
            set_overlap = float(len(set(rec_ids.tolist()) & set(true_ids.tolist())) / len(set(true_ids.tolist())))
        print(f"  Inversion [{label}]: final_cos_loss={hist[-1]['cos_loss']:.4f}, token_acc={exact_acc:.3f}, vocab_overlap={set_overlap:.3f}", flush=True)
        return {
            "label": label,
            "param_shape": list(target_param.shape),
            "param_numel": int(target_param.numel()),
            "opt_steps": int(opt_steps),
            "final_cos_sim": float(1.0 - hist[-1]["cos_loss"]),
            "token_exact_acc": exact_acc,
            "token_set_overlap": set_overlap,
            "history": hist,
        }

    inv_w = invert(w0, g_w0_true, "client_sketch_W0_c_attn")
    inv_b = invert(b0, g_b0_true, "client_fit_B0_c_attn")
    return {
        "seed": int(seed),
        "seq_len": int(seq_len),
        "note": "Controlled probe with known target_ids[:, 1:] labels to isolate embedding-space invertibility from label-recovery.",
        "sketch_W0": inv_w,
        "fit_B0": inv_b,
    }


def make_plots(mia_records, b1_res):
    # Plot 1: MIA ROC-AUC across arms & clients
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, (metric, title) in zip(
        axes,
        [("auc_raw_loss", "Raw-Loss MIA ROC-AUC"), ("auc_ref_norm", "Base-Normalized MIA ROC-AUC")],
    ):
        xs = np.arange(FL.K)
        width = 0.35
        for idx, arm in enumerate(["COVER-clip", "FedAvg-n"]):
            means, stds = [], []
            for k in range(FL.K):
                vals = [r[metric] for r in mia_records if r["arm"] == arm and r["cid"] == k]
                means.append(np.mean(vals))
                stds.append(np.std(vals))
            ax.bar(xs + (idx - 0.5) * width, means, width, yerr=stds, capsize=3, label=arm, alpha=0.85)
        ax.axhline(0.5, color="black", linestyle="--", linewidth=1, label="Random (0.5)")
        ax.set_xticks(xs)
        ax.set_xticklabels([f"c{k}\n({FL.DOMAINS[k]})" for k in range(FL.K)], fontsize=8)
        ax.set_ylim(0.35, 0.75)
        ax.set_ylabel("ROC-AUC")
        ax.set_title(title)
        ax.legend(fontsize=8)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "a2_mia_roc_auc.png"), dpi=150)
    plt.close(fig)

    # Plot 2: Update-level sample alignment cosine distributions (sketch vs fit)
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    labels = ["client_sketch\n(W, N=2)", "client_fit\n(LoRA-B, N<=8)"]
    mem_means = [b1_res["sketch"]["mem_cos_mean"], b1_res["fit"]["mem_cos_mean"]]
    non_means = [b1_res["sketch"]["non_cos_mean"], b1_res["fit"]["non_cos_mean"]]
    x = np.arange(2)
    w = 0.32
    ax.bar(x - w / 2, mem_means, w, label="Batch Member", color="#d95f02")
    ax.bar(x + w / 2, non_means, w, label="Held-out Non-Member", color="#1b9e77")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Mean Cosine Similarity with Transmitted Update")
    ax.set_title("Update-Level Sample Alignment Exposure (Client 4, World X)")
    ax.legend()
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "a2_update_alignment.png"), dpi=150)
    plt.close(fig)


def _parse_exp_a_from_log(log_path):
    import re
    pat = re.compile(
        r"^\s*(COVER-clip|FedAvg-n)\s+s=(\d+)\s+c(\d+)\((\w+)\s*\):\s+"
        r"gap=([+-]?\d+\.\d+)\s+AUC_raw=(\d+\.\d+)\s+AUC_norm=(\d+\.\d+)"
    )
    rows = []
    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = pat.search(line)
            if m:
                rows.append({
                    "arm": m.group(1),
                    "seed": int(m.group(2)),
                    "cid": int(m.group(3)),
                    "domain": m.group(4),
                    "gen_gap": float(m.group(5)),
                    "auc_raw_loss": float(m.group(6)),
                    "auc_ref_norm": float(m.group(7)),
                })
    assert len(rows) == 30, f"Expected 30 MIA rows in log, got {len(rows)}"
    return rows


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp-a-log", default=None, help="Reuse completed Experiment A stdout log instead of rerunning.")
    args = ap.parse_args()

    t0 = time.time()
    torch.set_num_threads(2)
    mia = _parse_exp_a_from_log(args.exp_a_log) if args.exp_a_log else run_experiment_a()
    b1 = run_experiment_b1()
    b2 = run_experiment_b2()
    make_plots(mia, b1)

    out = {
        "config": {"world": "X", "profile": "tiny", "device": "cpu", "T_mia": 6, "seeds_mia": [100, 101, 102]},
        "elapsed_s": float(time.time() - t0),
        "experiment_a_mia": mia,
        "experiment_b1_alignment": b1,
        "experiment_b2_inversion": b2,
    }
    out_path = os.path.join(HERE, "a2_privacy_probe_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"Saved {out_path} in {out['elapsed_s']:.1f}s", flush=True)


if __name__ == "__main__":
    main()
