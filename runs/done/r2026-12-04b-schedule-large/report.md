# run r2026-12-04b-schedule-large

runner `6a0703c28681` · entry `port-schedule` · env from policy: none

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`/opt/neuralscreen/port/build/dlss5vk schedule --check --model /opt/neuralscreen/model`

exit **0** after 0.0s

gpu before: UNKNOWN (nothing else is using the card); after: UNKNOWN (nothing else is using the card)

```
71 blocks
stage                   ch  first  last  level  kind
pre                     32      0     0      0  pre
encoder-32              32      1     4      0  encoder-transition
encoder-64              64      5     8      1  encoder-transition
encoder-128            128      9    14      2  encoder-transition
encoder-256            256     15    22      3  encoder-transition
encoder-512            512     23    30      4  split-512x1024
vit                   1024     31    38      5  vit
transition-38-39       512     39    39      4  projection
decoder-512            512     40    47      4  split
decoder-256            256     48    55      3  block
decoder-128            128     56    61      2  block
decoder-64              64     62    65      1  block
decoder-32              32     66    69      0  block
post                    32     70    70      0  post
schedule: ok (71 blocks, every block in one stage, the table equals the ranges the port shipped)

```

stderr:

```

```
