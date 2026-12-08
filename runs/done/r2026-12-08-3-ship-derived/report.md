# run r2026-12-08-3-ship-derived

runner `d835a61211a2` · entry `minimal-small` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.75 --headless --frames 300 --shm --worker-log --save-after small-ship-derived-after.png`

exit **0** after 16.2s

gpu before: WARN [util 13% of the 25% bar] (resident but not contending: chromium (pid 25181, 220.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 218.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)); after: WARN [util 4% of the 25% bar] (resident but not contending: chromium (pid 25181, 220.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 218.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB))

```
source video  capture 2560x1440  ->  work 1920x1080 (work scale 0.75, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model-small
version: repo 923de60 (+80 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 23.0 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 300 done, 0 skipped, 13.88s (21.61 fps headline, 31.88 fps steady), worker exit 0
timing: capture 6.1ms  send 2.3ms  recv 34.3ms  display 2.9ms   (mean 45.6ms/frame, 21.9 fps; median 31.4ms/frame, 31.9 fps steady)
recv split (means): copy 1.9ms (min 1.7, max 4.1) + waiting 32.4ms   <- the copy is ours; the wait is the worker and the handoff
source: replayed fixtures/stream-1440p-2s.mp4 — 301 frames decoded, 6 loops
send spread: min 1.5  median 2.3  max 6.9 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
recv spread: min 19.3  median 20.8  max 3859.5 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
capture spread: min 3.8  median 5.1  max 39.7 ms at frame 263 of 300   (a one-off at frame 263 — not the warm-up, so worth looking at)
  after  -> small-ship-derived-after.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 1920x1080, model /opt/neuralscreen/model-small, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: work scale: the client's frame is 2560x1440 and the network runs at 1920x1080, so the colour is resized down on the way in and the published image back up (one bilinear dispatch each way)
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (23.0 MB, NeuralScreen_89560_8beeb007)
[main] shared memory: frames in and pixels out through /dev/shm (frame 23.0MB, pixels 14.7MB)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_89560_d62cf7)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_89560_d62cf7m)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7671 (block30.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3091 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -14.1719..0.6011 mean -1.53168; residual mean -0.0047 -0.0306 -0.0016 (rgb, head/4), logit mean -5.9793; non-finite 0 of 8294400; first 8 0.0710 0.0906 -0.2217 -3.4668 0.0382 0.0344 -0.1949 -3.6562
[worker] serve frame 0: 128.2 ms (proxy 4.7 [copy 2.2, submit 2.5], network+composite 67.1, readback 50.6, reply 5.7)
[worker] serve frame 1: 58.4 ms (proxy 5.0 [copy 2.1, submit 2.9], network+composite 44.6, readback 7.0, reply 1.7)
[worker] serve frame 2: 54.0 ms (proxy 4.8 [copy 2.3, submit 2.5], network+composite 42.0, readback 5.2, reply 1.9)
[worker] serve frame 29: 18.5 ms (proxy 3.7 [copy 1.9, submit 1.8], network+composite 9.0, readback 3.8, reply 2.0)
[worker] serve frame 59: 18.7 ms (proxy 3.0 [copy 1.8, submit 1.3], network+composite 9.2, readback 4.7, reply 1.7)
[worker] serve frame 89: 18.5 ms (proxy 3.2 [copy 2.0, submit 1.2], network+composite 9.3, readback 4.3, reply 1.7)
[worker] serve frame 119: 20.9 ms (proxy 3.6 [copy 1.8, submit 1.8], network+composite 9.2, readback 5.1, reply 3.1)
[worker] serve frame 149: 18.7 ms (proxy 3.0 [copy 1.7, submit 1.3], network+composite 9.1, readback 4.7, reply 1.9)
[worker] serve frame 179: 18.5 ms (proxy 3.5 [copy 2.2, submit 1.3], network+composite 9.1, readback 3.9, reply 2.1)
[worker] serve frame 209: 19.2 ms (proxy 3.2 [copy 1.9, submit 1.3], network+composite 9.0, readback 4.8, reply 2.1)
[worker] serve frame 239: 18.5 ms (proxy 3.5 [copy 2.0, submit 1.6], network+composite 9.2, readback 3.8, reply 1.8)
[worker] serve frame 269: 19.8 ms (proxy 3.7 [copy 2.2, submit 1.5], network+composite 9.0, readback 4.8, reply 2.3)
[worker] serve frame 299: 18.1 ms (proxy 3.4 [copy 2.1, submit 1.3], network+composite 9.0, readback 3.9, reply 1.8)
[worker] serve: input stream closed after 300 frame(s), 19.75 ms mean\n

```
