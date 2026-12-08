# run r2026-12-08-4-ws-ladder-05

runner `d835a61211a2` · entry `minimal-small` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.5 --headless --frames 300 --shm --worker-log`

exit **0** after 12.2s

gpu before: WARN [util 12% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 280.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)); after: BUSY [util 41% of the 25% bar] (utilization 41%; chromium (pid 25181, 215.0 MiB); Telegram (pid 24673, 90.0 MiB); signal-desktop (pid 32449, 44.0 MiB); msedge (pid 84773, 280.0 MiB); shelly-ui (pid 2130289, 40.0 MiB); immurok-gui (pid 24525, 24.0 MiB))

```
source video  capture 2560x1440  ->  work 1280x720 (work scale 0.50, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model-small
version: repo d0f3e8e (+81 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 18.4 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
frames: 300 done, 0 skipped, 11.5s (26.09 fps headline, 43.62 fps steady), worker exit 0
timing: capture 9.2ms  send 3.3ms  recv 25.1ms  display 0.0ms   (mean 37.6ms/frame, 26.6 fps; median 22.9ms/frame, 43.6 fps steady)
source: replayed fixtures/stream-1440p-2s.mp4 — 301 frames decoded, 6 loops
send spread: min 1.9  median 3.2  max 8.7 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
recv spread: min 8.9  median 11.3  max 4009.3 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
capture spread: min 4.7  median 7.7  max 59.5 ms at frame 87 of 300   (a one-off at frame 87 — not the warm-up, so worth looking at)

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 1280x720, model /opt/neuralscreen/model-small, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: work scale: the client's frame is 2560x1440 and the network runs at 1280x720, so the colour is resized down on the way in and the published image back up (one bilinear dispatch each way)
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (18.4 MB, NeuralScreen_974201_51f2020e)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_974201_d225b6)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_974201_d225b6m)
[main] shared memory: frames in and pixels out through /dev/shm (frame 18.4MB, pixels 14.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7671 (block30.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3259 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -14.5781..0.5703 mean -1.55466; residual mean -0.0072 -0.0313 -0.0063 (rgb, head/4), logit mean -6.0395; non-finite 0 of 3686400; first 8 0.0152 -0.0058 -0.1831 -4.2344 0.0078 -0.0031 -0.1340 -4.3281
[worker] serve frame 0: 64.2 ms (proxy 4.9 [copy 3.2, submit 1.7], network+composite 39.5, readback 19.8, reply 0.0)
[worker] serve frame 1: 15.5 ms (proxy 4.7 [copy 2.6, submit 2.1], network+composite 10.8, readback 0.0, reply 0.0)
[worker] serve frame 2: 15.9 ms (proxy 4.5 [copy 2.7, submit 1.8], network+composite 11.5, readback 0.0, reply 0.0)
[worker] serve frame 29: 9.7 ms (proxy 2.9 [copy 1.9, submit 1.0], network+composite 6.8, readback 0.0, reply 0.0)
[worker] serve frame 59: 11.5 ms (proxy 4.4 [copy 3.0, submit 1.4], network+composite 7.1, readback 0.0, reply 0.0)
[worker] serve frame 89: 12.3 ms (proxy 5.2 [copy 3.1, submit 2.2], network+composite 7.1, readback 0.0, reply 0.0)
[worker] serve frame 119: 11.1 ms (proxy 5.1 [copy 2.8, submit 2.3], network+composite 6.0, readback 0.0, reply 0.0)
[worker] serve frame 149: 12.6 ms (proxy 5.7 [copy 3.3, submit 2.5], network+composite 6.9, readback 0.0, reply 0.0)
[worker] serve frame 179: 9.5 ms (proxy 3.3 [copy 2.2, submit 1.1], network+composite 6.1, readback 0.0, reply 0.0)
[worker] serve frame 209: 11.1 ms (proxy 4.6 [copy 3.2, submit 1.4], network+composite 6.6, readback 0.0, reply 0.0)
[worker] serve frame 239: 13.4 ms (proxy 5.1 [copy 2.6, submit 2.5], network+composite 8.3, readback 0.0, reply 0.0)
[worker] serve frame 269: 11.7 ms (proxy 5.1 [copy 3.0, submit 2.1], network+composite 6.6, readback 0.0, reply 0.0)
[worker] serve frame 299: 10.9 ms (proxy 4.6 [copy 3.4, submit 1.2], network+composite 6.3, readback 0.0, reply 0.0)
[worker] serve: input stream closed after 300 frame(s), 11.83 ms mean\n

```
