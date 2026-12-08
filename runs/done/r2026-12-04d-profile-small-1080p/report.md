# run r2026-12-04d-profile-small-1080p

runner `d835a61211a2` · entry `port-profile-small` · env from policy: NEURALSCREEN_MODEL_DIR

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`bash tools/port_profile.sh 1920 1080`

exit **0** after 5.1s

gpu before: WARN [util 24% of the 25% bar] (resident but not contending: chromium (pid 25181, 184.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 217.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)) after waiting 75s; after: BUSY [util 51% of the 25% bar] (utilization 51%; chromium (pid 25181, 184.0 MiB); Telegram (pid 24673, 90.0 MiB); signal-desktop (pid 32449, 44.0 MiB); msedge (pid 84773, 220.0 MiB); shelly-ui (pid 2130289, 40.0 MiB); immurok-gui (pid 24525, 24.0 MiB))

```
binary: /opt/neuralscreen/port/build/dlss5vk
model:  /opt/neuralscreen/model-small
size:   1920x1080, minimum of 7 frames per dispatch

maxComputeSharedMemorySize 49152 bytes
400 trivial dispatches + barriers: 0.408 ms (1.02 us each)
total 10.165 ms (sum of per-dispatch spans, 1920x1080), 125 dispatches, a barrier after every launch
production schedule (counter chaining): 125 dispatches, GPU 6.846 ms (min of 7, same graph and size, no client in the loop)
  the gap between the two totals is what a barrier per dispatch costs; what is left is the dispatches themselves

by kernel:
     1.162 ms   11.4%  block32_ptx 34560w f74
     1.133 ms   11.1%  block32_ptx 34945w f48
     0.651 ms    6.4%  gemmv_ptx 640x4096->1024 f5 s4
     0.583 ms    5.7%  gemmv_ptx 640x1024->4096 f6
     0.581 ms    5.7%  gemmv_ptx 640x1024->3072 f8 s2
     0.464 ms    4.6%  ffn_ptx 8640x256 e8 r4
     0.305 ms    3.0%  gemmv_ptx 640x1024->1024 f5 s4
     0.296 ms    2.9%  block32_ptx 8833w f66
     0.293 ms    2.9%  block32_ptx 8712w f130
     0.289 ms    2.8%  ffn_ptx 138240x64 e2 r4 +proj
     0.283 ms    2.8%  block32_ptx 8760w f2
     0.279 ms    2.7%  block32_ptx 8640w f2
     0.277 ms    2.7%  qkv_ptx 40w x16 K512
     0.274 ms    2.7%  global_attention_stream_ptx 640t x32
     0.258 ms    2.5%  ffn_ptx 34560x128 e4 r4 +proj
     0.241 ms    2.4%  ffn_ptx 138240x64 e2 r4
     0.222 ms    2.2%  ffn_ptx 34560x128 e4 r4
     0.198 ms    1.9%  gemmv_ptx 2160x512->512 f5
     0.155 ms    1.5%  upsampleResidual
     0.145 ms    1.4%  qkv_ptx 2257w x2 K64
     0.142 ms    1.4%  qkv_ptx 2220w x2 K64
     0.141 ms    1.4%  qkv_ptx 2196w x2 K64
     0.139 ms    1.4%  qkv_ptx 2160w x2 K64
     0.131 ms    1.3%  global_normalize_ptx 640t x32
     0.110 ms    1.1%  gemm_mlp 2160x64->256->64 x8
     0.107 ms    1.1%  gemmv_ptx 2160x512->512 f4
     0.102 ms    1.0%  qkv_ptx 589w x4 K128
     0.098 ms    1.0%  qkv_ptx 558w x4 K128
     0.097 ms    1.0%  qkv_ptx 570w x4 K128
     0.095 ms    0.9%  qkv_ptx 540w x4 K128
     0.084 ms    0.8%  gemmv_ptx 8640x256->256 f5
     0.080 ms    0.8%  qkv_ptx 160w x8 K256
     0.076 ms    0.7%  qkv_ptx 150w x8 K256
     0.075 ms    0.7%  qkv_ptx 144w x8 K256
     0.074 ms    0.7%  qkv_ptx 135w x8 K256
     0.071 ms    0.7%  gemm_ptx 138240x64->64 f13
     0.048 ms    0.5%  gemm_ptx 34560x128->128 f13
     0.046 ms    0.4%  downsample2x
     0.044 ms    0.4%  gemm_ptx 138240x64->64 f5
     0.037 ms    0.4%  gemm_ptx 8640x256->256 f13

by stage:
     1.162 ms   11.4%  block 0 c32
     1.133 ms   11.1%  block 70 c32
     0.358 ms    3.5%  block 4 c64
     0.333 ms    3.3%  block 27 c64
     0.317 ms    3.1%  block 17 vit
     0.316 ms    3.1%  block 18 vit
     0.316 ms    3.1%  block 11 vit
     0.316 ms    3.1%  block 15 vit
     0.316 ms    3.1%  block 12 vit
     0.315 ms    3.1%  block 14 vit
     0.314 ms    3.1%  block 13 vit
     0.314 ms    3.1%  block 16 vit
     0.296 ms    2.9%  block 2 c32
     0.293 ms    2.9%  block 28 c32
     0.283 ms    2.8%  block 29 c32
     0.280 ms    2.8%  block 6 c128
     0.279 ms    2.7%  block 1 c32
     0.262 ms    2.6%  block 26 c64
     0.260 ms    2.6%  block 3 c64
     0.258 ms    2.5%  block 25 c128
     0.232 ms    2.3%  block 8 c256
     0.219 ms    2.2%  block 23 c256
     0.219 ms    2.2%  block 22 c256
     0.218 ms    2.1%  block 7 c256
     0.209 ms    2.1%  block 24 c128
     0.207 ms    2.0%  block 5 c128
     0.183 ms    1.8%  block 10 split512
     0.182 ms    1.8%  block 20 split512
     0.181 ms    1.8%  block 9 split512
     0.179 ms    1.8%  block 21 split512
     0.098 ms    1.0%  transition ->26
     0.058 ms    0.6%  transition ->24
     0.051 ms    0.5%  transition 19
     0.041 ms    0.4%  transition 4
     0.039 ms    0.4%  transition ->22
     0.029 ms    0.3%  transition 6
     0.027 ms    0.3%  transition ->28
     0.027 ms    0.3%  transition 4-5
     0.024 ms    0.2%  transition 8
     0.023 ms    0.2%  transition 10-11

```

stderr:

```

```
