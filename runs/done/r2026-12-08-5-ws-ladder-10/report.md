# run r2026-12-08-5-ws-ladder-10

runner `d835a61211a2` · entry `minimal-small` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 1.0 --headless --frames 300 --shm --worker-log`

exit **0** after 13.4s

gpu before: WARN [util 23% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 279.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)); after: BUSY [util 51% of the 25% bar] (utilization 51%; chromium (pid 25181, 215.0 MiB); Telegram (pid 24673, 90.0 MiB); signal-desktop (pid 32449, 44.0 MiB); msedge (pid 84773, 270.0 MiB); shelly-ui (pid 2130289, 40.0 MiB); immurok-gui (pid 24525, 24.0 MiB))

```
source video  capture 2560x1440  ->  work 2560x1440 (work scale 1.00, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model-small
version: repo d0f3e8e (+3686 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 29.5 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
frames: 300 done, 0 skipped, 12.092s (24.81 fps headline, 43.4 fps steady), worker exit 0
timing: capture 8.5ms  send 3.3ms  recv 27.6ms  display 0.0ms   (mean 39.4ms/frame, 25.4 fps; median 23.0ms/frame, 43.4 fps steady)
source: replayed fixtures/stream-1440p-2s.mp4 — 301 frames decoded, 6 loops
send spread: min 1.6  median 3.0  max 8.9 ms at frame 87 of 300   (a one-off at frame 87 — not the warm-up, so worth looking at)
recv spread: min 10.2  median 12.6  max 4206.8 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
capture spread: min 4.2  median 7.0  max 69.5 ms at frame 43 of 300   (a one-off at frame 43 — not the warm-up, so worth looking at)

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 2560x1440, model /opt/neuralscreen/model-small, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (29.5 MB, NeuralScreen_980050_5461177d)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_980050_ce2a07)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_980050_ce2a07m)
[main] shared memory: frames in and pixels out through /dev/shm (frame 29.5MB, pixels 14.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7671 (block30.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3419 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -14.0391..0.5762 mean -1.49363; residual mean -0.0040 -0.0286 -0.0002 (rgb, head/4), logit mean -5.8431; non-finite 0 of 14745600; first 8 0.0217 -0.0110 -0.2451 -6.3281 0.0367 0.0088 -0.2224 -6.4531
[worker] serve frame 0: 119.2 ms (proxy 5.6 [copy 3.7, submit 1.9], network+composite 39.1, readback 74.5, reply 0.0)
[worker] serve frame 1: 27.3 ms (proxy 7.4 [copy 5.1, submit 2.2], network+composite 19.9, readback 0.0, reply 0.0)
[worker] serve frame 2: 20.5 ms (proxy 5.6 [copy 3.4, submit 2.2], network+composite 14.9, readback 0.0, reply 0.0)
[worker] serve frame 29: 16.1 ms (proxy 5.9 [copy 3.8, submit 2.0], network+composite 10.2, readback 0.0, reply 0.0)
[worker] serve frame 59: 12.4 ms (proxy 3.3 [copy 2.3, submit 1.0], network+composite 9.1, readback 0.0, reply 0.0)
[worker] serve frame 89: 11.8 ms (proxy 4.0 [copy 2.5, submit 1.5], network+composite 7.8, readback 0.0, reply 0.0)
[worker] serve frame 119: 12.2 ms (proxy 3.6 [copy 2.0, submit 1.6], network+composite 8.6, readback 0.0, reply 0.0)
[worker] serve frame 149: 17.4 ms (proxy 5.6 [copy 3.6, submit 2.0], network+composite 11.9, readback 0.0, reply 0.0)
[worker] serve frame 179: 17.0 ms (proxy 8.6 [copy 6.1, submit 2.5], network+composite 8.4, readback 0.0, reply 0.0)
[worker] serve frame 209: 11.0 ms (proxy 3.2 [copy 1.6, submit 1.6], network+composite 7.7, readback 0.0, reply 0.0)
[worker] serve frame 239: 12.0 ms (proxy 3.8 [copy 2.4, submit 1.4], network+composite 8.2, readback 0.0, reply 0.0)
[worker] serve frame 269: 12.3 ms (proxy 4.1 [copy 2.7, submit 1.4], network+composite 8.2, readback 0.0, reply 0.0)
[worker] serve frame 299: 13.2 ms (proxy 4.1 [copy 2.6, submit 1.5], network+composite 9.0, readback 0.0, reply 0.0)
[worker] serve: input stream closed after 300 frame(s), 13.84 ms mean\n

```
