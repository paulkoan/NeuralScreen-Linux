# run r2026-12-08-8-cg-face

runner `d835a61211a2` · entry `minimal-small` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source image --input-image fixtures/cg-face-1440p.png --size 2560x1440 --work-scale 1.0 --headless --frames 3 --shm --worker-log --save-before before.png --save-after after.png`

exit **0** after 8.4s

gpu before: WARN [util 21% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 296.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)) after waiting 15s; after: BUSY [util 35% of the 25% bar] (utilization 35%; chromium (pid 25181, 215.0 MiB); Telegram (pid 24673, 90.0 MiB); signal-desktop (pid 32449, 44.0 MiB); msedge (pid 84773, 300.0 MiB); shelly-ui (pid 2130289, 40.0 MiB); immurok-gui (pid 24525, 24.0 MiB))

```
source image (fixtures/cg-face-1440p.png)  capture 2560x1440  ->  work 2560x1440 (work scale 1.00, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model-small
version: repo c0d6d35 (+81 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 29.5 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 3 done, 0 skipped, 4.581s (0.65 fps headline, 16.18 fps steady), worker exit 0
timing: capture 5.8ms  send 5.3ms  recv 1438.6ms  display 5.4ms   (mean 1455.1ms/frame, 0.7 fps; median 61.8ms/frame, 16.2 fps steady)
  before -> before.png
  after  -> after.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 2560x1440, model /opt/neuralscreen/model-small, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (29.5 MB, NeuralScreen_1496961_93308e1b)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_1496961_5ab5e5)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_1496961_5ab5e5m)
[main] shared memory: frames in and pixels out through /dev/shm (frame 29.5MB, pixels 14.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7671 (block30.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3314 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -10.4453..0.3206 mean -1.08677; residual mean 0.0022 -0.0076 -0.0073 (rgb, head/4), logit mean -4.2964; non-finite 0 of 14745600; first 8 -0.0291 -0.0952 -0.1422 -4.5312 -0.0261 -0.0906 -0.1354 -4.5117
[worker] serve frame 0: 176.5 ms (proxy 7.5 [copy 5.5, submit 2.0], network+composite 47.8, readback 112.6, reply 8.6)
[worker] serve frame 1: 39.3 ms (proxy 5.8 [copy 4.2, submit 1.6], network+composite 22.9, readback 7.8, reply 2.7)
[worker] serve frame 2: 35.3 ms (proxy 3.8 [copy 2.2, submit 1.5], network+composite 22.5, readback 5.9, reply 3.1)
[worker] serve: input stream closed after 3 frame(s), 83.70 ms mean\n

```
