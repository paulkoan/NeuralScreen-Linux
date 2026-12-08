# run r2026-12-08-13-yt-natural-small

runner `d835a61211a2` · entry `minimal-small` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source image --input-image fixtures/youtube-1440p.png --size 2560x1440 --work-scale 1.0 --headless --frames 3 --shm --worker-log --save-before yt-before.png --save-after yt-small-after.png`

exit **0** after 7.1s

gpu before: WARN [util 18% of the 25% bar] (resident but not contending: chromium (pid 25181, 183.0 MiB); resident but not contending: Telegram (pid 24673, 192.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 233.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)) after waiting 15s; after: WARN [util 7% of the 25% bar] (resident but not contending: chromium (pid 25181, 183.0 MiB); resident but not contending: Telegram (pid 24673, 192.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 233.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB))

```
source image (fixtures/youtube-1440p.png)  capture 2560x1440  ->  work 2560x1440 (work scale 1.00, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model-small
version: repo ac793eb (+3782 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 29.5 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 3 done, 0 skipped, 4.346s (0.69 fps headline, 19.26 fps steady), worker exit 0
timing: capture 4.0ms  send 3.6ms  recv 1382.9ms  display 3.3ms   (mean 1393.8ms/frame, 0.7 fps; median 51.9ms/frame, 19.3 fps steady)
  before -> yt-before.png
  after  -> yt-small-after.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 2560x1440, model /opt/neuralscreen/model-small, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (29.5 MB, NeuralScreen_2128365_ced7b937)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_2128365_74d3ab)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_2128365_74d3abm)
[main] shared memory: frames in and pixels out through /dev/shm (frame 29.5MB, pixels 14.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7671 (block30.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3260 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -13.7812..2.4688 mean -0.62136; residual mean -0.0039 -0.0067 -0.0093 (rgb, head/4), logit mean -2.4057; non-finite 0 of 14745600; first 8 0.0006 -0.0039 -0.0233 -0.7676 -0.0042 0.0004 -0.0207 -0.8159
[worker] serve frame 0: 137.7 ms (proxy 6.2 [copy 4.2, submit 2.1], network+composite 44.9, readback 80.3, reply 6.3)
[worker] serve frame 1: 35.3 ms (proxy 4.2 [copy 2.5, submit 1.7], network+composite 22.2, readback 5.8, reply 3.1)
[worker] serve frame 2: 28.6 ms (proxy 3.4 [copy 2.3, submit 1.1], network+composite 19.8, readback 3.9, reply 1.5)
[worker] serve: input stream closed after 3 frame(s), 67.18 ms mean\n

```
