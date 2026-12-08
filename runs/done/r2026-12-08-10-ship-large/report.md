# run r2026-12-08-10-ship-large

runner `d835a61211a2` · entry `minimal` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.75 --headless --frames 300 --shm --worker-log --publish-work --save-after large-ship-after.png`

exit **0** after 20.0s

gpu before: WARN [util 12% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 333.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)); after: WARN [util 11% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 333.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB))

```
source video  capture 2560x1440  ->  work 1920x1080 (work scale 0.75, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model
version: repo 04a9c16 (+82 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 23.0 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 300 done, 0 skipped, 18.413s (16.29 fps headline, 23.32 fps steady), worker exit 0
timing: capture 10.7ms  send 4.2ms  recv 42.8ms  display 2.8ms   (mean 60.4ms/frame, 16.6 fps; median 42.9ms/frame, 23.3 fps steady)
recv split (means): copy 2.2ms (min 0.7, max 8.1) + waiting 40.6ms   <- the copy is ours; the wait is the worker and the handoff
source: replayed fixtures/stream-1440p-2s.mp4 — 301 frames decoded, 6 loops
send spread: min 1.9  median 3.7  max 11.5 ms at frame 286 of 300   (a one-off at frame 286 — not the warm-up, so worth looking at)
recv spread: min 18.8  median 25.9  max 4536.3 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
capture spread: min 4.2  median 9.2  max 58.1 ms at frame 263 of 300   (a one-off at frame 263 — not the warm-up, so worth looking at)
  after  -> large-ship-after.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 1920x1080, model /opt/neuralscreen/model, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: work scale: the client's frame is 2560x1440 and the network runs at 1920x1080, so the colour is resized down on the way in and the published image back up (one bilinear dispatch each way)
[worker] serve: publish work (DLSS5VK_PUBLISH_WORK): the image is published at 1920x1080 and the client's present does the upscale to 2560x1440
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (23.0 MB, NeuralScreen_1791521_9397f676)
[worker] serve: the pixel channel is 1920x1080 and this run publishes 2560x1440 frames
[worker] serve: pixel channel open (1920x1080, 8.3 MB, NeuralScreenOut_1791521_1d8cc4)
[worker] serve: mid-frame channel open (8.3 MB, NeuralScreenOut_1791521_1d8cc4m)
[main] shared memory: frames in and pixels out through /dev/shm (frame 23.0MB, pixels 8.3MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7397 (block70.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3508 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -9.6562..2.1641 mean -0.78992; residual mean 0.1679 -0.0240 0.1834 (rgb, head/4), logit mean -4.4690; non-finite 0 of 8294400; first 8 0.6870 0.5190 -0.5425 -2.6152 0.6343 0.4888 -0.5278 -2.7832
[worker] serve frame 0: 106.6 ms (proxy 4.9 [copy 3.4, submit 1.5], network+composite 39.3, readback 56.2, reply 6.2)
[worker] serve frame 1: 20.5 ms (proxy 5.1 [copy 3.6, submit 1.6], network+composite 9.9, readback 4.0, reply 1.5)
[worker] serve frame 2: 23.0 ms (proxy 6.0 [copy 3.6, submit 2.3], network+composite 9.9, readback 4.5, reply 2.7)
[worker] serve frame 29: 21.2 ms (proxy 3.0 [copy 2.0, submit 1.0], network+composite 11.4, readback 4.1, reply 2.6)
[worker] serve frame 59: 29.0 ms (proxy 5.7 [copy 3.5, submit 2.2], network+composite 9.6, readback 8.6, reply 5.1)
[worker] serve frame 89: 24.1 ms (proxy 7.4 [copy 4.4, submit 3.0], network+composite 9.4, readback 5.3, reply 2.0)
[worker] serve frame 119: 18.4 ms (proxy 5.0 [copy 2.6, submit 2.4], network+composite 9.8, readback 2.8, reply 0.9)
[worker] serve frame 149: 23.9 ms (proxy 6.1 [copy 3.4, submit 2.7], network+composite 10.6, readback 4.4, reply 2.8)
[worker] serve frame 179: 36.1 ms (proxy 10.6 [copy 7.7, submit 3.0], network+composite 11.7, readback 10.8, reply 3.0)
[worker] serve frame 209: 24.1 ms (proxy 7.9 [copy 4.1, submit 3.8], network+composite 11.5, readback 3.6, reply 1.1)
[worker] serve frame 239: 26.0 ms (proxy 5.8 [copy 3.7, submit 2.2], network+composite 11.5, readback 6.2, reply 2.5)
[worker] serve frame 269: 27.0 ms (proxy 8.6 [copy 6.1, submit 2.5], network+composite 12.0, readback 4.4, reply 2.1)
[worker] serve frame 299: 32.6 ms (proxy 7.8 [copy 4.9, submit 3.0], network+composite 16.6, readback 5.6, reply 2.6)
[worker] serve: input stream closed after 300 frame(s), 25.39 ms mean\n

```
