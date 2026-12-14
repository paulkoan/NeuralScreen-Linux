# run r2026-12-14-a-yt-ship-pair

runner `d835a61211a2` · entry `minimal` · env from policy: NS_WORKER_CMD

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`uv run python -m minimal --source image --input-image fixtures/youtube-1440p.png --size 2560x1440 --work-scale 0.75 --headless --frames 3 --shm --worker-log --save-before yt75-before.png --save-after yt75-after.png`

exit **0** after 7.3s

gpu before: WARN [util 1% of the 25% bar] (resident but not contending: Telegram (pid 11788, 60.0 MiB)); after: WARN [util 2% of the 25% bar] (resident but not contending: Telegram (pid 11788, 60.0 MiB))

```
source image (fixtures/youtube-1440p.png)  capture 2560x1440  ->  work 1920x1080 (work scale 0.75, NGX ceiling 2560x1440)
params: auto_mask=0 intensity=1.0 local_structure=1.0 local_tone=1.0 preset=0 profile=1 skin_structure=-1.0 style=1 ui_correction=0
worker: /opt/neuralscreen/port/build/dlss5vk serve --model /opt/neuralscreen/model
version: repo f6c5a36 (+87 uncommitted) · worker built from patch 747d6b5a6d98 at port 9d08f41 · in sync
[main] shared memory agreed: 23.0 MB, the frame does not go through the pipe
frame 0 is the worker's warm-up: the window stays black until its first answer lands
pygame 2.6.1 (SDL 2.28.4, Python 3.11.15)
Hello from the pygame community. https://www.pygame.org/contribute.html
frames: 3 done, 0 skipped, 4.503s (0.67 fps headline, 23.49 fps steady), worker exit 0
timing: capture 3.7ms  send 3.7ms  recv 1418.3ms  display 3.7ms   (mean 1429.5ms/frame, 0.7 fps; median 42.6ms/frame, 23.5 fps steady)
  before -> yt75-before.png
  after  -> yt75-after.png

```

stderr:

```
warning: The `native-tls` setting is deprecated and will be removed in a future release. Use `system-certs` instead.
[worker] serve: 1920x1080, model /opt/neuralscreen/model, shaders /opt/neuralscreen/port/build/shaders, seed 0
[worker] serve: work scale: the client's frame is 2560x1440 and the network runs at 1920x1080, so the colour is resized down on the way in and the published image back up (one bilinear dispatch each way)
[worker] serve: built from port 9d08f41 (19 modified) patch 747d6b5a6d98548925d315e86f7ba41ce321e128
[worker] serve: frame channel open (23.0 MB, NeuralScreen_1966647_24651ed8)
[worker] serve: pixel channel open (2560x1440, 14.7 MB, NeuralScreenOut_1966647_dceacd)
[worker] serve: mid-frame channel open (14.7 MB, NeuralScreenOut_1966647_dceacdm)
[main] shared memory: frames in and pixels out through /dev/shm (frame 23.0MB, pixels 14.7MB)
[worker] serve: the caller declared no motion field: the reprojection is the identity
[worker] serve: and the five-tap history filter is the centre tap, which is the pixel
[worker] serve: itself - so no published byte can move for it
[worker] serve: device NVIDIA GeForce RTX 4080 SUPER
[worker] serve: blend scale 0.7397 (block70.layer0.blend_scale)
[worker] serve: graph fused (DLSS5VK_UNFUSED not set)
[worker] serve: warming up (the PTX modules are JIT-compiled on first use)
[worker] serve: warm-up 3152 ms
[worker] serve: frame 0 carries reset: no history for this frame, and this frame primes the next
[worker] serve: head -8.4297..0.8164 mean -1.11562; residual mean 0.0019 -0.0010 -0.0023 (rgb, head/4), logit mean -4.4571; non-finite 0 of 8294400; first 8 0.0509 0.0419 0.0486 -3.8535 0.0482 0.0457 0.0544 -4.1992
[worker] serve frame 0: 89.0 ms (proxy 3.3 [copy 2.3, submit 1.0], network+composite 36.8, readback 43.5, reply 5.4)
[worker] serve frame 1: 25.5 ms (proxy 2.6 [copy 1.6, submit 1.0], network+composite 9.5, readback 10.1, reply 3.2)
[worker] serve frame 2: 24.1 ms (proxy 3.5 [copy 2.4, submit 1.1], network+composite 9.4, readback 8.3, reply 2.9)
[worker] serve: input stream closed after 3 frame(s), 46.19 ms mean\n

```
