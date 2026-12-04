# run r2026-12-04c-profile-small-1080p

runner `6a0703c28681` · entry `port-profile-small` · env from policy: NEURALSCREEN_MODEL_DIR

policy `c16aec89f048` at /opt/neuralscreen/policy.toml · the file itself is beside this report as policy.toml

`bash tools/port_profile.sh 1920 1080`

exit **1** after 0.0s

gpu before: UNKNOWN (nothing else is using the card); after: UNKNOWN (nothing else is using the card)

```
binary: /opt/neuralscreen/port/build/dlss5vk
model:  /opt/neuralscreen/model-small
size:   1920x1080, minimum of 7 frames per dispatch


```

stderr:

```
error: vkEnumeratePhysicalDevices(instance_, &count, nullptr) failed: -3

```
