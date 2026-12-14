# run r2026-12-14-dmabuf-probe

runner `d835a61211a2` · entry `minimal` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --probe-formats`

exit **0** after 55.5s

gpu before: WARN [util 6% of the 25% bar] (resident but not contending: Telegram (pid 11788, 60.0 MiB)); after: BUSY [util 33% of the 25% bar] (utilization 33%; Telegram (pid 11788, 60.0 MiB))

```
static: pipewiresrc does not name DMABuf (no video caps line found)
  CreateSession
  session /org/freedesktop/portal/desktop/session/1_1885875/nsl_port
  SelectSources
  Start  (the compositor will ask you to choose a screen)
  stream node=33 serial=1119 2560x1440
  OpenPipeWireRemote
live: unfiltered stream negotiated system memory only
live: forcing DMABuf failed - this session cannot hand over GPU buffers
verdict: no DMABuf from this session. The capture is CPU bytes by construction, so the copy exists for a reason and removing it needs the capture chain changed, not the worker.

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.

```
