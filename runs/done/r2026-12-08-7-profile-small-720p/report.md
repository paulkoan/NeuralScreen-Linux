# run r2026-12-08-7-profile-small-720p

runner `d835a61211a2` · entry `port-profile-small` · env from policy: NEURALSCREEN_MODEL_DIR

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`bash tools/port_profile.sh 1280 720`

exit **0** after 4.1s

gpu before: WARN [util 23% of the 25% bar] (resident but not contending: chromium (pid 25181, 215.0 MiB); resident but not contending: Telegram (pid 24673, 90.0 MiB); resident but not contending: signal-desktop (pid 32449, 44.0 MiB); resident but not contending: msedge (pid 84773, 269.0 MiB); resident but not contending: shelly-ui (pid 2130289, 40.0 MiB); resident but not contending: immurok-gui (pid 24525, 24.0 MiB)) after waiting 15s; after: BUSY [util 61% of the 25% bar] (utilization 61%; chromium (pid 25181, 215.0 MiB); Telegram (pid 24673, 90.0 MiB); signal-desktop (pid 32449, 44.0 MiB); msedge (pid 84773, 269.0 MiB); shelly-ui (pid 2130289, 40.0 MiB); immurok-gui (pid 24525, 24.0 MiB))

```
decoder-256            256     22    23      3  block
decoder-128            128     24    25      2  block
decoder-64              64     26    27      1  block
decoder-32              32     28    29      0  block
post                    32     30    30      0  post

total 4.772 ms (sum of per-dispatch spans, 1280x720), 125 dispatches, a barrier after every launch
production schedule (counter chaining): 125 dispatches, GPU 5.007 ms (min of 7, same graph and size, no client in the loop)
  the gap between the two totals is what a barrier per dispatch costs; what is left is the dispatches themselves

by kernel:
     0.477 ms   10.0%  block32_ptx 16128w f74
     0.465 ms    9.7%  block32_ptx 16393w f48
     0.392 ms    8.2%  gemmv_ptx 288x4096->1024 f5 s4
     0.318 ms    6.7%  gemmv_ptx 288x1024->4096 f6
     0.253 ms    5.3%  gemmv_ptx 288x1024->3072 f8 s2
     0.205 ms    4.3%  ffn_ptx 4032x256 e8 r4
     0.199 ms    4.2%  gemmv_ptx 288x1024->1024 f5 s4
     0.130 ms    2.7%  ffn_ptx 16128x128 e4 r4 +proj
     0.129 ms    2.7%  ffn_ptx 64512x64 e2 r4 +proj
     0.128 ms    2.7%  block32_ptx 4165w f66
     0.126 ms    2.6%  block32_ptx 4080w f130
     0.123 ms    2.6%  block32_ptx 4116w f2
     0.119 ms    2.5%  block32_ptx 4032w f2
     0.112 ms    2.3%  ffn_ptx 16128x128 e4 r4
     0.110 ms    2.3%  gemmv_ptx 1056x512->512 f5
     0.106 ms    2.2%  ffn_ptx 64512x64 e2 r4
     0.098 ms    2.0%  global_attention_stream_ptx 288t x32
     0.078 ms    1.6%  qkv_ptx 77w x8 K256
     0.071 ms    1.5%  qkv_ptx 66w x8 K256
     0.071 ms    1.5%  qkv_ptx 24w x16 K512
     0.070 ms    1.5%  upsampleResidual
     0.070 ms    1.5%  global_normalize_ptx 288t x32
     0.062 ms    1.3%  qkv_ptx 1032w x2 K64
     0.062 ms    1.3%  qkv_ptx 1008w x2 K64
     0.062 ms    1.3%  qkv_ptx 1050w x2 K64
     0.062 ms    1.3%  qkv_ptx 18w x16 K512
     0.061 ms    1.3%  qkv_ptx 1075w x2 K64
     0.058 ms    1.2%  gemmv_ptx 1056x512->512 f4
     0.054 ms    1.1%  gemm_mlp 1056x64->256->64 x8
     0.052 ms    1.1%  gemmv_ptx 4032x256->256 f5
     0.046 ms    1.0%  qkv_ptx 286w x4 K128
     0.045 ms    0.9%  qkv_ptx 273w x4 K128
     0.043 ms    0.9%  qkv_ptx 264w x4 K128
     0.041 ms    0.9%  qkv_ptx 252w x4 K128
     0.032 ms    0.7%  gemm_ptx 64512x64->64 f13
     0.024 ms    0.5%  downsample2x
     0.022 ms    0.5%  gemm_ptx 16128x128->128 f13
     0.021 ms    0.5%  gemm_ptx 64512x64->64 f5
     0.019 ms    0.4%  gemmv_ptx 1056x512->512 f13
     0.019 ms    0.4%  gemm_ptx 4032x256->256 f13

by stage:
     0.477 ms   10.0%  block 0 c32
     0.465 ms    9.7%  block 30 c32
     0.167 ms    3.5%  block 17 vit
     0.167 ms    3.5%  block 13 vit
     0.167 ms    3.5%  block 12 vit
     0.167 ms    3.5%  block 11 vit
     0.166 ms    3.5%  block 16 vit
     0.166 ms    3.5%  block 14 vit
     0.166 ms    3.5%  block 15 vit
     0.166 ms    3.5%  block 18 vit
     0.157 ms    3.3%  block 4 c64
     0.147 ms    3.1%  block 27 c64
     0.134 ms    2.8%  block 6 c128
     0.128 ms    2.7%  block 2 c32
     0.127 ms    2.7%  block 25 c128
     0.126 ms    2.6%  block 28 c32
     0.123 ms    2.6%  block 29 c32
     0.119 ms    2.5%  block 1 c32
     0.116 ms    2.4%  block 26 c64
     0.115 ms    2.4%  block 3 c64
     0.108 ms    2.3%  block 8 c256
     0.107 ms    2.3%  block 23 c256
     0.104 ms    2.2%  block 22 c256
     0.104 ms    2.2%  block 7 c256
     0.099 ms    2.1%  block 24 c128
     0.098 ms    2.1%  block 10 split512
     0.096 ms    2.0%  block 5 c128
     0.093 ms    2.0%  block 21 split512
     0.091 ms    1.9%  block 9 split512
     0.091 ms    1.9%  block 20 split512
     0.044 ms    0.9%  transition ->26
     0.029 ms    0.6%  transition 19
     0.027 ms    0.6%  transition ->24
     0.021 ms    0.4%  transition ->22
     0.020 ms    0.4%  transition 4
     0.018 ms    0.4%  transition 10-11
     0.015 ms    0.3%  transition 4-5
     0.015 ms    0.3%  transition 6
     0.014 ms    0.3%  transition 8
     0.012 ms    0.3%  transition ->28

```

stderr:

```

```
