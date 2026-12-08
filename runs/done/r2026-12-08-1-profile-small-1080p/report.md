# run r2026-12-08-1-profile-small-1080p

runner `d835a61211a2` · entry `port-profile-small` · env from policy: NEURALSCREEN_MODEL_DIR

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`bash tools/port_profile.sh 1920 1080`

exit **0** after 5.1s

gpu before: WARN [util 5% of the 25% bar] (resident but not contending: chromium (pid 25181, 184.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 215.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)); after: BUSY [util 63% of the 25% bar] (utilization 63%; chromium (pid 25181, 184.0 MiB); Telegram (pid 24673, 90.0 MiB); signal-desktop (pid 32449, 44.0 MiB); msedge (pid 84773, 216.0 MiB); shelly-ui (pid 2130289, 40.0 MiB); immurok-gui (pid 24525, 24.0 MiB))

```
ecoder-256            256     22    23      3  block
decoder-128            128     24    25      2  block
decoder-64              64     26    27      1  block
decoder-32              32     28    29      0  block
post                    32     30    30      0  post

total 10.372 ms (sum of per-dispatch spans, 1920x1080), 125 dispatches, a barrier after every launch
production schedule (counter chaining): 125 dispatches, GPU 7.794 ms (min of 7, same graph and size, no client in the loop)
  the gap between the two totals is what a barrier per dispatch costs; what is left is the dispatches themselves

by kernel:
     1.184 ms   11.4%  block32_ptx 34560w f74
     1.154 ms   11.1%  block32_ptx 34945w f48
     0.665 ms    6.4%  gemmv_ptx 640x4096->1024 f5 s4
     0.598 ms    5.8%  gemmv_ptx 640x1024->4096 f6
     0.594 ms    5.7%  gemmv_ptx 640x1024->3072 f8 s2
     0.473 ms    4.6%  ffn_ptx 8640x256 e8 r4
     0.310 ms    3.0%  gemmv_ptx 640x1024->1024 f5 s4
     0.302 ms    2.9%  block32_ptx 8833w f66
     0.300 ms    2.9%  block32_ptx 8712w f130
     0.295 ms    2.8%  ffn_ptx 138240x64 e2 r4 +proj
     0.289 ms    2.8%  block32_ptx 8760w f2
     0.285 ms    2.7%  qkv_ptx 40w x16 K512
     0.284 ms    2.7%  block32_ptx 8640w f2
     0.280 ms    2.7%  global_attention_stream_ptx 640t x32
     0.263 ms    2.5%  ffn_ptx 34560x128 e4 r4 +proj
     0.247 ms    2.4%  ffn_ptx 138240x64 e2 r4
     0.225 ms    2.2%  ffn_ptx 34560x128 e4 r4
     0.202 ms    1.9%  gemmv_ptx 2160x512->512 f5
     0.156 ms    1.5%  upsampleResidual
     0.147 ms    1.4%  qkv_ptx 2257w x2 K64
     0.145 ms    1.4%  qkv_ptx 2220w x2 K64
     0.144 ms    1.4%  qkv_ptx 2196w x2 K64
     0.142 ms    1.4%  qkv_ptx 2160w x2 K64
     0.137 ms    1.3%  global_normalize_ptx 640t x32
     0.112 ms    1.1%  gemm_mlp 2160x64->256->64 x8
     0.109 ms    1.1%  gemmv_ptx 2160x512->512 f4
     0.104 ms    1.0%  qkv_ptx 589w x4 K128
     0.100 ms    1.0%  qkv_ptx 558w x4 K128
     0.099 ms    1.0%  qkv_ptx 570w x4 K128
     0.097 ms    0.9%  qkv_ptx 540w x4 K128
     0.086 ms    0.8%  gemmv_ptx 8640x256->256 f5
     0.081 ms    0.8%  qkv_ptx 160w x8 K256
     0.079 ms    0.8%  qkv_ptx 150w x8 K256
     0.076 ms    0.7%  qkv_ptx 144w x8 K256
     0.075 ms    0.7%  qkv_ptx 135w x8 K256
     0.073 ms    0.7%  gemm_ptx 138240x64->64 f13
     0.049 ms    0.5%  gemm_ptx 34560x128->128 f13
     0.047 ms    0.5%  downsample2x
     0.045 ms    0.4%  gemm_ptx 138240x64->64 f5
     0.038 ms    0.4%  gemm_ptx 8640x256->256 f13

by stage:
     1.184 ms   11.4%  block 0 c32
     1.154 ms   11.1%  block 30 c32
     0.369 ms    3.6%  block 4 c64
     0.335 ms    3.2%  block 27 c64
     0.325 ms    3.1%  block 11 vit
     0.323 ms    3.1%  block 12 vit
     0.323 ms    3.1%  block 15 vit
     0.323 ms    3.1%  block 13 vit
     0.323 ms    3.1%  block 18 vit
     0.322 ms    3.1%  block 17 vit
     0.322 ms    3.1%  block 14 vit
     0.321 ms    3.1%  block 16 vit
     0.302 ms    2.9%  block 2 c32
     0.300 ms    2.9%  block 28 c32
     0.289 ms    2.8%  block 29 c32
     0.285 ms    2.7%  block 6 c128
     0.284 ms    2.7%  block 1 c32
     0.267 ms    2.6%  block 26 c64
     0.266 ms    2.6%  block 3 c64
     0.264 ms    2.5%  block 25 c128
     0.237 ms    2.3%  block 8 c256
     0.225 ms    2.2%  block 23 c256
     0.223 ms    2.1%  block 22 c256
     0.221 ms    2.1%  block 7 c256
     0.213 ms    2.1%  block 24 c128
     0.210 ms    2.0%  block 5 c128
     0.186 ms    1.8%  block 10 split512
     0.186 ms    1.8%  block 9 split512
     0.185 ms    1.8%  block 20 split512
     0.183 ms    1.8%  block 21 split512
     0.100 ms    1.0%  transition ->26
     0.058 ms    0.6%  transition ->24
     0.050 ms    0.5%  transition 19
     0.041 ms    0.4%  transition 4
     0.039 ms    0.4%  transition ->22
     0.031 ms    0.3%  transition 6
     0.027 ms    0.3%  transition ->28
     0.027 ms    0.3%  transition 4-5
     0.024 ms    0.2%  transition 8
     0.024 ms    0.2%  transition 10-11

```

stderr:

```

```
