"""Server step (eta_s, beta) per (world, arm) for the Compose runs. Standard library only: no torch, no cover_fl.

core.TUNED_HP covers only worlds X, H and S1, so a Compose run of Q, QX or L (or of COVER-rtr2-r0-clip anywhere)
raised KeyError in ServerLogic before run_start. This table gives every pair the finals can run, from the
preregistrations:
  COVER*        (1.0, 0.5) in every world               prereg_lm9.md:71, prereg_lm10.md:45, test_m1_core.py:143
  FedNova-clip  X, QX (0.3, 0.5); H, S1, Q, L (1.0, 0.5)  core.TUNED_HP, prereg_lm9.md:72, prereg_lm10.md:46-47
  FedAvg-n      no server step at all: hp() returns None and the caller passes nothing.
Labelled "LM9/LM10 preregistered server step, untuned in Q/QX/L". After the finals it moves into core (plan 9, H2).
"""
WORLDS = ("X", "H", "S1", "Q", "QX", "L")
COVER_ARMS = ("COVER-clip", "COVER-rtr2-r0-clip")

HP = {(w, a): (1.0, 0.5) for w in WORLDS for a in COVER_ARMS}
HP.update({(w, "FedNova-clip"): (0.3, 0.5) if w in ("X", "QX") else (1.0, 0.5) for w in WORLDS})


def hp(world, arm):
    """(eta_s, beta) for this pair; None for FedAvg-n (never pass a server step to it); KeyError for anything else."""
    if arm == "FedAvg-n":
        return None
    try:
        return HP[(world, arm)]
    except KeyError:
        raise KeyError(f"no server step for world={world!r} arm={arm!r}; add it to code/fl/docker/arm_hp.py") from None


def run_config(world, arm):
    """The ` eta_s=.. beta=..` suffix for `flwr run --run-config`, or "" for FedAvg-n."""
    h = hp(world, arm)
    if h is None:
        return ""
    eta_s, beta = h
    if not (eta_s > 0 and beta > 0):          # deploy.cfg_from_run_config drops values <= 0 and falls back to TUNED_HP
        raise ValueError(f"server step for {world}/{arm} must be > 0, got {h}")
    return f" eta_s={eta_s} beta={beta}"
