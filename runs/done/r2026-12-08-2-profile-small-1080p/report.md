# run r2026-12-08-2-profile-small-1080p

runner `d835a61211a2` · entry `port-profile-small` · env from policy: NEURALSCREEN_MODEL_DIR

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`bash tools/port_profile.sh 1920 1080`

exit **0** after 4.6s

gpu before: WARN [util 21% of the 25% bar] (resident but not contending: chromium (pid 25181, 220.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 217.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)) after waiting 30s; after: BUSY [util 49% of the 25% bar] (utilization 49%; chromium (pid 25181, 220.0 MiB); Telegram (pid 24673, 90.0 MiB); signal-desktop (pid 32449, 44.0 MiB); msedge (pid 84773, 217.0 MiB); shelly-ui (pid 2130289, 40.0 MiB); immurok-gui (pid 24525, 24.0 MiB))

```
decoder-256            256     22    23      3  block
decoder-128            128     24    25      2  block
decoder-64              64     26    27      1  block
decoder-32              32     28    29      0  block
post                    32     30    30      0  post

total 8.276 ms (sum of per-dispatch spans, 1920x1080), 125 dispatches, a barrier after every launch
production schedule (counter chaining): 125 dispatches, GPU 4.983 ms (min of 7, same graph and size, no client in the loop)
  the gap between the two totals is what a barrier per dispatch costs; what is left is the dispatches themselves

by kernel:
     0.935 ms   11.3%  block32_ptx 34560w f74
     0.916 ms   11.1%  block32_ptx 34945w f48
     0.527 ms    6.4%  gemmv_ptx 640x4096->1024 f5 s4
     0.489 ms    5.9%  gemmv_ptx 640x1024->4096 f6
     0.475 ms    5.7%  gemmv_ptx 640x1024->3072 f8 s2
     0.376 ms    4.5%  ffn_ptx 8640x256 e8 r4
     0.247 ms    3.0%  gemmv_ptx 640x1024->1024 f5 s4
     0.240 ms    2.9%  block32_ptx 8833w f66
     0.239 ms    2.9%  block32_ptx 8712w f130
     0.236 ms    2.9%  ffn_ptx 138240x64 e2 r4 +proj
     0.231 ms    2.8%  qkv_ptx 40w x16 K512
     0.228 ms    2.8%  block32_ptx 8760w f2
     0.226 ms    2.7%  block32_ptx 8640w f2
     0.225 ms    2.7%  global_attention_stream_ptx 640t x32
     0.209 ms    2.5%  ffn_ptx 34560x128 e4 r4 +proj
     0.195 ms    2.4%  ffn_ptx 138240x64 e2 r4
     0.184 ms    2.2%  ffn_ptx 34560x128 e4 r4
     0.162 ms    2.0%  gemmv_ptx 2160x512->512 f5
     0.129 ms    1.6%  upsampleResidual
     0.117 ms    1.4%  qkv_ptx 2257w x2 K64
     0.116 ms    1.4%  qkv_ptx 2220w x2 K64
     0.115 ms    1.4%  qkv_ptx 2196w x2 K64
     0.114 ms    1.4%  qkv_ptx 2160w x2 K64
     0.108 ms    1.3%  global_normalize_ptx 640t x32
     0.090 ms    1.1%  gemm_mlp 2160x64->256->64 x8
     0.086 ms    1.0%  gemmv_ptx 2160x512->512 f4
     0.083 ms    1.0%  qkv_ptx 589w x4 K128
     0.080 ms    1.0%  qkv_ptx 558w x4 K128
     0.080 ms    1.0%  qkv_ptx 570w x4 K128
     0.076 ms    0.9%  qkv_ptx 540w x4 K128
     0.068 ms    0.8%  gemmv_ptx 8640x256->256 f5
     0.064 ms    0.8%  qkv_ptx 160w x8 K256
     0.060 ms    0.7%  qkv_ptx 150w x8 K256
     0.060 ms    0.7%  qkv_ptx 144w x8 K256
     0.057 ms    0.7%  gemm_ptx 138240x64->64 f13
     0.057 ms    0.7%  qkv_ptx 135w x8 K256
     0.039 ms    0.5%  gemm_ptx 34560x128->128 f13
     0.037 ms    0.4%  downsample2x
     0.036 ms    0.4%  gemm_ptx 138240x64->64 f5
     0.030 ms    0.4%  gemm_ptx 8640x256->256 f13

by stage:
     0.935 ms   11.3%  block 0 c32
     0.916 ms   11.1%  block 30 c32
     0.290 ms    3.5%  block 4 c64
     0.272 ms    3.3%  block 27 c64
     0.262 ms    3.2%  block 11 vit
     0.259 ms    3.1%  block 16 vit
     0.259 ms    3.1%  block 13 vit
     0.259 ms    3.1%  block 18 vit
     0.259 ms    3.1%  block 14 vit
     0.258 ms    3.1%  block 17 vit
     0.258 ms    3.1%  block 15 vit
     0.257 ms    3.1%  block 12 vit
     0.240 ms    2.9%  block 2 c32
     0.239 ms    2.9%  block 28 c32
     0.228 ms    2.8%  block 29 c32
     0.226 ms    2.7%  block 1 c32
     0.226 ms    2.7%  block 6 c128
     0.212 ms    2.6%  block 26 c64
     0.211 ms    2.5%  block 25 c128
     0.211 ms    2.5%  block 3 c64
     0.188 ms    2.3%  block 8 c256
     0.178 ms    2.2%  block 22 c256
     0.176 ms    2.1%  block 23 c256
     0.174 ms    2.1%  block 7 c256
     0.170 ms    2.1%  block 24 c128
     0.170 ms    2.1%  block 5 c128
     0.150 ms    1.8%  block 10 split512
     0.149 ms    1.8%  block 21 split512
     0.147 ms    1.8%  block 9 split512
     0.147 ms    1.8%  block 20 split512
     0.082 ms    1.0%  transition ->26
     0.048 ms    0.6%  transition ->24
     0.045 ms    0.5%  transition 19
     0.035 ms    0.4%  transition 4
     0.031 ms    0.4%  transition ->22
     0.025 ms    0.3%  transition 6
     0.023 ms    0.3%  transition 4-5
     0.021 ms    0.3%  transition ->28
     0.021 ms    0.2%  transition 10-11
     0.021 ms    0.2%  transition 8

```

stderr:

```

```
