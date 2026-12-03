"""PROTECTED FILE (Jemin). Deployment-mode entry points (code/fl/SPEC.md section 10): the same ServerApp / ClientApp
as the simulation, run by a SuperLink and 5 SuperNodes in separate processes or containers, without Ray.

  server_app  module-level ServerApp. The run configuration comes from the Flower run config (`flwr run --run-config
              "world=X arm=COVER-clip seed=100 T=5 profile=tiny"`, defaults in flwr_app/pyproject.toml). It calls
              flower_apps.make_server_app, so there is no second copy of the protocol.
  client_app  the same object as flower_apps.client_app (partition-id comes from the SuperNode's --node-config).

Events: the server writes the stream (SPEC section 6) as JSONL to the path in $COVER_FL_EVENTS (default
/events/events.jsonl), one event per line, flushed after run_start and after every round, so a dashboard can tail it.
The file is truncated when a run starts. Clients write no events. Only the server process needs the events volume.
Other variables: COVER_FL_ROUND_TIMEOUT (seconds a round waits for a planned client's reply; a silent client is `failed`
and is not waited for again while it stays silent; restarted clients rejoin; see SPEC section 10; unset = wait forever),
COVER_FL_THREADS (torch threads per process).
"""
import json
import os

from flwr.app import Context
from flwr.serverapp import Grid, ServerApp

from . import core
from .flower_apps import client_app, make_server_app  # noqa: F401  (client_app is re-exported)

DEFAULT_EVENTS = "/events/events.jsonl"


class EventSink(list):
    """List of events that also appends each new event to a JSONL file as soon as it exists."""

    def __init__(self, path):
        super().__init__()
        self.path, self._n = path, 0
        d = os.path.dirname(os.path.abspath(path))
        os.makedirs(d, exist_ok=True)
        open(path, "w").close()

    def progress(self, events):
        with open(self.path, "a") as f:
            for e in events[self._n:]:
                f.write(json.dumps(e) + "\n")
            f.flush()
        self._n = len(events)

    def extend(self, events):
        events = list(events)
        super().extend(events)
        self.progress(events)


def cfg_from_run_config(run_config):
    """RunConfig from a Flower run config (flat key/values). eta_s / beta <= 0 mean 'resolve_hp(world, arm)'."""
    d = {k: v for k, v in dict(run_config).items() if k in core.RunConfig.__dataclass_fields__}
    for k in ("eta_s", "beta"):
        if k in d and float(d[k]) <= 0:
            del d[k]
    return core.RunConfig.from_flat(d)


server_app = ServerApp()


@server_app.main()
def main(grid: Grid, context: Context) -> None:
    cfg = cfg_from_run_config(context.run_config)
    sink = EventSink(os.environ.get("COVER_FL_EVENTS", DEFAULT_EVENTS))
    make_server_app(cfg, sink)(grid, context)
