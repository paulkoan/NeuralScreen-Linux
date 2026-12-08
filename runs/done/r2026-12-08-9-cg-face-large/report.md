# run r2026-12-08-9-cg-face-large

runner `d835a61211a2` · entry `minimal` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source image --input-image fixtures/cg-face-1440p.png --size 2560x1440 --work-scale 1.0 --headless --frames 3 --shm --worker-log --save-before before.png --save-after after.png`

exit **0** after 9.3s

gpu before: WARN [util 22% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 295.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)); after: WARN [util 16% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 295.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB))

```
source image (fixtures/cg-face-1440p.png)  capture 2560x1440  ->  work 2560x1440 (work scale 1.00, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model
version: repo 999e07b (+81 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 29.5 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 3 done, 0 skipped, 5.577s (0.54 fps headline, 19.9 fps steady), worker exit 0
timing: capture 6.0ms  send 4.7ms  recv 1771.9ms  display 4.6ms   (mean 1787.2ms/frame, 0.6 fps; median 50.3ms/frame, 19.9 fps steady)
  before -> before.png
  after  -> after.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 2560x1440, model /opt/neuralscreen/model, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (29.5 MB, NeuralScreen_1516800_74e50fd7)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_1516800_657b02)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_1516800_657b02m)
[main] shared memory: frames in and pixels out through /dev/shm (frame 29.5MB, pixels 14.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7397 (block70.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3709 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -9.0234..0.7554 mean -1.22983; residual mean 0.0044 0.0021 -0.0040 (rgb, head/4), logit mean -4.9290; non-finite 0 of 14745600; first 8 0.0300 0.0681 0.0337 -5.5195 0.0242 0.0648 0.0283 -4.9102
[worker] serve frame 0: 257.6 ms (proxy 5.5 [copy 3.0, submit 2.5], network+composite 158.0, readback 87.8, reply 6.3)
[worker] serve frame 1: 30.6 ms (proxy 4.0 [copy 2.5, submit 1.4], network+composite 13.9, readback 9.3, reply 3.4)
[worker] serve frame 2: 29.0 ms (proxy 5.7 [copy 3.8, submit 1.9], network+composite 14.5, readback 4.8, reply 3.9)
[worker] serve: input stream closed after 3 frame(s), 105.70 ms mean\n

```
