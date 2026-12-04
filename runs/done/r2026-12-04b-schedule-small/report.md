# run r2026-12-04b-schedule-small

runner `6a0703c28681` · entry `port-schedule` · env from policy: none

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`/opt/neuralscreen/port/build/dlss5vk schedule --check --model /opt/neuralscreen/model-small`

exit **0** after 0.1s

gpu before: UNKNOWN (nothing else is using the card); after: UNKNOWN (nothing else is using the card)

```
31 blocks
stage                   ch  first  last  level  kind
pre                     32      0     0      0  pre
encoder-32              32      1     2      0  encoder-transition
encoder-64              64      3     4      1  encoder-transition
encoder-128            128      5     6      2  encoder-transition
encoder-256            256      7     8      3  encoder-transition
encoder-512            512      9    10      4  split-512x1024
vit                   1024     11    18      5  vit
transition-38-39       512     19    19      4  projection
decoder-512            512     20    21      4  split
decoder-256            256     22    23      3  block
decoder-128            128     24    25      2  block
decoder-64              64     26    27      1  block
decoder-32              32     28    29      0  block
post                    32     30    30      0  post
schedule: ok (31 blocks, every block in one stage, no reference for this model's size)

```

stderr:

```

```
