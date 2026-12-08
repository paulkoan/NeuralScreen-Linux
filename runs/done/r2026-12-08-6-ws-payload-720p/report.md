# run r2026-12-08-6-ws-payload-720p

runner `d835a61211a2` · entry `minimal-small` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source video --input-video fixtures/stream-1440p-2s.mp4 --size 1280x720 --work-scale 1.0 --headless --frames 300 --shm --worker-log`

exit **0** after 9.4s

gpu before: WARN [util 15% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 278.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)) after waiting 30s; after: BUSY [util 37% of the 25% bar] (utilization 37%; chromium (pid 25181, 215.0 MiB); Telegram (pid 24673, 90.0 MiB); signal-desktop (pid 32449, 44.0 MiB); msedge (pid 84773, 278.0 MiB); shelly-ui (pid 2130289, 40.0 MiB); immurok-gui (pid 24525, 24.0 MiB))

```
source video  capture 1280x720  ->  work 1280x720 (work scale 1.00, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model-small
version: repo 4cd1e7e (+81 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 7.4 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
frames: 300 done, 0 skipped, 8.695s (34.5 fps headline, 73.87 fps steady), worker exit 0
timing: capture 6.9ms  send 1.1ms  recv 20.3ms  display 0.0ms   (mean 28.3ms/frame, 35.3 fps; median 13.5ms/frame, 73.9 fps steady)
source: replayed fixtures/stream-1440p-2s.mp4 — 301 frames decoded, 6 loops
send spread: min 0.6  median 1.1  max 3.7 ms at frame 87 of 300   (a one-off at frame 87 — not the warm-up, so worth looking at)
recv spread: min 5.1  median 6.3  max 4060.4 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
capture spread: min 4.7  median 6.0  max 52.7 ms at frame 263 of 300   (a one-off at frame 263 — not the warm-up, so worth looking at)

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 1280x720, model /opt/neuralscreen/model-small, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (7.4 MB, NeuralScreen_1045816_c2b28460)
[worker] serve: pixel channel open (1280x720, 3.7 MB, NeuralScreenOut_1045816_87c8c3)
[worker] serve: mid-frame channel open (3.7 MB, NeuralScreenOut_1045816_87c8c3m)
[main] shared memory: frames in and pixels out through /dev/shm (frame 7.4MB, pixels 3.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7671 (block30.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3303 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -14.5781..0.5635 mean -1.54520; residual mean -0.0068 -0.0310 -0.0061 (rgb, head/4), logit mean -6.0051; non-finite 0 of 3686400; first 8 0.0226 0.0020 -0.1902 -2.3047 0.0121 -0.0029 -0.1746 -2.3281
[worker] serve frame 0: 50.7 ms (proxy 1.3 [copy 0.8, submit 0.5], network+composite 27.2, readback 22.2, reply 0.0)
[worker] serve frame 1: 5.6 ms (proxy 1.9 [copy 1.0, submit 0.9], network+composite 3.6, readback 0.0, reply 0.0)
[worker] serve frame 2: 6.1 ms (proxy 2.3 [copy 1.1, submit 1.2], network+composite 3.7, readback 0.0, reply 0.0)
[worker] serve frame 29: 9.1 ms (proxy 3.2 [copy 1.9, submit 1.3], network+composite 5.8, readback 0.0, reply 0.0)
[worker] serve frame 59: 6.5 ms (proxy 1.4 [copy 0.7, submit 0.8], network+composite 5.0, readback 0.0, reply 0.0)
[worker] serve frame 89: 6.5 ms (proxy 1.4 [copy 0.7, submit 0.7], network+composite 5.0, readback 0.0, reply 0.0)
[worker] serve frame 119: 5.9 ms (proxy 1.4 [copy 0.7, submit 0.7], network+composite 4.5, readback 0.0, reply 0.0)
[worker] serve frame 149: 5.8 ms (proxy 1.2 [copy 0.5, submit 0.7], network+composite 4.6, readback 0.0, reply 0.0)
[worker] serve frame 179: 6.3 ms (proxy 2.2 [copy 1.6, submit 0.6], network+composite 4.1, readback 0.0, reply 0.0)
[worker] serve frame 209: 7.0 ms (proxy 2.0 [copy 0.9, submit 1.1], network+composite 5.1, readback 0.0, reply 0.0)
[worker] serve frame 239: 6.1 ms (proxy 1.7 [copy 0.7, submit 1.0], network+composite 4.4, readback 0.0, reply 0.0)
[worker] serve frame 269: 6.0 ms (proxy 1.1 [copy 0.5, submit 0.6], network+composite 4.8, readback 0.0, reply 0.0)
[worker] serve frame 299: 7.1 ms (proxy 1.9 [copy 0.9, submit 0.9], network+composite 5.2, readback 0.0, reply 0.0)
[worker] serve: input stream closed after 300 frame(s), 6.83 ms mean\n

```
