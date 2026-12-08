# run r2026-12-08-8-pub-shm-1440p

runner `d835a61211a2` · entry `minimal-small` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.75 --headless --frames 300 --shm --worker-log --publish-work --save-after small-pub-work-1440p.png`

exit **0** after 18.2s

gpu before: WARN [util 14% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 295.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)); after: WARN [util 6% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 300.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB))

```
source video  capture 2560x1440  ->  work 1920x1080 (work scale 0.75, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model-small
version: repo 2b78245 (+81 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 23.0 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 300 done, 0 skipped, 16.488s (18.2 fps headline, 27.31 fps steady), worker exit 0
timing: capture 8.9ms  send 3.9ms  recv 39.2ms  display 2.2ms   (mean 54.3ms/frame, 18.4 fps; median 36.6ms/frame, 27.3 fps steady)
recv split (means): copy 1.9ms (min 0.7, max 6.4) + waiting 37.3ms   <- the copy is ours; the wait is the worker and the handoff
source: replayed fixtures/stream-1440p-2s.mp4 — 301 frames decoded, 6 loops
send spread: min 2.2  median 3.7  max 18.2 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
recv spread: min 17.2  median 22.7  max 4628.5 ms at frame 0 of 300   (one-off at frame 0 — sent before the worker's first reply lands, so the warm-up, not a per-frame cost)
capture spread: min 4.7  median 7.7  max 50.3 ms at frame 131 of 300   (a one-off at frame 131 — not the warm-up, so worth looking at)
  after  -> small-pub-work-1440p.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 1920x1080, model /opt/neuralscreen/model-small, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: work scale: the client's frame is 2560x1440 and the network runs at 1920x1080, so the colour is resized down on the way in and the published image back up (one bilinear dispatch each way)
[worker] serve: publish work (DLSS5VK_PUBLISH_WORK): the image is published at 1920x1080 and the client's present does the upscale to 2560x1440
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (23.0 MB, NeuralScreen_1552640_ad5cb027)
[worker] serve: the pixel channel is 1920x1080 and this run publishes 2560x1440 frames
[main] shared memory: frames in and pixels out through /dev/shm (frame 23.0MB, pixels 8.3MB)
[worker] serve: pixel channel open (1920x1080, 8.3 MB, NeuralScreenOut_1552640_d8981d)
[worker] serve: mid-frame channel open (8.3 MB, NeuralScreenOut_1552640_d8981dm)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7671 (block30.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3588 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -14.1719..0.6011 mean -1.53168; residual mean -0.0047 -0.0306 -0.0016 (rgb, head/4), logit mean -5.9793; non-finite 0 of 8294400; first 8 0.0710 0.0906 -0.2217 -3.4668 0.0382 0.0344 -0.1949 -3.6562
[worker] serve frame 0: 110.8 ms (proxy 6.7 [copy 5.5, submit 1.2], network+composite 43.9, readback 55.9, reply 4.3)
[worker] serve frame 1: 26.5 ms (proxy 4.5 [copy 2.5, submit 2.0], network+composite 15.0, readback 5.3, reply 1.7)
[worker] serve frame 2: 29.2 ms (proxy 5.8 [copy 3.6, submit 2.2], network+composite 14.6, readback 5.5, reply 3.3)
[worker] serve frame 29: 22.9 ms (proxy 4.3 [copy 3.1, submit 1.2], network+composite 11.4, readback 4.8, reply 2.4)
[worker] serve frame 59: 19.6 ms (proxy 4.1 [copy 2.7, submit 1.4], network+composite 10.4, readback 4.3, reply 0.9)
[worker] serve frame 89: 21.9 ms (proxy 5.5 [copy 3.6, submit 1.9], network+composite 9.7, readback 4.6, reply 2.1)
[worker] serve frame 119: 24.0 ms (proxy 6.2 [copy 4.0, submit 2.2], network+composite 9.8, readback 5.6, reply 2.5)
[worker] serve frame 149: 20.9 ms (proxy 7.0 [copy 4.2, submit 2.8], network+composite 9.6, readback 3.5, reply 0.8)
[worker] serve frame 179: 19.9 ms (proxy 4.9 [copy 3.2, submit 1.7], network+composite 8.4, readback 4.2, reply 2.4)
[worker] serve frame 209: 16.0 ms (proxy 3.3 [copy 2.1, submit 1.2], network+composite 8.2, readback 3.4, reply 1.1)
[worker] serve frame 239: 17.9 ms (proxy 4.8 [copy 2.7, submit 2.0], network+composite 8.6, readback 3.7, reply 0.9)
[worker] serve frame 269: 18.8 ms (proxy 4.8 [copy 2.7, submit 2.1], network+composite 10.1, readback 2.9, reply 0.9)
[worker] serve frame 299: 18.3 ms (proxy 4.1 [copy 2.6, submit 1.6], network+composite 9.5, readback 3.6, reply 1.1)
[worker] serve: input stream closed after 300 frame(s), 22.02 ms mean\n

```
