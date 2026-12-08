# run r2026-12-08-7-nr-side-by-side

runner `d835a61211a2` · entry `minimal-small` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source image --input-image fixtures/youtube-1440p.png --size 2560x1440 --work-scale 1.0 --headless --frames 3 --shm --worker-log --save-before before.png --save-after after.png`

exit **0** after 7.4s

gpu before: WARN [util 22% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 286.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)) after waiting 15s; after: WARN [util 6% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 288.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB))

```
source image (fixtures/youtube-1440p.png)  capture 2560x1440  ->  work 2560x1440 (work scale 1.00, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model-small
version: repo 574c643 (+81 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 29.5 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 3 done, 0 skipped, 4.7s (0.64 fps headline, 18.27 fps steady), worker exit 0
timing: capture 5.1ms  send 5.0ms  recv 1481.1ms  display 3.7ms   (mean 1494.9ms/frame, 0.7 fps; median 54.7ms/frame, 18.3 fps steady)
  before -> before.png
  after  -> after.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 2560x1440, model /opt/neuralscreen/model-small, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (29.5 MB, NeuralScreen_1430951_0a783469)
[main] shared memory: frames in and pixels out through /dev/shm (frame 29.5MB, pixels 14.7MB)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_1430951_1fc023)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_1430951_1fc023m)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7671 (block30.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3459 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -13.7812..2.4688 mean -0.62136; residual mean -0.0039 -0.0067 -0.0093 (rgb, head/4), logit mean -2.4057; non-finite 0 of 14745600; first 8 0.0006 -0.0039 -0.0233 -0.7676 -0.0042 0.0004 -0.0207 -0.8159
[worker] serve frame 0: 156.0 ms (proxy 5.4 [copy 3.7, submit 1.7], network+composite 51.5, readback 91.4, reply 7.7)
[worker] serve frame 1: 36.8 ms (proxy 5.4 [copy 3.5, submit 1.9], network+composite 23.3, readback 5.9, reply 2.2)
[worker] serve frame 2: 36.1 ms (proxy 4.5 [copy 2.5, submit 2.0], network+composite 24.5, readback 4.9, reply 2.2)
[worker] serve: input stream closed after 3 frame(s), 76.30 ms mean\n

```
