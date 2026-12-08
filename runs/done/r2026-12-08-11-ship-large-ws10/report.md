# run r2026-12-08-11-ship-large-ws10

runner `d835a61211a2` · entry `minimal` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 1.0 --headless --frames 30 --shm --worker-log --publish-work --save-after large-ship-ws10.png`

exit **0** after 8.5s

gpu before: WARN [util 6% of the 25% bar] (resident but not contending: chromium (pid 25181, 183.0 MiB); resident but not contending: Telegram (pid 24673, 192.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 199.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)) after waiting 30s; after: WARN [util 10% of the 25% bar] (resident but not contending: chromium (pid 25181, 183.0 MiB); resident but not contending: Telegram (pid 24673, 192.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 195.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB))

```
source video  capture 2560x1440  ->  work 2560x1440 (work scale 1.00, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model
version: repo e6cb59f (+83 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 29.5 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 30 done, 0 skipped, 6.06s (4.95 fps headline, 21.65 fps steady), worker exit 0
timing: capture 8.2ms  send 3.2ms  recv 180.9ms  display 4.0ms   (mean 196.4ms/frame, 5.1 fps; median 46.2ms/frame, 21.7 fps steady)
recv split (means): copy 2.5ms (min 1.7, max 6.4) + waiting 178.5ms   <- the copy is ours; the wait is the worker and the handoff
source: replayed fixtures/stream-1440p-2s.mp4 — 31 frames decoded, 0 loops
send spread: min 1.7  median 3.1  max 6.6 ms at frame 0 of 30   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
recv spread: min 26.5  median 31.5  max 4399.0 ms at frame 0 of 30   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
  after  -> large-ship-ws10.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 2560x1440, model /opt/neuralscreen/model, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (29.5 MB, NeuralScreen_2055940_69bf2249)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_2055940_641197)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_2055940_641197m)
[main] shared memory: frames in and pixels out through /dev/shm (frame 29.5MB, pixels 14.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7397 (block70.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3451 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -10.5703..2.1426 mean -0.54321; residual mean 0.1111 0.0057 0.1539 (rgb, head/4), logit mean -3.2555; non-finite 0 of 14745600; first 8 0.4094 0.6533 -0.3296 -0.3892 0.4255 0.6670 -0.3159 -0.2235
[worker] serve frame 0: 155.2 ms (proxy 3.5 [copy 2.4, submit 1.1], network+composite 59.4, readback 84.6, reply 7.7)
[worker] serve frame 1: 50.6 ms (proxy 4.7 [copy 2.5, submit 2.2], network+composite 36.2, readback 7.6, reply 2.1)
[worker] serve frame 2: 47.7 ms (proxy 3.5 [copy 1.8, submit 1.7], network+composite 37.0, readback 4.8, reply 2.5)
[worker] serve frame 29: 27.1 ms (proxy 3.5 [copy 2.3, submit 1.2], network+composite 14.9, readback 5.1, reply 3.6)
[worker] serve: input stream closed after 30 frame(s), 36.73 ms mean\n

```
