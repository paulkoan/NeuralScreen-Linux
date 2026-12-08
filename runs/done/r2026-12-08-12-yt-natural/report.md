# run r2026-12-08-12-yt-natural

runner `d835a61211a2` · entry `minimal` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source image --input-image fixtures/youtube-1440p.png --size 2560x1440 --work-scale 1.0 --headless --frames 3 --shm --worker-log --save-before yt-before.png --save-after yt-large-after.png`

exit **0** after 6.7s

gpu before: WARN [util 24% of the 25% bar] (resident but not contending: chromium (pid 25181, 183.0 MiB); resident but not contending: Telegram (pid 24673, 192.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 237.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)); after: WARN [util 6% of the 25% bar] (resident but not contending: chromium (pid 25181, 183.0 MiB); resident but not contending: Telegram (pid 24673, 192.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 240.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB))

```
source image (fixtures/youtube-1440p.png)  capture 2560x1440  ->  work 2560x1440 (work scale 1.00, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model
version: repo ac793eb (+84 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 29.5 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 3 done, 0 skipped, 4.526s (0.66 fps headline, 16.99 fps steady), worker exit 0
timing: capture 4.2ms  send 3.9ms  recv 1442.2ms  display 3.4ms   (mean 1453.7ms/frame, 0.7 fps; median 58.9ms/frame, 17.0 fps steady)
  before -> yt-before.png
  after  -> yt-large-after.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 2560x1440, model /opt/neuralscreen/model, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (29.5 MB, NeuralScreen_2121024_55786dc6)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_2121024_34831e)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_2121024_34831em)
[main] shared memory: frames in and pixels out through /dev/shm (frame 29.5MB, pixels 14.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7397 (block70.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3305 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -8.7188..0.7407 mean -1.05839; residual mean 0.0014 -0.0016 -0.0033 (rgb, head/4), logit mean -4.2192; non-finite 0 of 14745600; first 8 0.0334 0.0340 0.0328 -4.8047 0.0280 0.0312 0.0285 -4.6172
[worker] serve frame 0: 149.4 ms (proxy 4.2 [copy 2.9, submit 1.3], network+composite 59.2, readback 78.6, reply 7.3)
[worker] serve frame 1: 45.0 ms (proxy 2.8 [copy 1.7, submit 1.1], network+composite 34.3, readback 6.0, reply 1.9)
[worker] serve frame 2: 43.9 ms (proxy 3.3 [copy 2.1, submit 1.1], network+composite 33.9, readback 4.5, reply 2.2)
[worker] serve: input stream closed after 3 frame(s), 79.41 ms mean\n

```
