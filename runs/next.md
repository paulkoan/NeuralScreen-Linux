# The plan

Work items in order, for whoever - or whatever - picks this up next. Take the top item, do it,
delete it, append what you learned at the bottom.

Not negotiable, because these are the difference between a loop and a runaway: one item per
pass; the test suite green before anything is pushed; never touch /etc or install system
packages; never edit /opt/neuralscreen - the policy, the executor, the key and the unit are
installed by hand, and the runner's own worktree at /opt/neuralscreen/state/repo is reset on
every pass, so an edit there dies without landing; never queue a run that is not described here.

Everything on the box lives under /opt/neuralscreen and the pull is automatic: the runner keeps
/opt/neuralscreen/state/repo on main itself, so a repo-side fix to a tool script reaches the box
on the next pass. The exception is the handful of scripts installed *outside* the repo
(run_manually.sh, auto_runner.py) - those are copied in by hand and therefore drift, which is how
`run_manually.sh --include-manual` came to be misread as a policy path on the box while the fixed
copy sat in the worktree.

**How a fenced-off file gets changed.** The tick's hard limits forbid editing `minimal/`, `tools/`,
`experiments/` or the policy unless an item names that exact file, and the tick may not write
itself that authorisation - that is what makes the limit mean anything. The route is an item
written *here*, in the interactive session, naming the file. So when the tick finds that an item
needs one, the answer is a line saying so and stopping, not a question put to a person: asking was
never the mechanism, and on 2026-11-08 it put a one-line client change in front of the developer as
though it were a product decision. Writing the item is the authorisation; a person can still veto
it, which is the point of the plan being readable.

**The loop's own scripts live in `hermes/`** - the change detector, the watchdog and its failure
check, with `hermes/install.sh` to copy them into the profile, which is not a git repository. They
were unversioned until 2026-11-08, when the watchdog was rewritten and the only copy of that fix
turned out to be on one box. `hermes/install.sh --check` reports drift; run it after editing
anything there.

## The question

Can DLSS5 NR, or something it teaches us, run on the box's existing RTX 4080 fast enough to be worth it
for cloud gaming - **near 60 fps at 1440p output, with a visible improvement over the raw stream?**

Either answer is a result, and "no, this card cannot get there" is a finding rather than a failure. The
performance half is concrete: near 60 means the **median** frame lands at 20 ms or under - 50 fps or
better against a 16.7 ms budget - and it is read at 1440p output, because that is the thing being
presented. The benefit half is not a benchmark: fidelity is closed in the sense that the port reproduces
the reference's output byte for byte, so what remains is whether that output visibly beats the stream it
came from, judged on real content rather than the fixture.

Every item should move one of those two questions. An item that moves neither is not next work.

**Not negotiable, presentation: 1440p, full stop.** The developer's answer on 2026-12-08 is that a vanilla
1440p stream is preferable to a lower-resolution presentation carrying NR. So resolution is not a lever
and no item may shrink the presented frame to buy time: the bar is 16.7 ms **at 1440p output**, and if the
frame cannot be brought there at that size the answer to the question is no, not "no at 1440p but yes at
720p". Two consequences. The 720p payload probe stays useful only as a diagnostic - it says whether the
overhead is payload-shaped, which decides whether a copy-removal effort can pay at all - and it is never
a shippable shape. And `--publish-work` is consistent with this: at work scale 0.75 the network already
runs at 1920x1080, so the 1440p output is a bilinear stretch of that composite whichever side performs
it, and the switch does not reduce effective resolution. It moves which bilinear does the stretch.

**Answered, benefit: the large network carries the effect, and it is the shipping one.** On a rendered
face from `fixtures/cg-face-1440p.png`, identical arguments, the large network's added fine structure
lands on the face tiles - x1.38, x1.30, x1.29, x1.28 at x1280-1920, y180-900 - and leaves the background
at x1.05, with luma +0.21 and contrast x0.9664, i.e. tone-neutral. The small 31-block derivation inverts
that: gains of x1.80, x1.57, x1.49 in background and sleeve, face at x1.05, luma -1.39 and contrast
x0.9101. Side by side the small output reads as barely distinguishable from the source and the large one
as actual skin texture. So **the shipping entry is `minimal`, not `minimal-small`**, whatever the small
one's dispatch total buys - and it buys nothing that shows: the worker's per-frame cost is the same
either way (18.4-23.9 ms against 19.9-24.0 at matched frames, with `network+composite` 9.8-11.7 against
8.4-15.0), because dispatched area is not on the critical path. The small network is a speed hypothesis
that lost its picture.

**Answered, performance: not at 1440p - the network that ships costs about 43 ms a frame, and the pass is not
where the rest of it is.** On the shipping shape with the large network (`r2026-12-08-10-ship-large`, exit **0**
after 20.0 s: `--source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.75
--headless --frames 300 --shm --worker-log --publish-work`, worker patch `747d6b5a6d98` at port `9d08f41`
**in sync**, `idle_waited_s` **0.0**, `gpu_before` WARN at 12% and `gpu_after` WARN at 11% of the 25% bar) the
frame reads median **42.9 ms / 23.3 fps steady** against the **20 ms** the question sets, with its own worker
line at **25.39 ms mean**. Its pair on identical argv with the retired small network
(`r2026-12-08-8-pub-shm-1440p`) reads **36.6 ms** and **22.02 ms**, and at work scale 1.0 the large net reads
**46.2 ms / 36.73 ms** (`r2026-12-08-11-ship-large-ws10`), so the weights are worth ~3.4 ms of worker line and
the 42.9 belongs to the shape and the card, not to the network choice. Where the rest of it is: the pass's own
share of the worker line is `network+composite` **9.4-16.6 ms**, with proxy 3.0-10.6, readback 2.8-10.8 and
reply 0.9-5.1 around it - a frame-sized image copied at every hop, which is the client path, not the schedule.
So **benefit is answered yes (large net, tone-neutral, selective edge gain on real content) and performance is
answered no at 1440p (42.9 ms against 20)**. NOT verified: one generated colour-bar clip, one sample per model,
a 5.8 ms frame scatter that makes the 6.3 ms frame delta a direction while the worker delta is the reading, and
no natural-content *video* exists on the box to time the benefit on. Moving performance further means authored
work in `minimal/` (the frame-sized copies and the handoff) and `experiments/opendlss_port/` (the pass), and no
item today names those files.

## 1. Next work

* **The residual composite test (`experiments/opendlss_port/linux-port.patch`), because the shipping
  shape is losing the effect to the stretch.** Upstream's TECHNICAL.md (NeuralScreen 3) gives the
  matched residual composite: instead of stretching a work-size result up, write
  `native + (nr_out - nr_in) * strength` at full resolution so the native frame stays the anchor. The
  proxy on our own CG-face pair (large network) says it matters a lot here: edge energy is 3.469 on the
  native frame and 4.181 after NR at work scale 1.0 (x1.205); downscaling that result to 0.75 and
  stretching it back - which is what the current 0.75 path does - reads 3.509 (x1.011), the texture gain
  essentially gone; applying the reduced-size delta to the native frame reads 4.098 (x1.181).
  `runs/queue/r2026-12-14-b-cg-face-075.json` is queued to replace the proxy with the real
  measurement (entry `minimal`, same fixture, `--work-scale 0.75`).
  If the real run reads ~3.51, the build is: the client sends the native frame (or the worker
  downsamples it), the network runs at the work size, and the composite is `native + (nr_out - nr_in)`
  at native size rather than a resize. Read the detail ratio against 3.469 native and the timing
  separately. This is also the answer to the 1440p constraint: the presentation stays 1:1 native
  detail while the network runs at 1080p.
  Second test, not built yet: upstream's early reply (the worker answers when its work is queued, so
  the client's own work overlaps the evaluation) is worth +23.6% at 1440p on their side. Our loop is
  strictly capture -> send -> recv -> display, so the equivalent is overlapping the next capture with
  the wait for the reply - a client-side change, `minimal/loop.py`, and a timing-only run. Do it after
  the composite, since the worker's own time is no longer the ceiling.

* learned: the session will not hand over GPU buffers - `--probe-formats` reads `static: pipewiresrc
  does not name DMABuf`, then with a stream open `live: unfiltered stream negotiated system memory
  only` and `live: forcing DMABuf failed - this session cannot hand over GPU buffers`, so the capture
  is CPU bytes by construction and the frame-sized copy is structural rather than a pipeline accident
  (2026-12-14 tick, read of `r2026-12-14-dmabuf-probe`, exit **0** after 55.5 s, entry `minimal`,
  `uv run python -m minimal --probe-formats`, stream node 33 serial 1119 at 2560x1440, gate WARN 6%
  before / BUSY 33% after). **It is the item's second branch**: the copy cannot be removed by
  negotiating DMABuf, so the path to 16.7 ms at 1440p through capture is closed and the performance
  answer at 1440p is no. Nothing further is queued off it: the open half is the product call the
  2026-12-14 note records (ship at ~27-39 ms, or scope the pass's 1.7x gap and a GPU-direct publish as
  a project). NOT verified: one session on one compositor, so another portal implementation could in
  principle differ - the box the port runs on is this one.

* learned: the shipping-shape before/after pair is queued and nothing else is owed but the picture
  (2026-12-14 tick). Request `runs/queue/r2026-12-14-a-yt-ship-pair.json` (commit `d258dc7`), entry
  `minimal`, `--source image --input-image fixtures/youtube-1440p.png --size 2560x1440 --work-scale
  0.75 --headless --frames 3 --shm --worker-log --save-before yt75-before.png --save-after
  yt75-after.png`, 600 s. It is the first pair on the record at the shape that ships: everything
  pictured so far is work scale 1.0, where the network never sees a resize, and the note below leaves
  exactly one thing hanging on the resize - the large network's contrast loss, x0.9411 at 1.0. The
  reading owed when it lands is the pair itself, for a person's eyes, and no timing: three frames of a
  still is no sample. If the 0.75 output holds that contrast on this still, the benefit half is closed
  at the shipping shape and the open question is only the product call the note below names.

* learned: the client-path authorisation on its own cannot reach 20 ms, so the ask the last four ticks
  recorded is the wrong one and it is written here as a bound instead of being retried (2026-12-14 tick,
  built from numbers already on the record - no device, nothing removed, nothing re-timed). The shipping
  frame is median **42.9 ms** and the worker's own line **25.39 ms** mean (`r2026-12-08-10-ship-large`),
  so the client chain outside the worker is **~17.5 ms**: capture 8.9, send 3.9, recv copy 1.9, display
  2.2 (`r2026-12-08-8-pub-shm-1440p`'s stage split). Inside the worker the frame-sized copies are
  `readback` **2.8-10.8** and `reply` **0.9-5.1**, against `network+composite` **9.4-16.6** and `proxy`
  **3.0-10.6**. Deleting both copies outright - the GPU-direct publish the mid-frame note scopes - leaves
  **~30-45 ms** and touches none of the 8.9 ms of capture, and at the pass's own size we read **11.8-12.4
  ms** for the large net at a true 1440p frame where NGX reads 7.1 and an RDNA4 GLSL port 9.70, so a
  perfect kernel rewrite is worth ~5 ms and lands ~25-40. **The 20 ms budget at 1440p is out of reach on
  this card with the network that ships**, and what is left is a product call, not a measurement: ship at
  ~27-39 ms, or scope the pass's 1.7x gap and a GPU-direct publish as a project. No item is written for
  either - both edit `minimal/` or `experiments/opendlss_port/` and that authorisation is the developer's.
  NOT verified: the two copies' ranges are steady-state worker-log lines, not a removal, and no run this
  tick re-timed anything.

* learned: on photographic content the large network is tone-neutral, so the colour-bar card's
  saturated-primaries shift is the card and not the pass (2026-12-08 tick, read of
  `r2026-12-08-12-yt-natural` against `r2026-12-08-13-yt-natural-small`, both exit **0** after 6.7 s / 7.1 s,
  entries `minimal` / `minimal-small`, identical argv but the weights: `--source image --input-image
  fixtures/youtube-1440p.png --size 2560x1440 --work-scale 1.0 --headless --frames 3 --shm --worker-log
  --save-before yt-before.png`, worker patch `747d6b5a6d98` at port `9d08f41` **in sync** on both, policy
  `c16aec89f048`; the two `yt-before.png` files are one 2,570,933-byte blob, sha256 `04386f22`, so the only
  variable is the network). Measured here with the same PIL-free reader and instrument as the CG face - source
  luma mean **52.225**, channel means **50.1 / 52.5 / 55.5** - the large net reads luma **51.832** (delta
  **-0.393**), channels **50.4 / 52.0 / 54.6**, contrast **x0.9411**, FIND_EDGES **x1.0749**, MAD **5.08 /
  5.13 / 5.53**; the small net reads luma **50.424** (**-1.801**), channels **49.1 / 50.5 / 53.2**, contrast
  **x0.9109**, edges **x1.0335**, MAD **2.41 / 3.03 / 2.93**. That is the item's tone-neutral branch: every
  large-net channel mean moves under one level where the card read **+26 R / +47 B**, and no whole-frame cast,
  so the shift measured at ws 1.0 on the colour bars needs saturated primaries to appear. The edge map says the
  gain is selective in the same direction as the CG face and half its size - centre columns **x1.10-1.34**
  (y1 x2 1.332, y1 x4 1.342, y5 x3 1.563) over a floor of **1.02-1.10**, against the face's x1.38 max /
  x1.05 background - with both nets' one spike at the bottom-centre tiles (y7 x3/x4: **3.457 / 3.528** large,
  **2.835 / 2.483** small) where the source's own edge energy is near zero, i.e. content and not a network
  difference. What the large net pays is contrast, **x0.9411** against the small one's **0.9109**, and it sits
  5.2 levels of MAD from the source where the small net sits 2.8 - so on a photograph the large net holds tone
  and adds edge where the small one darkens and flattens, the same ordering the CG face found. No timing is
  quoted (3 frames). NOT verified: one still, at work scale 1.0, where the shipping path runs 0.75 - the
  absence of a cast does not depend on the resize, but the 6% contrast loss does, and whether that or the edge
  gain reads as texture on a moving picture is a pair of eyes, not this instrument. **The shipping network is
  still the large one, and now its picture costs nothing on natural content either; the open half of the
  project is performance, where the large net's own worker line is 25.4 ms against a 16.7 ms budget.**

* learned: the large network's colour shift is the network and not the 0.75 resize path, and the clip it was
  measured on is a **colour-bar test card**, so that reading says nothing about video content (2026-12-08 tick,
  read of `r2026-12-08-11-ship-large-ws10`, exit **0** after 8.5 s, entry `minimal`, 30 frames, worker patch
  `747d6b5a6d98` at port `9d08f41` **in sync**, model `/opt/neuralscreen/model`, policy `c16aec89f048`; artifact
  `large-ship-ws10.png` 2560x1440 RGBA colortype 6, 4,515,436 bytes, sha256 `3e53fc81`, decoded here with the
  PIL-free reader against frame 58 of the fixture decoded at its native 2560x1440). **The item's second branch
  fired**: at work scale 1.0 the published means are **150.4 / 129.6 / 167.6**, which is the shipping run's
  **149.8 / 127.4 / 171.7** and not the source frame's **123.9 / 130.0 / 125.1**, so no resize is involved and
  the 71-block network moves these pixels whatever the work scale. **The delta map then says what the numbers
  are about**: +85 B on the warm bars of the left half, +36 R on the cool bars of the right, with the edge
  exactly at x1280 where the card turns from yellow to blue - a saturated-primaries response, and the whole-frame
  means are an average across two different colour regions rather than one cast. `fixtures/README.md` names
  `stream-1440p-2s.mp4` a generated colour-bar card, so the earlier "on video content" wording was wrong on both
  counts and the CG face remains the only picture of real content. Frame, quoted as context and not as a price:
  median **46.2 ms / 21.7 fps steady** (headline 4.95, mean 196.4 ms whose whole gap is frame 0's 4399.0 ms recv),
  worker `input stream closed` mean **36.73 ms** against 0.75's 25.39 - area-bound as the 1.0 point should be.
  NOT verified: the small network was not run at 1.0, so the pair is the large net across two work scales, and
  no natural-content *video* exists on the box; the item above uses the still.

* learned: the large network's shipping frame answers the frame-time question softly and raises a
  picture one - it is about **3 ms** dearer in the worker, and its output on the video fixture is a
  strong magenta/brightness lift where the small network stays near the stream (2026-12-08 tick,
  read of `r2026-12-08-10-ship-large`, exit **0** after 20.0 s, entry `minimal`, 300 frames,
  `--source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.75
  --headless --shm --worker-log --publish-work --save-after large-ship-after.png`, worker stamped
  patch `747d6b5a6d98` at port `9d08f41` **in sync**, model line `/opt/neuralscreen/model`, policy
  `c16aec89f048`, repo `04a9c16` (+82 uncommitted); its pair is `r2026-12-08-8-pub-shm-1440p`,
  identical argv and an identical `params:` line, only the weights and the blend scale differ -
  0.7397 at `block70.layer0` against 0.7671 at `block30.layer0`). Frame: median **42.9 ms / 23.3
  fps steady** (headline 16.29, mean 60.4 ms whose whole gap is frame 0's 4536.3 ms recv) against
  the small net's 36.6 on the identical shape, but the gap is **not** the pass: the worker's own
  `input stream closed` mean is **25.39** against **22.02** - 3.4 ms, near the profile's 2.85 ms
  dispatch gap and nowhere near the item's 23-vs-26 branch - its `network+composite` 9.4-16.6
  against 8.2-15.0 overlaps, and the client's own medians also sat higher (capture 9.2 / send 3.7 /
  recv 25.9 against 7.7 / 3.7 / 22.7). So the 6 ms frame delta is inside the 5.8 ms scatter and no
  half of it is attributable; the frame-time answer that survives is the worker's 3.4 ms. Gate passes
  (`gpu_before` WARN 12% of the 25% bar, `gpu_after` WARN 11%, `idle_waited_s` 0.0) and the
  artifact is the work shape: `large-ship-after.png` is **1920x1080 RGBA** (colortype 6, 2,460,425
  bytes, sha256 `5619623a`), so the publish switch took and a different model rightly publishes
  different pixels. **The picture is the finding**: decoded here with the PIL-free reader and set
  against frames 57-58 of the fixture resampled by ffmpeg to 1920x1080 (source per-channel means
  **123.6 / 130.1 / 124.7**, the two candidate frames agreeing to 0.1 of a level), the large
  output's means are **149.8 / 127.4 / 171.7** - R **+26**, B **+47** over the stream, luma up 16
  levels - while the small output's are **122.4 / 123.2 / 125.1**. Whole-frame MAD against that
  source frame is 29.4 / 15.0 / 48.1 for the large net against 17.4 / 13.5 / 10.6 for the small,
  and the two artifacts are the same frame (luma correlation **0.9938**), so the difference is the
  network and not the content. Recurrence is excluded inside the run's own log: frame 0 carries
  reset and its diagnostic already reads `residual mean 0.1679 -0.0240 0.1834` (rgb, head/4, R and
  B positive) where the small run's reads `-0.0047 -0.0306 -0.0016`, so the lift is the network's
  output on this content from the first frame, not a drift built up through the loop. NOT verified:
  the ffmpeg resample is not the port's own bilinear dispatch and the fixture's frame index is only
  resolved to ±1 (the artifacts correlate 0.9850 with those source frames against 0.9938 with each
  other), so the MADs are approximate - the channel *means* are not, being whole-frame averages;
  and one clip cannot say whether the lift belongs to this content or to the 71-block network at
  0.75 work scale, which is the item above.

* learned: the CG-face A/B answers its own question and the answer is that the **small derivation lost the selective
  part** - the large model concentrates its edge gain on the face while the 31-block one spends its gain on the frame's
  low-detail edges and darkens the picture (2026-12-08 tick, read of `r2026-12-08-9-cg-face-large` against
  `r2026-12-08-8-cg-face`; exit **0** after 9.3 s, entry `minimal`, 3 frames, `--source image --input-image
  fixtures/cg-face-1440p.png --size 2560x1440 --work-scale 1.0 --shm --save-before/--save-after`, worker patch
  `747d6b5a6d98` at port `9d08f41` **in sync**, policy `c16aec89f048`; both runs' `before.png` are the same
  3,709,555-byte file, so the only variable is the network). Both pairs were measured here with one instrument,
  because PIL is unusable in this sandbox and two interpreters' filters cannot be compared (`FIND_EDGES` = the
  3x3 centre-8 kernel on luma, clipped; it reproduces the numbers quoted for `-8` to 1-2% - this tick reads `-8` at
  luma mean **-1.528**, contrast **x0.9044**, energy **x1.3278** against the earlier **-1.39 / x0.9101 / x1.3148**):
  large **+0.224 / x0.9661 / x1.1959** with MAD rgb 6.77 / 6.21 / 5.75, small **-1.528 / x0.9044 / x1.3278** with
  MAD 2.84 / 4.23 / 3.55 - the large model barely moves tone, keeps 97% of the contrast and adds 20% edge energy,
  the small one darkens 1.5 levels, flattens contrast 10% and adds 33%. The 8x8 tile map names the difference: the
  small model's top tiles are all border and low-detail background (col 0/1, rows 5-7:
  **4.179 / 2.766 / 2.134 / 1.959 / 1.881 / 1.753**) with the named face tiles at col 5 reading **~1.05**, while the
  large model's top tiles are the face column (col 4, x1280-1600: **1.372-1.582**, **1.979** at row 7) over a flat
  **1.05-1.12** background. That is the item's first branch, and it is a finding about the derivation: at 31 blocks
  the pass keeps the tone-and-weak-edge transform and loses the selective facial texture. No timing is quoted (the
  request forbids one and 3 frames is no sample), and nothing is queued off it - the large model is the dearer pass
  on this card, so **which network ships is a quality-against-frame-rate call for the developer**, and `runs/next.md`
  holds no live work item until one is written.

* learned: the publish-work switch reads clean at the shipping shape - the artifact comes back **1920x1080
  RGBA** (colortype 6, 2,615,161 bytes, sha256 `190e480a`), the same work-size blob the pipe pair published,
  so the switch takes through `/dev/shm` and its price is small: the worker's steady `readback` 2.9-5.6 ms and
  `reply` 0.8-3.3 ms sit at or just below the 3.3-5.6 / 1.7-3.0 window (`r2026-11-11-1-ship-frame`) (2026-12-08
  tick, read of `r2026-12-08-8-pub-shm-1440p`, exit **0** after 18.2 s, entry `minimal-small`, 300 frames,
  `r2026-12-08-3-ship-derived`'s argv character for character plus `--publish-work --save-after
  small-pub-work-1440p.png`, worker stamped patch `747d6b5a6d98` at port `9d08f41` **in sync**, model line
  `/opt/neuralscreen/model-small`, policy `c16aec89f048`, repo `2b78245` (+81 uncommitted)). All four checks
  pass as written: the artifact is the work shape and not `7e6e13de`, the stamp is in sync, `idle_waited_s`
  **0.0** with `gpu_before` WARN (util 14% of the 25% bar) and `gpu_after` WARN (6%), so the frame may be
  quoted - median **36.6 ms / 27.3 fps steady** (headline 18.2, mean 54.3 ms, whose whole gap is frame 0's
  4628.5 ms recv warm-up). That median is **not** a price of the switch: it is one run with no off half on
  this id, 4-9 ms above the 26.9-32.7 band of the five earlier shipping samples on identical argv, and the
  switch's own best case is the 1.7 -> 3.7 ms display upload it halves, so nothing under ~2 ms is readable
  here anyway. Stage split on the steady frames: capture 8.9 mean / send 3.9 / recv 39.2 (copy 1.9, waiting
  37.3) / display 2.2, with the usual out-of-warm-up capture one-off **50.3 ms at frame 131** that does not
  enter the median. NOT verified: no device here, nothing was re-timed, and the off half that would make the
  median a delta is not in this run - the byte-exact `7e6e13de` route stays available by re-running without
  the flag, which is the trade the decision accepted.

* learned: the publish-work decision is taken and the run that prices it is queued, so nothing is owed
  here but the reading (2026-12-08 tick). The developer said yes; the request sits at
  `runs/queue/r2026-12-08-8-pub-shm-1440p.json` (commit `2b78245`) as `r2026-12-08-3-ship-derived`'s argv
  character for character plus `--publish-work`, entry `minimal-small`, 900 s, `--save-after
  small-pub-work-1440p.png`. **The trade the yes accepts is the measured one, and it is a trade in the
  artifact's role and not in the picture**: at `--work-scale 0.75` the network already runs at
  1920x1080, so the default 2560x1440 output is the port's own bilinear upscale of that composite and
  the switch only moves which bilinear does the stretch - MAD **0.193 / 255**, max difference **0.5
  levels**, **0.00%** of pixels moved >2, against the byte-exact `7e6e13de` blob, and that is the kernel
  the client present uses (`minimal/display.py`: `SDL_HINT_RENDER_SCALE_QUALITY linear` with
  `SDL_RenderSetLogicalSize`, a plain `SDL_RenderCopy` stretch). What stops being byte-exact is the
  saved PNG, not the visible frame - so the byte-for-byte verification route is what is traded, which is
  why it stays available by re-running without the flag. The reading owed is the switched half of the
  pair: the worker's `readback` / `reply` terms against **3.3-5.6 / 1.7-3.0 ms**
  (`r2026-11-11-1-ship-frame`), the artifact at 1920x1080 RGBA (`190e480a`, not `7e6e13de`) as the proof
  the switch took, and the frame median only on a `idle_waited_s` of 0.0. NOT verified: one frame of one
  clip, no device here, and the bilinear compared above is my own against the port's resize shader rather
  than the client's SDL filter on real hardware - both are bilinear with texel-centre mapping, but the
  residual could differ in the last level.

* learned: the 720p pass is its dispatches and this run cannot price it against 1080p - the small graph
  reads `total 4.772 ms (sum of per-dispatch spans, 1280x720), 125 dispatches` with `production schedule
  (counter chaining): 125 dispatches, GPU 5.007 ms`, so X sits 0.235 ms above T on the same 125 dispatches
  and the barrier route is not the ~2.5x; ~38 us a dispatch against the fixed-cost probe's **0.412 ms**
  (1.03 us each) leaves ~4.6 ms of kernel execution, i.e. at this size the pass is dispatch execution and
  not launch overhead. Set beside the client's **6.83 ms mean** for the same work
  (`r2026-12-08-6-ws-payload-720p`) the pass accounts for 5.0 of it and ~1.8 ms is the worker's own
  composite/readback, so the client path is faithful to within that copy work - and the shipping 1440p
  frame's remaining lever is those frame-sized copies, not the network. **The cross-run 3.438 / 3.538
  comparison is void by the item's own rule**: `idle_waited_s` is **15.0** (`gpu_before` WARN at 23% of the
  25% bar only after waiting 15 s) and `gpu_after` BUSY 61%, so the 4.772 is quoted against nothing older -
  and it sits *above* the 1080p total, which no pixel scaling can produce, so the difference is card state
  and not the pass. The build is right: the stage table prints the derived 31 blocks with `post` at 30 and
  the `400 trivial dispatches + barriers` line at 0.412 ms is inside the usual 0.406-0.421 window (2026-12-08
  tick, read of `r2026-12-08-7-profile-small-720p`, exit **0** after 4.1 s, entry `port-profile-small`,
  `bash tools/port_profile.sh 1280 720`, model `/opt/neuralscreen/model-small`, policy `c16aec89f048`). NOT
  verified: no device here, so nothing was re-timed, and the 1.8 ms residue is X subtracted from a mean
  rather than a measured stage.

* learned: quartering the frame moves the frame by **9.5 ms** and the residue is not handoff - 720p output
  reads median **13.5 ms / 73.9 fps steady** (headline 34.5, mean 28.3 ms, whose whole gap from the median is
  frame 0's 4060.4 ms recv) against the ladder's **23.0** at 2560x1440, so the answer sits between the item's
  two branches: not the ~10 ms that would make the frame purely payload-bound, and not the ~19 ms that would
  make it round-trip latency (2026-12-08 tick, read of `r2026-12-08-6-ws-payload-720p`, exit **0** after 9.4 s,
  entry `minimal-small`, `--source video --input-video fixtures/stream-1440p-2s.mp4 --size 1280x720
  --work-scale 1.0 --headless --frames 300 --shm --worker-log`, worker stamped patch `747d6b5a6d98` at port
  `9d08f41` **in sync**, model `/opt/neuralscreen/model-small`, policy `c16aec89f048`, repo `4cd1e7e`
  (+81 uncommitted)). **The frame is exactly its stages at this size**: capture median **6.0** (spread
  4.7 / 6.0 / 52.7 at frame 263), send **1.1** (0.6 / 1.1 / 3.7 at frame 87), recv **6.3** (5.1 / 6.3 / 4060.4
  at frame 0, the warm-up), display **0.0**, and 6.0 + 1.1 + 6.3 = 13.4 against the 13.5 median, so no queue
  or handoff term is hiding between the stage lines. **The client's wait tracks the worker's own line at both
  sizes** - recv median 6.3 against the worker's **6.83 ms mean** here, 22.1 against 20.23 in
  `r2026-11-11-1-ship-frame` - so the transport adds ~0-2 ms and the frame is the worker plus capture plus
  send; the 9.5 ms therefore belongs to the pass (~7 ms of it, the worker's own mean falling 13.84 -> 6.83)
  and to the frame-sized copies, and the item above reads the pass half. Both one-offs are outside the
  warm-up and neither enters the median: capture 52.7 ms at frame 263 (the frame-43/87/131/263 shape the
  1440p runs carry) and send 3.7 ms at frame 87. NOT quoted as a price: `idle_waited_s` is **30.0** here
  against **0.0** on both ladder halves (`gpu_before` WARN 15% of the 25% bar only after waiting 30 s,
  `gpu_after` BUSY 37%), so 23.0 -> 13.5 is a direction and not a measured step, and the ladder printed its
  stage figures as means where these are medians, so no stage delta crosses the two runs.

* learned: the work-scale ladder is **flat** - 1280x720 work reads median **22.9 ms / 43.6 fps** and
  2560x1440 work **23.0 ms / 43.4 fps**, so 4x the network area buys **0.1 ms** of frame and the frame is
  overhead-bound, not dispatch-bound: the worker's own mean only moves **11.83 -> 13.84 ms** and its
  `network+composite` 6.0-8.3 -> 7.7-11.9 while the whole per-frame cost stays at 23, and the client's own
  terms do not move either (capture 9.2 against 8.5, send 3.3 on both, recv 25.1 against 27.6, display 0.0)
  (2026-12-08 tick, read of `r2026-12-08-4-ws-ladder-05` and `r2026-12-08-5-ws-ladder-10`, both exit **0**
  after 12.2 s / 13.4 s, entry `minimal-small`, `--source video --input-video
  fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.5|1.0 --headless --frames 300 --shm
  --worker-log`, worker stamped patch `747d6b5a6d98` at port `9d08f41` **in sync** on both, model line
  `/opt/neuralscreen/model-small`, policy `c16aec89f048`, `idle_waited_s` 0.0 on both, `gpu_before` WARN
  at util 12% / 23% of the 25% bar, `gpu_after` BUSY 41% / 51%). **The 0.75 rung is not part of that
  reading**: it sits at 31.4 ms (`r2026-12-08-3-ship-derived`) - 8.4 ms above both its neighbours, which
  work scale cannot do - and the record already holds 26.9 / 27.0 / 31.4 / 32.7 ms on identical argv and
  one binary, so the middle rung is a card-state sample and this ladder is two points, not a slope. No
  work-scale change is warranted and none was made: 0.75 buys nothing measurable at the 23 ms level and 1.0
  is not slower here, so the setting stays at 0.75 where the quality reference sits. Neither run prints a
  dispatch line - `serve frame N` is the only per-frame output on the client path, and the dispatch table
  belongs to `port-profile` - so the slope is read against the worker's stage split, not against
  dispatches. This also parts company with the 2026-11-10 large-network curve (32.9 / 24.1 / 31.3 ms at
  1.0 / 0.75 / 0.5), which is a different model on a different patch: on `model-small` the work area is not
  the lever. NOT verified: no device here, so nothing was re-timed this tick, the two 23 ms samples were
  taken in a BUSY-after shape (both, identically, so they compare with each other and not with the record's
  26.9-32.7 band), and the split between round-trip latency and payload is the item above.

* learned: the shipping client path now serves the derived 31-block schedule and publishes the same bytes -
  the artifact is **2560x1440 RGBA** (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`), byte-identical to the
  blob all seven earlier shipping samples published, so the derived loader moves no pixel (2026-12-08 tick,
  read of `r2026-12-08-3-ship-derived`, exit **0** after 16.2 s, entry `minimal-small`, 300 frames,
  `--source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.75 --headless
  --shm --worker-log --save-after small-ship-derived-after.png`, worker stamped patch `747d6b5a6d98` at port
  `9d08f41` **in sync**, model line `/opt/neuralscreen/model-small`, policy `c16aec89f048`, repo `923de60`
  (+80 uncommitted)). The frame reads median **31.4 ms / 31.9 fps steady** (headline 21.61, mean 45.6 ms - the
  3859.5 ms recv max is frame 0's warm-up), the fourth member of 26.9 / 27.0 / 32.7 and quoted as no delta:
  the frame's scatter is 5.8 ms and this week's two profile samples of one binary differ by 36%. Beside it the
  worker's own `input stream closed` mean is **19.75 ms**, recv spread median **20.8** against mean 34.3 (the
  warm-up again), send spread median **2.3**, display **2.9** mean, capture spread median **5.1** with a
  39.7 ms max at frame 263 - this shape's usual out-of-warm-up one-off, and it does not enter the median. Gate
  passes and nothing is gated: `gpu_before` WARN (13% of the 25% bar), `gpu_after` WARN (4%), `idle_waited_s`
  0.0. So the client path that ships is verified end to end on the derived schedule by bytes and timed once;
  what it does not settle is the box's own scatter, which no reading on this card can. NOT verified: no device
  here, so nothing was re-timed this tick and the derivation's label/timing questions stay with the profile runs.

* learned: the repeat landed at **8.276 ms** with the production schedule at **4.983 ms** - outside both of
  the item's branches - and the card, not the binary, is what moved: one cut now has two samples reading
  125 dispatches at 10.372 / 7.794 (`r2026-12-08-1`) and 8.276 / 4.983 (`r2026-12-08-2`), a 36% spread on X,
  so no profile reading on this box can attribute the 3.438 / 3.538 baseline to the older binary or to a slow
  card (2026-12-08 tick, read of `r2026-12-08-2-profile-small-1080p`, exit **0** after 4.6 s, entry
  `port-profile-small`, `bash tools/port_profile.sh 1920 1080`, policy `c16aec89f048`, `gpu_before` WARN 21%
  **after waiting 30 s**, `idle_waited_s` 30.0, `gpu_after` **BUSY [util 49% of the 25% bar]**). The item's
  comparison against 3.438 / 3.538 is not allowed (`gpu_after` is BUSY), and its intra-run substitute reads
  T - X = **3.29 ms** where the baseline run read X 0.1 ms *above* T - 125 barrier round-trips waiting 26 us
  each on a card that was still working, which is the contended shape and not a cost the baseline showed. The
  label answer is unchanged and this run agrees with it: `post` at 30 printed as `block 30 c32`, no `block 70`
  in the table, and the per-stage table is the derived 31-block shape (blocks 0-29, `vit` 11-18, projection
  rows at their derived indices). The card evidence is in that same run and this tick read it: its stdout's
  first timed line, right after `maxComputeSharedMemorySize` and before the schedule, is `400 trivial
  dispatches + barriers: 0.383 ms (0.96 us each)` - the fixed-cost probe - and 0.383 sits 0.023 ms *below*
  the usual 0.406-0.421 window, i.e. faster than baseline rather than contended (inference from the probe,
  not a separate measurement). What reads BUSY is the runner's after-probe (49% here against 51% and 63% on
  the two earlier samples), and it fires on the run's own tail. No further profile repeat is queued: a
  third sample cannot separate 3.4 from 5.0 when two samples of one binary differ by 2.8 ms.

* learned: the fixed-cost probe was never missing - it prints in every `port-profile` run, and
  `r2026-12-08-2-profile-small-1080p` reads **0.383 ms** (0.96 us per trivial dispatch), so there is nothing
  to restore and that item is retired (2026-12-08 tick, read of that run's `stdout.log` on the results
  branch). Why the previous tick called it absent: the printed wording is `400 trivial dispatches +
  barriers`, which carries neither "probe" nor "fixed-cost", so grepping `tools/port_profile.sh` and the
  patch for those two words returns nothing while the line sits in the run's own log. It is not in the
  patch because it is in the port tree's base commit: `src/main.cpp`'s `runProfile` runs the 400-dispatch
  block at the top of the timed section, above the patch's first `runProfile` hunk (old line 677), so it
  comes from `9d08f41` and every build from the patch carries it - odl-src's working `src/main.cpp` has it
  at lines 662-680, and it was never removed by any of the chainMask or schedule cuts. Consequence for
  reading the plan: this is the same line older items called "the fixed-cost probe reads 0.411 ms for 400
  trivial dispatches + barriers", so every past sample's card check is on this wording and no run needs a
  fresh probe.

* learned: the newest cut is on the card and it prints the derived post label - `block 30 c32` at 1.154 ms
  with no `block 70` anywhere in the stage table, so the 31-block small graph's post block is now labelled
  from its own index and the label question `r2026-12-04d` left open is closed (2026-12-08 tick, read of
  `r2026-12-08-0-build` and `r2026-12-08-1-profile-small-1080p`, both exit **0** after 11.6 s / 5.1 s,
  entries `port-build` / `port-profile-small`, build stamped patch `747d6b5a6d98` at port `9d08f41` **in
  sync** - that commit is the amended odl-src one whose patch file hashes to `5e18ba857919` - 17 shader
  modules / 78 PTX kernels, policy `c16aec89f048`). The profile reads 125 dispatches, `total 10.372 ms
  (sum of per-dispatch spans, 1920x1080)` and `production schedule (counter chaining): 125 dispatches,
  GPU 7.794 ms`, all **quoted nowhere**: `gpu_after` is **BUSY [util 63% of the 25% bar]** where the item
  requires not BUSY, `gpu_before` WARN (5%), `idle_waited_s` 0.0, and the table is ~3x the 3.438 / 3.538
  sample (`block32_ptx 34560w f74` 1.184 against 0.352, `ffn_ptx 8640x256 e8 r4` 0.473 against ~0.15) -
  the same shape `r2026-12-04d` wore at 10.165 / 6.846 with BUSY 51%, so two builds and two runs agree to
  ~2% at a scale that is not baseline, which is why one repeat is queued above rather than a fourth
  interpretation. The stage table is otherwise the derived small graph shape for shape: blocks 0-29, `vit`
  at 11-18, `transition-38-39`-style projection rows at their derived indices, post at 30. NOT verified:
  no device here; whether the after-BUSY is the 5 s run's own tail or a persistently contended card is
  what the repeat has to separate.

* learned: the derived small graph did reach the card, but the binary that ran it is an earlier cut of the
  same commit - the post block still prints `block 70 c32` where main's patch prints `block 30 c32`, and
  the patch that fixes it has never been built (2026-12-08 tick, read of `r2026-12-04d-profile-small-1080p`,
  exit **0** after 5.1 s, entry `port-profile-small`, `bash tools/port_profile.sh 1920 1080`, policy
  `c16aec89f048`, model line `/opt/neuralscreen/model-small`). The earlier attempt `r2026-12-04c` died with
  `error: vkEnumeratePhysicalDevices(instance_, &count, nullptr) failed: -3` and never enumerated the card,
  so this repeat answered the only open question it could have: the profile runs, and it printed
  `125 dispatches` with a genuinely derived stage table - blocks 0-29, `vit` at 11-18, and exactly the
  transitions the 31-block schedule names - which is the small graph and not the 71-block one. **What the
  run says the box is running is the finding, and it is a label**: `experiments/opendlss_port/linux-port.patch`
  on main replaces `kernels_.setStageLabel("block 70 c32")` with
  `kernels_.setStageLabel("block " + std::to_string(post) + " c32")` and takes the post tensor from
  `schedule_.stage("post").first`, so a binary built from that patch labels this model's post block
  `block 30 c32`; this one labels it `block 70`. Since the derived vit range and the derived block loops are
  in the same table, the build is an intermediate cut of the derivation commit and not the pre-derivation
  code (which would have walked 71 blocks). The patch file on main hashes to **5e18ba857919**
  (`sha256sum experiments/opendlss_port/linux-port.patch`), and no `port-build` has run since that re-cut,
  which is why the item above builds before it reads. **The timings are void and are compared nowhere**:
  `total 10.165 ms (sum of per-dispatch spans, 1920x1080), 125 dispatches` and `production schedule
  (counter chaining): 125 dispatches, GPU 6.846 ms` against `r2026-11-11-3-profile-small-1080p`'s
  3.438 / 3.538 on the same 125 dispatches, with every row ~3.3x (`block32_ptx 34560w f74` 1.162 against
  0.352, `ffn_ptx 8640x256 e8 r4` 0.464 against 0.144-ish scale) while the fixed-cost probe holds at
  **0.408 ms** - and the gate is the contended-card signature: `gpu_before` WARN only `after waiting 75s`,
  `gpu_after` **BUSY [util 51% of the 25% bar]**, so neither T nor X is a sample. The post block's own
  span reads 1.133 ms (`block32_ptx 34945w f48`), second only to `block 0`'s 1.162, which scales with the
  rest and says nothing about the label question. NOT verified: no device here, so nothing was built or
  re-timed this tick, and the 3.3x is attributed to the card by the probe plus the gate, not proven.

* learned: the schedule pair read exactly the strings it predicted, both halves, so the derived loader is on
  the box and the small network's block count and stage table now come from the model itself (2026-12-04b
  tick, read of `r2026-12-04b-schedule-small` and `-schedule-large`, both exit **0** after 0.1 s / 0.0 s,
  entry `port-schedule`, policy `c16aec89f048`, no GPU work so no gate). Small printed
  `schedule: ok (31 blocks, every block in one stage, no reference for this model's size)` with
  `post` at block 30 and `vit` 11-18; large printed
  `schedule: ok (71 blocks, every block in one stage, the table equals the ranges the port shipped)` with
  `post` at block 70 and `transition-38-39` at 39 - the second is the control for the reader, and it passed,
  so the 31 is a reading of the model and not a printer that dropped rows. The stage tables agree shape for
  shape (pre, five encoder levels, vit, projection, four decoder splits, post), which is what one derivation
  code path should do to two models of the same architecture at different depth. The next step the retired
  item named is queued above on a fresh id rather than assumed: `port-profile-small` has never been run on
  this build, and the manifest printer is not the GPU. NOT verified: no device here, so nothing has been
  built or timed this tick.

* learned: the small-network loader is built and re-cut - the block count and the stage table both
  come from the model's own block signatures now, so a 31-block model derives a 31-block schedule
  (2026-12-04 tick, code change - no device here, nothing built or timed). What moved:
  `src/nr_graph.h`'s `blockCount_` default 71 -> 0, set from `model.blockCount()` in the
  constructor; `Graph` builds `schedule_ = deriveSchedule(model.blockSignatures())`;
  `src/nr_schedule.h`/`.cpp` classify each block by its layer byte lengths and walk encoder
  levels, the ViT, the projection and the decoder from that table, and the projection stage is
  named from its own block index (`transition-<first-1>-<first>`, still `transition-38-39` for the
  71-block network) with `nr_graph.cpp` looking it up by `ofKind(StageKind::Projection, 512)`
  rather than a literal name; `src/main.cpp` prints the derived table in `runProfile` before
  anything is timed and keeps `kReference71` as the 71-only reference `schedule --check` still
  compares against. odl-src's one commit amended (`58e98d8` -> `747d6b5`), patch re-cut
  `58e98d824bce` -> `5e18ba857919`; suite **604 passed / 9 failed / 38 skipped**, the same nine
  libGL/SDL2 environment failures. NOT verified: `volk.h` is absent on this box, so g++ stopped at
  the first include and the change has never been compiled; the owed reading is the item above.

* learned: the shm publish-work pair's artifacts pass exactly a second time and its timings are void again, so
  the switch's price through /dev/shm is closed as unreadable on this card and no fourth pair is queued (2026-11-23
  tick, read of `r2026-11-11-14-0-pub-shm-on` and `-14-1-pub-shm-off`, both exit 0 after 16.5 s / 33.7 s, entry
  `minimal-small`, worker stamped patch `58e98d824bce` at port `9d08f41` **in sync** on both, policy
  `92cc2c01922f`, repo `051c131`). **The artifact check passes on both halves, byte for byte**: the on artifact
  `small-pub-shm14-on-after.png` is **1920x1080 RGBA** (colortype 6, 2,615,161 bytes, sha256 `190e480a`) - the shm
  OUTS section really is work-sized (8.3 MB, its banner printing `pixel channel open (1920x1080, 8.3 MB)` and
  `mid-frame channel open (8.3 MB)`) - and the off artifact is **2560x1440 RGBA** (3,494,079 bytes, sha256
  `7e6e13de`), byte-identical to the blob every shipping sample publishes, so the default path is untouched and
  the switch publishes one image on both transports. **Clause (3) voids both timings**: `idle_waited_s` reads
  **15.0** on the on half and **75.0** on the off, and the card moved between them - `gpu_before` WARN at util 24%
  / 22% of the 25% bar, `gpu_after` WARN 7% on the on half against **BUSY 29%** on the off - so the medians (on
  **34.8 ms / 28.8 fps steady**, off **75.1 ms / 13.3 fps**, worker means 19.47 against 36.59 ms) are recorded as
  mechanism, quoted nowhere as a price of the switch. This is the item's own retirement branch: the frame's
  scatter is 5.8 ms across three identical samples while the switch's effect is the client's display upload
  halving (1.7 against 3.7 ms), so a delta under ~2 ms cannot be read at this instrument and the fourth pair would
  not read it either. What stands on the record: the switch is verified end to end on both transports by bytes,
  and its cost remains unread - a card with `idle_waited_s` 0.0 on both halves of a pair is the only thing that
  would change that. NOT verified: no device here, so nothing was re-timed this tick.

* learned: the shm publish-work pair's artifacts pass on the shipping route and its timings are void - the
  switch takes end to end through /dev/shm, and the pair's idle waits leave the price unread (2026-11-23
  tick, read of `r2026-11-11-13-0-pub-shm-on` and `-13-1-pub-shm-off`, both exit 0 after 16.5 s / 18.1 s,
  entry `minimal-small`, worker stamped patch `58e98d824bce` at port `9d08f41` **in sync** on both, policy
  `92cc2c01922f`, results commits `93d716b` / `f63caf2` at 19:27Z / 19:29Z today, the two halves two
  minutes apart). **The artifact check passes on both halves**: `small-pub-shm-on-after.png` is
  **1920x1080 RGBA** (colortype 6, 2,615,161 bytes, sha256 `190e480a`), with the worker's own channel lines
  reading `pixel channel open (1920x1080, 8.3 MB)` and `mid-frame channel open (8.3 MB)` where the control
  opens 14.7 MB - the first shm run whose OUTS section is work-sized - and that image is **byte-identical
  to the pipe pair's on artifact** (`190e480a`), so the switch publishes one image on both transports;
  `small-pub-shm-off-after.png` is **2560x1440 RGBA** (3,494,079 bytes, sha256 `7e6e13de`), byte-identical
  to the blob every shipping sample published, so the default path is untouched. **Clause (3) voids both
  timings**: `gpu_before` WARN on both (8% and 13% of the 25% bar, `DyingLightGame` resident at 316.0 MiB
  and not contending), but `idle_waited_s` **195.0** / **30.0** - the halves sat in different card states -
  so the medians (on **33.6 ms / 29.8 fps steady**, off **36.6 ms / 27.3 fps**) are quoted nowhere as a
  price of the switch. Recorded as mechanism and not as a measurement: the client's display uploaded half
  the pixels, **1.7 ms against 3.7**, and the recv copy read **1.6 against 2.4**, while the worker's
  `input stream closed` mean is 19.47 against 21.46 ms. A fresh pair is queued above because the shipping
  route's price is still unread; the frame's 5.8 ms scatter is why that is the last attempt. NOT verified:
  no device here, so nothing was re-timed.

* learned: the pipe publish-work pair's artifacts pass exactly and its medians are void - the client
  fix works, the switch takes, and the card was held by a game on both halves (2026-11-23 tick, read of
  `r2026-11-11-12-0-pub-pipe-on` and `-12-1-pub-pipe-off`, both exit 0 after 46.7 s / 39.7 s, entry
  `minimal-small`, worker stamped patch `58e98d824bce` at port `9d08f41` **in sync** on both, policy
  `92cc2c01922f`). **The artifact check passes on both halves**: `small-pub-pipe-on-b-after.png` is
  **1920x1080 RGBA** (colortype 6, 2,615,161 bytes, sha256 `190e480a`) - the published image really is
  the work-size one, where `r2026-11-11-11-0`'s switched half died exit 3 with no artifact at all - and
  `small-pub-pipe-off-b-after.png` is **2560x1440 RGBA** (colortype 6, 3,494,079 bytes, sha256
  `7e6e13de`), byte-identical to the blob every shipping sample publishes, so the default path is
  untouched. The arming move after `Worker.start()` is therefore correct on the pipe, and the worker
  took the switch: its banner prints the publish-work line naming 1920x1080. **Clause (3) voids both
  timings**: `gpu_before` BUSY on the on half (util 75% of the 25% bar) and on the off half (99%), with
  `DyingLightGame_TheBeast_x64_rwdi.exe` resident at 6.5 GB pid 112259, and `idle_waited_s` 297.0 /
  297.6 - the day's card was the game's, so nothing is compared and the two medians (on 73.4 ms /
  13.6 fps steady, off 89.0 ms / 11.2 fps; worker means 37.43 against 47.23 ms) are quoted nowhere as
  a reading of the switch. The shm pair `r2026-11-11-13-0` / `-1` was queued at 03:48Z today, after
  these two, and is still unread; the item above stands until it lands on an idle card. NOT verified:
  no device here, so nothing was re-timed and the pipe pair has no usable frame number.

* learned: the shared-memory OUTS section now opens at the work size when `--publish-work` is on
  (`minimal/worker.py` `_open_shared_channels`, with `Worker.publish_work` set from `Pipeline.__init__`
  in `minimal/loop.py`, which now assigns `self.publish_work` before constructing the worker). Both
  branches are covered by `tests/test_worker_shm_output.py`; suite 9 failed / 604 passed, the same
  nine libGL/SDL2 environment failures. The shm route has no measurement run yet — the queued
  `r2026-11-11-12-0/1-pub-pipe-*` pair is the pipe route only.

* learned: the pipe's publish-work arming moved into `Pipeline.run` after `self.worker.start()`
  (`minimal/loop.py`), with two regression tests in `tests/test_pipeline_mock.py`; suite 9 failed /
  602 passed, the same nine libGL/SDL2 environment failures. The pipe route can now read a work-size
  reply; the shared-memory route still opens its OUTS section at the frame size in `minimal/worker.py:365`
  and stays unread until an item names that file.

* learned: the pipe publish-work pair is queued on the fixed client as `r2026-11-11-12-0-pub-pipe-on`
  and `r2026-11-11-12-1-pub-pipe-off`, both `minimal-small` at 2560x1440, work scale 0.75, `--no-shm`,
  300 headless frames, one variable apart (`--publish-work`). The plan's "port-profile 2560 1440"
  wording was read as the client pipe route, because the arming fix lives in `minimal/loop.py` and the
  port-profile tool does not carry a client or a `--publish-work` flag. The pair's read is owed: the
  on run's artifact must be 1920x1080 RGBA and the off run's 2560x1440, byte-identical to the
  7e6e13de blob, with medians and spreads quoted against each other only.

* learned: the chainMask-0 pair read clean and chaining's cost is size-dependent - chaining is the
  wrong route at the shipping size, but the small size is genuinely cheaper chained and the pair's
  own conditional fired (2026-11-10 tick, read of `r2026-11-10-14-gap3-1-1440p` and `-2-720p`, both
  exit 0 after 5.8 s / 4.9 s, entry `port-profile 2560 1440` / `1280 720`, on the binary
  `r2026-11-10-14-gap3-0-build` stamped **in sync** at patch `5c075a8a7bfb`, port `9d08f41`, 17 shader
  modules / 78 PTX kernels, policy `92cc2c01922f`). **1440p answers the first question**: chainMask 0
  reads `total 9.436 ms (sum of per-dispatch spans, 2560x1440), 249 dispatches, a barrier after every
  launch` and `production schedule (counter chaining): 249 dispatches, GPU 9.041 ms (min of 7, same
  graph and size, no client in the loop)`, so X falls below T and the c32 chain was the last of the
  penalty - the whole ladder for that size is now on the record (X **9.041** at chainMask 0, **9.525**
  at 2, **10.074** at 3, T 9.38-9.44 in all three, 249 dispatches each), so chaining is the dearer
  route at 2560x1440 whichever chains it takes, and the counter waits are what cost, not the barriers
  it removes. Gate: `gpu_before` WARN (util 3%), `gpu_after` BUSY (26%), `idle_waited_s` 0.0 - the
  before-gate passes and the comparison is intra-run, so the after-BUSY is recorded rather than
  disqualifying (the chainMask-2 1440p sample wore the same shape at 34%); the fixed-cost probe reads
  **0.410 ms**, inside the usual 0.406-0.421 window. **720p answers the second, and the saving is
  real**: chains off reads `total 3.385 ms (sum of per-dispatch spans, 1280x720), 249 dispatches, a
  barrier after every launch` and `GPU 3.558 ms` where chaining fully on read T 3.393 / X 3.277
  (`r2026-11-10-11-gap-720p`), so the small size is **0.281 ms cheaper chained** - 2.4x the 0.116 ms
  the item was checking, and this is the first clean chainMask-0 sample at that size (gate: WARN
  before util 0%, WARN after 6%, `idle_waited_s` 0.0, probe 0.412, 249 dispatches). So the item's
  conditional - chaining cheaper at either size - fired on the 720p half, and the move it authorises
  was made: `src/nr_graph.cpp`'s `chainMask` default **0 -> 2** in
  `experiments/opendlss_port/linux-port.patch` (odl-src's one commit amended, `5c075a8` -> `e7bdcb5`,
  patch re-cut `5c075a8a7bfb` -> `e7bdcb5ee877`, and the comment above the line now carries all three
  1440p samples and both 720p ones), suite **598 passed / 9 failed / 38 skipped**, the same nine
  libGL/SDL2 environment failures this box always has. Why 2 and not 3: 0 is right at 1440p and wrong
  at 720p, and the shipping pass runs the network at 0.75 of the output size - 1080p for a 1440p
  output, the one size between them - so the default keeps the c32 chain, which is also the value the
  void 720p sample needed, while that size is read rather than settling on either endpoint. NOT
  verified: no device here, so chainMask 2 has not been timed; the c32 chain alone is still unread at
  720p and is unread at 1080p at any setting.

* learned: the c32 chain carries none of the 720p win and chaining is the dearer route at both sizes the
  port ships, so the default goes back to chains off (2026-11-10 tick, read of
  `r2026-11-10-15-gap4-1-1080p` and `-2-720p`, both exit 0 after 4.4 s / 3.9 s, entry `port-profile 1920
  1080` / `1280 720`, on the binary `r2026-11-10-15-gap4-0-build` stamped **in sync** at patch
  `e7bdcb5ee877`, port `9d08f41`, 17 shader modules / 78 PTX kernels, policy `92cc2c01922f`). **720p
  answers the first question, and the answer is no**: with the c32 chain alone the production schedule
  reads `GPU 3.545 ms (min of 7, same graph and size, no client in the loop)` against its own barrier
  total's `3.388 ms (sum of per-dispatch spans, 1280x720), 249 dispatches, a barrier after every
  launch` - the chains-off value 3.558 (`r2026-11-10-14-gap3-2-720p`) is 0.013 ms away and chaining
  fully on 3.277 (`r2026-11-10-11-gap-720p`) is 0.268 ms away - so the 0.281 ms at that size is the
  expert chain's and the c32 chain carries none of it. **1080p answers the second**: the same two lines
  read `total 6.385 ms (sum of per-dispatch spans, 1920x1080), 249 dispatches, a barrier after every
  launch` and `production schedule (counter chaining): 249 dispatches, GPU 9.240 ms (min of 7, same
  graph and size, no client in the loop)`, so X sits **2.855 ms above T** at the size the port ships
  the network at (0.75 of a 1440p output). One flag of record, and it is why the number is read as
  chaining and not as the c32 chain's own cost: 9.240 is where the *1440p* c32 sample sits (9.525), not
  where its own barrier total does, i.e. a gap 20x the same chain's 0.128 ms at 2560x1440
  (`r2026-11-10-13-gap2-1-1440p`) and 0.157 ms at 1280x720. Gate: `gpu_before` WARN (util 16%),
  `gpu_after` BUSY (50%), `idle_waited_s` 0.0 on the 1080p half and WARN (24%) / BUSY (47%) / 0.0 on
  the 720p half, so the before-gate passes on both and each comparison is intra-run; the fixed-cost
  probe reads **0.411 ms** on both halves, inside the usual 0.406-0.421 window, and the 1080p barrier
  table is at baseline scale (`block32_ptx 34560w f74` 0.353 against 0.351, `ffn_ptx 8640x256 e8 r4`
  0.610 against 0.613). The move those two readings authorise was made: `src/nr_graph.cpp`'s
  `chainMask` default **2 -> 0** in `experiments/opendlss_port/linux-port.patch` (odl-src's one commit
  amended, `e7bdcb5` -> `e2c9ae6`, patch re-cut `e7bdcb5ee877` -> `e2c9ae674997`, and the comment above
  the line now carries the 1080p sample and the c32-only 720p one), suite **598 passed / 9 failed / 38
  skipped**, the same nine libGL/SDL2 environment failures this box always has. The ladder the default
  now stands on, all **249** dispatches: 1280x720 3.277 fully on / 3.545 c32 / 3.558 off; 1920x1080
  9.240 c32; 2560x1440 9.041 off / 9.525 c32 / 10.074 fully on. NOT verified: no device here, so the
  new default has not been timed, and the 1080p chains-off control behind it is the item below.

* learned: the chains-off 1080p control landed on a warm card and it closes the last open question -
  the production schedule is at baseline at the shipping size, so the 2.855 ms the c32 sample read
  above its own barrier total was that chain's cost and not `src/nr_schedule.cpp` (2026-11-10 tick,
  read of `r2026-11-10-17-gap6-1-1080p`, exit 0 after 5.6 s, entry `port-profile`, `bash
  tools/port_profile.sh 1920 1080`, 600 s, on the binary `r2026-11-10-16-gap5-0-build` stamped **in
  sync** at patch `e2c9ae674997`, port `9d08f41`, 17 shader modules / 78 PTX kernels, policy
  `92cc2c01922f`). The two lines read `total 6.295 ms (sum of per-dispatch spans, 1920x1080), 249
  dispatches, a barrier after every launch` and `production schedule (counter chaining): 249
  dispatches, GPU 6.534 ms (min of 7, same graph and size, no client in the loop)`, so at chainMask 0
  **X sits 0.239 ms above T** where the same size reads X 2.855 ms above T with the c32 chain
  (`r2026-11-10-15-gap4-1-1080p`) - the item's first branch, X near its own T, and no finding against
  the schedule. The gate passes and the controls hold: `gpu_before` WARN (util 12% of the 25% bar),
  `gpu_after` WARN (util 3%), `idle_waited_s` 0.0, the fixed-cost probe reads **0.410 ms** for 400
  trivial dispatches + barriers, inside the usual 0.406-0.421 window, and the barrier table is at
  baseline scale (`block32_ptx 34560w f74` 0.355 against 0.353, `ffn_ptx 8640x256 e8 r4` 0.608 against
  0.610). The 1920x1080 ladder is now whole at the shipping size, all 249 dispatches: [X] **6.534**
  chains off / **9.240** c32 / **7.164** cold-bound, against barrier totals 6.295 / 6.385 / 17.062
  (cold) - so the chains-off default the earlier ticks settled on the cold bound is confirmed by its
  own warm sample, and the cold `r2026-11-10-16-gap5-1-1080p` number is no longer load-bearing. NOT
  verified: no device here, so nothing was re-timed this tick.

* learned: the shipping configuration re-priced on the binary that ships it reads **32.7 ms / 30.6 fps**
  where the plan's headline says 24.1 / 41.6 - 8.6 ms down on the identical shape, with every stage of the
  frame down, so the sample does not separate the chains-off default from a slower box (2026-11-11 tick,
  read of `r2026-11-11-1-ship-frame`, exit 0 after 17.0 s, entry `minimal-small`, 300 frames, `--source
  video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.75 --headless --shm
  --worker-log --save-after small-ship-after.png`, repo `3b360b2` (+63 uncommitted), worker in sync on
  patch `e2c9ae674997` at port `9d08f41`, policy `92cc2c01922f`). Checks (1) and (4) pass, and (4) passes
  harder than it asked: the banner reads `model /opt/neuralscreen/model-small` with the work-scale line
  naming 1920x1080, the stamp names patch `e2c9ae674997` **in sync**, and `small-ship-after.png` is
  **2560x1440 RGBA** (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`) - **byte-identical to
  `r2026-11-10-6-small-video`'s `small-ws-after.png`**, so the chains-off binary published exactly the
  pixels the chaining-3 binary published and the pass's arithmetic is unchanged. Gate: `gpu_before` WARN
  (util 1% of the 25% bar), `gpu_after` WARN (13%), `idle_waited_s` 0.0, so by the item's own rule the
  sample is comparable and cannot be set aside. (2) the frame, spread beside the median: median **32.7 ms /
  30.6 fps steady** (headline 20.69, mean 47.5 ms inflated by frame 0's 4115.4 ms recv) against 24.1 /
  41.6; capture spread 4.9 median / 39.0 max at frame 43 (the frame-43 one-off the earlier 1440p runs
  carry, and it does not enter the median), send 2.7 median / 6.6 max at frame 0, recv 22.1 median /
  4115.4 max at frame 0 (both maxima the warm-up). (3) the worker's own line: **20.23 ms mean** against
  14.48, its steady state `network+composite` 7.3-9.8 against 5.1-5.7 (frames 119-299 of the old run),
  proxy 2.9-6.7 against 2.5-3.9, readback 3.3-5.6 against 2.7-3.6, reply 1.7-3.0 against 1.2-1.7 - every
  component up, and the client's own stages rose with them (capture median 4.0 -> 4.9, send 2.4 -> 2.7,
  display 2.4 -> 2.9), which `chainMask` cannot touch. So the reading is **inconclusive rather than a
  regression**: it neither shows the chains-off default paying end to end nor refutes it, and the plan's
  headline stands unconfirmed at 32.7 / 30.6 instead of being replaced by a better number. The
  contradiction worth keeping: the whole chainMask ladder was read through `port-profile`'s 71-block large
  network (1920x1080 reads 6.534 chains off / 9.240 c32 / 7.164 cold), while the shipping frame runs
  `model-small` through `minimal-small`, so the lever the default rests on has never been read on the model
  that ships. Two runs are queued in the item below to separate the box from the binary. NOT verified: no
  device here, so nothing was re-timed, and the 24.1 ms baseline is a different day, a different policy
  digest and a different patch.

* learned: the shipping frame's repeat landed between the two numbers and the small network's own ladder point
  came back where the last one was, so the 8.6 ms question belongs to the box and not the binary (2026-11-11 tick,
  read of `r2026-11-11-2-ship-frame-b` and `r2026-11-11-3-profile-small-1080p`, both exit 0 after 14.5 s / 3.9 s,
  entries `minimal-small` / `port-profile-small`, worker stamped patch `e2c9ae674997` at port `9d08f41` **in sync**
  on the frame run, policy `92cc2c01922f` on both). **The repeat is between the two numbers, which is the item's own
  third branch**: on `r2026-11-11-1-ship-frame`'s argv character for character it reads median **27.0 ms / 37.1 fps
  steady** (headline 23.94, mean 40.9 ms = 24.4 fps; the 3889.8 ms recv max is frame 0's warm-up) against -1's
  32.7 / 30.6 and the plan's 24.1 / 41.6 - 5.7 ms apart between two runs of one binary on one argv, so the box is
  not steady enough to carry an 8.6 ms claim, the chains-off default is neither vindicated nor accused, nothing is
  reverted and `chainMask` stays 0. What says it is the box and not the binary: the worker's own `input stream
  closed` line reads **16.20 ms mean** against -1's 20.23, and the client's own stages fell with it (capture spread
  median 4.5 against 4.9, send 2.4 against 2.7, display 2.7 against 2.9, recv split copy 1.6 + waiting 29.1 mean),
  so the whole frame was ~4 ms cheaper - `chainMask` cannot touch capture, send or display. The wobble sits in the
  frame's own spread: capture median 4.5 with a **32.3 ms one-off at frame 131** (outside the warm-up, the
  frame-43/87 shape the 1440p runs carry), send median 2.4, recv median 17.5, both maxima at frame 0. **The small
  network's own ladder point is clean and it agrees**: `bash tools/port_profile.sh 1920 1080` on the small model
  reads `total 3.438 ms (sum of per-dispatch spans, 1920x1080), 125 dispatches, a barrier after every launch` with
  the fixed-cost probe at **0.411 ms** (inside the usual 0.406-0.421 window), 0.008 ms from
  `r2026-11-10-profile-small-c`'s **3.446** - so the port-side pass is the stable instrument in this pair and the
  client-side frame is not; its production-schedule line reads `125 dispatches, GPU 3.538 ms`, i.e. X sits 0.1 ms
  above T at that size, the same direction the 1440p and 1080p large-network samples gave. Gates: frame
  `gpu_before` WARN (16% of the 25% bar) / `gpu_after` WARN (0%) / `idle_waited_s` 0.0, profile WARN (0%) / WARN
  (0%) / 0.0, so both pass. Two gaps of record: the artifact check passes on the frame half - `small-ship-after-b.png`
  is **2560x1440 RGBA** (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`), **byte-identical to -1's
  `small-ship-after.png`**, so the chains-off binary publishes exactly the pixels the chaining-3 binary published -
  and `port-profile`'s output carries no patch stamp at all (only `binary:` / `model:` / `size:`), so the in-sync
  reading above is the frame run's alone and a port-profile run's sync cannot be checked from its own report. The
  small network's 1080p total is quoted as a first reading and not as a delta, as the item said: there is still no
  chaining-3 small-network sample to put beside it. NOT verified: no device here, so nothing was re-timed and the
  frame's spread is two runs, not a distribution.

* learned: the third shipping-frame sample landed on the low edge of the spread - 26.9 ms / 37.1 fps against
  27.0 / 37.1 and 32.7 / 30.6 - so the frame's own scatter is 5.8 ms wide and no chains-off claim may rest on it,
  while the shipping frame's cost re-states from 24.1 / 41.6 to **27.0 ms / 37.1 fps** (2026-11-11 tick, read of
  `r2026-11-11-4-ship-frame-c`, exit 0 after 14.4 s, entry `minimal-small`, 300 frames,
  `r2026-11-11-2-ship-frame-b`'s argv character for character with `--save-after small-ship-after-c.png`, worker
  stamped patch `e2c9ae674997` at port `9d08f41` **in sync**, policy `92cc2c01922f`). **It is the item's first
  branch**: median **26.9 ms / 37.1 fps steady** (headline 24.03, mean 40.8 ms = 24.5 fps; the 3870.1 ms recv max is
  frame 0's warm-up), i.e. 0.1 ms under the window's floor and on -2's side of it, so the frame cannot carry a small
  delta, nothing is reverted and `chainMask` stays 0. What says the wobble is the frame and not the box at large: the
  worker's own `input stream closed` line reads **16.61 ms mean** against -2's 16.20 and -1's 20.23, and the client's
  stages came back at -2's level (capture spread median 4.1 against 4.5, send 2.3 against 2.4, display 2.4 against
  2.7, recv split copy 1.7 + waiting 29.4 mean), with the frame-43 capture one-off **35.2 ms** - the shape the 1440p
  runs carry, outside the warm-up and out of the median. The artifact check passes harder than asked:
  `small-ship-after-c.png` is **2560x1440 RGBA** (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`),
  **byte-identical to both** `r2026-11-11-1-ship-frame`'s `small-ship-after.png` and -2's `small-ship-after-b.png`,
  so the chains-off binary has now published exactly the same pixels three times. Gate: `gpu_before` WARN (util 16%
  of the 25% bar), `gpu_after` WARN (0%), `idle_waited_s` 0.0. Two of three samples agree to 0.1 ms while the port
  pass holds to 0.008 ms across the same pair, so the scatter is the client-side frame and the next reading belongs
  to the worker's own stages - the item below. NOT verified: no device here, so nothing was re-timed and the spread
  is three samples, not a distribution.

* learned: the shipping shape's split puts the whole lumped stage in the network and the composite at nothing -
  Y is flat, so the composite and the work-scale resizes are not the residue, and the port's per-dispatch span
  sum is not the pass's cost through the client (2026-11-11 tick, read of `r2026-11-11-5-ship-split`, exit 0 after
  14.8 s, entry `minimal-small`, 300 frames, `r2026-11-11-4-ship-frame-c`'s argv character for character plus
  `--worker-env DLSS5VK_SERVE_SPLIT=1` and `--save-after small-ship-after-d.png`, worker stamped patch
  `e2c9ae674997` at port `9d08f41` **in sync**, model line on `/opt/neuralscreen/model-small`, policy
  `92cc2c01922f`). **It is the item's X branch**: the worker's own `serve frame N` lines read `network` **9.1 / 9.2 /
  8.4 / 8.2 / 8.2 / 8.4 / 8.5 / 8.5 / 8.5 / 8.6** ms with `composite` **0.5 ms flat** across frames 29 / 59 / 89 /
  119 / 149 / 179 / 209 / 239 / 269 / 299 (frames 0-2 are the warm-up: network 28.6 / 30.3 / 30.4, composite 2.0 /
  3.4 / 3.4, frame 0's readback 49.9 ms), so Y is ~6% of the stage at every index and the composite plus the two
  resizes the work-scale 0.75 path adds are worth ~0.5 ms and cannot be the residue - X carries the lumped 8-9 ms,
  which is the network's own cost through the client and 2.5x the 3.438 ms `r2026-11-11-3-profile-small-1080p`
  reads for the same graph at 1920x1080, so the profile's span sum is not the pass's cost on the shipping shape.
  One disagreement of record: the item set this against -4's lumped stage rising **5.3 -> 8.9** over the same
  frames and against the large-network split's 10.5-11.1 / 0.3, and this run's split reads ~8.5 flat throughout -
  the split's two timestamps flush the queue by design, so its frame rate is inflated and only the stage lines are
  readings, and the cross-run shape does not reproduce; within the one run the composite is flat and tiny, which is
  the answer the item wanted. The artifact check passes harder than asked: `small-ship-after-d.png` is **2560x1440
  RGBA** (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`), **byte-identical** to the blob all three earlier
  shipping-frame samples published. Gate: `gpu_before` WARN (util 0% of the 25% bar), `gpu_after` WARN (0%),
  `idle_waited_s` 0.0. NOT verified: no device here, so the split's own inflation is unmeasured and the
  flat-against-rising disagreement with -4 is unresolved.

* learned: the mask-3 shipping-shape sample is void - the gate had to wait 15 s for the card, the day's
  only non-zero idle wait, and the whole run's stage sits below `-5`'s including its warm-up frames, so the
  small network's chained route is still unread (2026-11-11 tick, read of `r2026-11-11-6-ship-chain`, exit 0
  after 16.5 s, entry `minimal-small`, `r2026-11-11-5-ship-split`'s argv character for character plus
  `--worker-env DLSS5VK_CHAIN_MASK=3` and `--save-after small-ship-after-e.png`, worker stamped patch
  `e2c9ae674997` at port `9d08f41` **in sync**, model line `/opt/neuralscreen/model-small`, policy
  `92cc2c01922f`). The artifact check passes harder than asked: `small-ship-after-e.png` is **2560x1440 RGBA**
  (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`), **byte-identical** to `-5`'s `-d`, `-4`'s `-c` and
  `-1`'s `-a`, so the route change moves no pixel. **Clause (3) voids the stage comparison**: `idle_waited_s`
  reads **15.0** where all five earlier runs of the day read 0.0 (`-1`, `-2`, `-3`, `-4`, `-5`), with
  `gpu_before` WARN at 20% of the 25% bar against `-5`'s 0%, and card state is the only field separating the
  pair. What it would have said: the split's `network` at frames 29/59/89/119/149/179/209/239/269/299 reads
  **9.1 / 8.7 / 8.1 / 8.2 / 8.0 / 7.5 / 7.8 / 8.0 / 7.6 / 7.3** against `-5`'s chainMask-0 **9.1 / 9.2 /
  8.4 / 8.2 / 8.2 / 8.4 / 8.5 / 8.5 / 8.5 / 8.6** - ~0.5 ms cheaper on average and drifting down, max
  -1.3 ms at frame 299, over the item's 0.3 ms bar in the cheaper direction - but the same run's **warm-up
  frames 0-2 read network 12.2 / 13.6 / 13.5 against `-5`'s 28.6 / 30.3 / 30.4**, where chaining cannot act
  (frame 0 carries reset), so this run's stage sits low throughout and the drift is the card, not the mask.
  **The retired item's live worry is closed and its positive control is not wanted**: the patch's
  `src/main.cpp` reads `DLSS5VK_CHAIN` only in `runProfile`, where it gates the production-schedule
  measurement, so `DLSS5VK_CHAIN=0` is inert on the shipping shape - and the flag-never-arrived hypothesis is
  refuted inside `-6`'s own run, since `DLSS5VK_SERVE_SPLIT=1` travelled through the same `--worker-env` and
  visibly took (its stage lines are decomposed into network + composite, which is what the split prints), so
  `routesFromEnvironment`'s mask arrived with it. One repeat is queued to sit a mask-3 sample beside `-5` in
  one card state: `runs/queue/r2026-11-11-7-ship-chain-b.json`, `-6`'s argv character for character. NOT
  verified: no device here, so nothing was re-timed.

* learned: the mask-3 shipping-shape sample is clean on the gate and reads ~2.5 ms cheaper at the steady
  frames, but its warm-up sits 18 ms below the chains-off run's, so the pair does not separate the mask
  from the card (2026-11-11 tick, read of `r2026-11-11-7-ship-chain-b`, exit 0 after 15.2 s, entry
  `minimal-small`, `r2026-11-11-6-ship-chain`'s argv character for character, worker stamped patch
  `e2c9ae674997` at port `9d08f41` **in sync**, model line `/opt/neuralscreen/model-small`, policy
  `92cc2c01922f`). Clause (3) passes where `-6` failed it: `idle_waited_s` **0.0** with `gpu_before` WARN
  (util 0% of the 25% bar) and `gpu_after` WARN (5%), so the card was idle and the sample is not void.
  The artifact check passes harder than asked: `small-ship-after-e.png` is **2560x1440 RGBA** (colortype 6,
  3,494,079 bytes, sha256 `7e6e13de`), byte-identical to the blob `-5`'s `-d`, `-4`'s `-c` and `-1`'s `-a`
  published, so the route change moves no pixel. **The steady frames read the chained route cheaper**: the
  split's `network` at frames 29 / 59 / 89 / 119 / 149 / 179 / 209 / 239 / 269 / 299 reads **8.8 / 8.5 /
  4.4 / 5.1 / 4.4 / 4.9 / 5.9 / 6.2 / 7.3 / 4.6** ms (composite 0.2-1.1) against `-5`'s chains-off
  **9.1 / 9.2 / 8.4 / 8.2 / 8.2 / 8.4 / 8.5 / 8.5 / 8.5 / 8.6** - ~**2.5 ms** on the means, five times the
  item's 0.3 ms bar and in the cheaper direction. **What stops it being a reading of the mask is the
  warm-up**: frames 1-2 read network **11.8 / 11.8** against `-5`'s **30.3 / 30.4**, 18 ms low, and `-6`'s
  warm-up wore the same low shape (12.2 / 13.6 / 13.5) while its steady state was only 0.5 ms off `-5`. So
  both chained runs sit low against the one chains-off run, which is either the chained route acting on the
  ramp or the card state `-5` caught as the first GPU work after the overnight power-down - its own 22 ms
  ramp over its own steady is exactly the cold-clock shape the plan already knows - and this pair cannot
  tell them apart. No default moves: `chainMask` stays 0 and the patch's `src/nr_graph.cpp` was not touched
  this tick. The control that decides it is queued in the item below. NOT verified: no device here, so
  nothing was re-timed and the pair is two runs, not a distribution.

* learned: the fresh chains-off control lands **below** the chained run rather than at `-5`'s level, so the
  shipping shape's ~2.5 ms chainMask advantage was the card and not the mask - the lever closes as
  unreadable at this instrument and nothing further is queued (2026-11-11 tick, read of
  `r2026-11-11-8-ship-chain-c`, exit 0 after 13.5 s, entry `minimal-small`, `r2026-11-11-5-ship-split`'s
  argv character for character, worker stamped patch `e2c9ae674997` at port `9d08f41` **in sync**, model
  line `/opt/neuralscreen/model-small`, policy `92cc2c01922f`). **It is the item's second branch**: this
  mask-0 run's split reads `network` **4.4 / 4.5 / 4.5** at frames 0-2 and **4.5 / 4.5 / 4.5 / 4.5 / 5.7 /
  6.1 / 6.4 / 7.0 / 7.1 / 7.4** at every 30th frame (composite 0.2-0.5), i.e. it ramps to ~4.5 and holds
  4.5-7.4 where `-5` ramps to 28.6 / 30.3 / 30.4 and holds 8.2-9.2 - a chains-off run sitting at the
  chained run's low level, so the three shipping-shape samples order **-5 (mask 0) 18.98 ms mean > -7
  (mask 3) 17.57 > -8 (mask 0) 14.85** on the worker's own `input stream closed` line, which tracks the
  card and not the mask. The gate passes (`gpu_before` WARN, util 4% of the 25% bar; `gpu_after` WARN, 0%;
  `idle_waited_s` 0.0), and the artifact check passes harder than asked - `small-ship-after-f.png` is
  **2560x1440 RGBA** (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`), byte-identical to `-7`'s `-e`,
  `-5`'s `-d`, `-4`'s `-c` and `-1`'s `-a`, so no route moves a pixel and all seven shipping samples
  publish one blob. `chainMask` stays **0** and the patch's `src/nr_graph.cpp` was not touched: the split's
  two timestamps flush the queue by design, so only its stage lines read and they do not separate the mask
  from the card across three runs - the lever would need a per-dispatch barrier route on the shipping
  shape, which this instrument cannot give. NOT verified: no device here, so nothing was re-timed.

* learned: the publish-work pair ran the shared-memory route after all - `--shm` is on by default
  (`minimal/__main__.py` declares it `action="store_true", default=True`, so the real off switch is
  `--no-shm`), so re-aiming it by deleting the token changed nothing and the pair never reached the pipe
  (2026-11-11 tick, read of `r2026-11-11-10-1-pub-on` and `-10-2-pub-off`, both exit 0 after 13.9 s /
  14.5 s, entry `minimal-small`, worker stamped patch `58e98d824bce` at port `9d08f41` **in sync** on
  both, policy `92cc2c01922f`). **The control is clean**: `small-pub-off-after.png` is **2560x1440 RGBA**
  (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`), byte-identical to the blob every shipping sample
  published, so the default path is untouched and the switch has not leaked into it - the item's "patch
  comes back out" branch is not taken and `chainMask` stays 0. **The switched run's artifact is not the
  check the item asked for, and it is the route's fault**: `small-pub-on-after.png` comes back
  **2560x1440** (2,726,501 bytes, sha256 `49e2984a`) where 1920x1080 was required, and it is not merely
  rescaled - decoded twice (a hand-rolled PIL-free PNG reader and pygame, agreeing to the digit), its
  whole-frame MAD against the control is **117.8 / 115.7 / 122.1** per channel (max 255) and its mean
  row-to-row difference is **61.05** against the control's **1.19**, i.e. the frame came back scrambled,
  which is what the previous tick predicted for this route: the worker's banner does print `publish work
  (DLSS5VK_PUBLISH_WORK): the image is published at 1920x1080`, but its next line opens the pixel channel
  at `2560x1440, 14.7 MB`, and the client's section is frame-sized too (`minimal/worker.py`:
  `self.shm.open_out(self.width, self.height)`), so a work-size image lands in a frame-size section and
  the read is garbage. The worker's own `reply` term did fall (`reply` 0.7-1.3 ms against -off's 1.6-2.0,
  `readback` 2.5-2.8 against 3.1-4.1) because it wrote fewer bytes, but the client's terms did not (`recv`
  copy 1.6 against 1.5, display 2.5 against 2.6) and the medians are 1.5 ms apart - **-on 27.4 ms /
  36.5 fps steady** against **-off 25.9 ms / 38.6 fps** - inside the frame's 5.8 ms spread, so the pair
  reads nothing about the switch. Gates: `gpu_before` WARN (util 0% of the 25% bar), `gpu_after` WARN
  (0%), `idle_waited_s` 0.0 on both. The switch stays unread and is re-aimed onto the pipe under the item
  below. NOT verified: no device here, so nothing was re-timed.

* learned: the publish-work pair cannot read the switch on the pipe either, and the reason is in the client -
  its reader expectation is armed before the reader exists, so the first work-size reply is refused
  (2026-11-11 tick, read of `r2026-11-11-11-0-pub-pipe-on` and `-11-1-pub-pipe-off`, exit **3** after 14.6 s
  / exit 0 after 19.0 s, entry `minimal-small`, worker **in sync** on patch `58e98d824bce` at port `9d08f41`,
  policy `92cc2c01922f`). **The control passes its check exactly**: `small-pub-pipe-off-after.png` is
  **2560x1440 RGBA** (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`, read from the results branch this tick),
  byte-identical to the blob every shipping sample has published, so the default path is untouched and the
  switch has not leaked. **The switched half never reached a frame**: the worker took the switch - its banner
  prints `publish work (DLSS5VK_PUBLISH_WORK): the image is published at 1920x1080 and the client's present
  does the upscale to 2560x1440` - and the client then refused its first reply: `pipeline failed: worker
  returned 8294400 bytes instead of 14745600`, i.e. 1920x1080x4 where the frame is 2560x1440x4, so there is no
  artifact, no median and no stage reading. **The cause is the same one that scrambled the shared-memory half,
  and it is dead code**: `minimal/loop.py` arms `reader.set_output_size(self.work_w, self.work_h)` in
  `Pipeline.__init__` (lines 251-257, whose comment says the loop reaches the reader "further down"), but
  `self.reader` is created by `Worker.start()` (`minimal/worker.py:336`) and that only runs later, from
  `Pipeline.run` (`minimal/loop.py:563`) - so `getattr(self.worker, "reader", None)` is `None` at arming time,
  the expectation never moves, and the pipe reader's own byte-count check (`protocol.py:793`) rejects the
  work-size reply. So the switch is unreadable on both transports until that arming moves after
  `Worker.start()`, and on the shared-memory route the client's OUTS section is opened at the frame size
  (`minimal/worker.py:365`) on top of that. Nothing is reverted, `chainMask` stays 0 and no default moves.

* learned: the publish-work switch needs one client change and the pair is spent - the control was
  byte-identical to `7e6e13de` and the switched half exited 3 at frame 0 with no artifact, so no further
  queue request can read it. The change is in `minimal/loop.py`: `Pipeline.__init__` arms the reader's
  output size before `Worker.start()` creates the reader, so the call is dead. The authorising item now
  stands at the top of this section and names that file and the exact move.

* learned: the change above is made, built and pushed, and its first pair was void for a route reason rather than a
  switch reason, so the pair was re-aimed off `--shm` and queued with fresh ids (2026-11-11 tick, read of
  `r2026-11-11-9-0-pub-build`, `-9-1-pub-on` and `-9-2-pub-off`, and then of `r2026-11-11-10-0-pub-build`): the
  patch re-cut to **`58e98d824bce`** (commit `b34faa2`, `serve.cpp`
  1074 -> 1095 lines), `minimal/__main__.py`'s `--publish-work`, `minimal/loop.py`'s `set_output_size` and
  `minimal/display.py`'s smaller-frame texture with it, suite **600 passed / 9 failed / 38 skipped** (the same
  nine libGL/SDL2 environment failures) - and its rebuild landed as
  `runs/done/r2026-11-11-10-0-pub-build` (exit **0** after 8.4 s, stamped patch `58e98d824bce` at port `9d08f41`
  **in sync**, 17 shader modules / 78 PTX kernels), so the build the pair needs is in place. What is not done is the reading, because the pair cannot give
  one as written: `-9-0` built the **pre-switch** patch `e2c9ae674997`, so `-9-1` never reached the worker
  (exit **2** at argparse, `unrecognized arguments: --publish-work`), and `-9-2` is a clean control
  (`small-pub-off-after.png` **2560x1440 RGBA**, 3,494,079 bytes, sha256 `7e6e13de`, byte-identical to the blob
  every shipping sample publishes), so the default path is untouched. **The one thing needed is a fence
  decision, not a measurement**: the pair ran `--shm`, and on that route the **client** opens the picture
  channel at the *frame* size - `minimal/worker.py`'s `self.shm.open_out(self.width, self.height)` and the OUTS
  `send_out` beside it, a file this item does not name - so the work-size image lands in a full-size section and
  `reader.set_output_size` (`protocol.py:805`; the pipe path's byte-count check is `protocol.py:793`) cannot
  reach it. Either write an item naming `minimal/worker.py` (open the channel at `self.work_w/work_h` and hand
  back a work-size frame when the switch is on), or re-aim the pair to run without `--shm`; either way with
  **fresh ids**, `-9-0`, `-9-1` and `-9-2` being in `runs/done`. **The second route was taken**: the pair is queued
  as `runs/queue/r2026-11-11-10-1-pub-on.json` and `-10-2-pub-off.json`, `-8`'s argv with `--shm` removed, so the
  switch is read on the pipe. Do not queue this pair on `--shm` off the new build: the section stays frame-sized, so
  the switched run would save a frame-size PNG and the pair would read as the switch failing rather than the route.
  **Debt it leaves**: the switch is unread on the shared-memory route until an item names `minimal/worker.py`, and
  the pipe is the dearer route (the plan's own reading: `--shm` is ~13 ms a frame better at 1440p), so this pair's
  medians sit above every shipping sample that took `--shm` and only the pair's own two numbers compare.

* learned: the chains-off 1080p control landed on a cold card, so its barrier total is not a reading -
  but its schedule number is an upper bound, and that is enough to settle the default (2026-11-10 tick,
  read of `r2026-11-10-16-gap5-1-1080p`, exit 0 after 4.7 s, entry `port-profile 1920 1080`, on the
  binary `r2026-11-10-16-gap5-0-build` stamped **in sync** at patch `e2c9ae674997`, port `9d08f41`, 17
  shader modules / 78 PTX kernels, policy `92cc2c01922f`). The two lines read `total 17.062 ms (sum of
  per-dispatch spans, 1920x1080), 249 dispatches, a barrier after every launch` and `production
  schedule (counter chaining): 249 dispatches, GPU 7.164 ms (min of 7, same graph and size, no client
  in the loop)`. **T is quoted nowhere**: 17.062 against the 6.385 ms `r2026-11-10-15-gap4-1-1080p` read
  on the same entry, with every row up by its own factor (`block32_ptx 34560w f74` 1.037 against 0.353,
  `ffn_ptx 8640x256 e8 r4` 1.651 against 0.610), the fixed-cost probe unmoved at 0.406 ms, gate
  `gpu_before` WARN (util 24%), `gpu_after` BUSY (51%), `idle_waited_s` 15.0 - the cold/throttled
  signature `r2026-11-10-profile-large-1080p` wore at 17.056 ms, and this run is the first GPU work
  after the box came back from being powered down overnight (the results commits land 06:21Z on
  2026-11-11, hours after the box-off commit `87f41442bb81` at 23:17Z on 2026-11-10, and the gate
  waited 15.0 s to get in), so the card was in a slower-than-baseline state - a cold clock woken after
  the power-on, or a briefly contended card; both only inflate, which is all the bound below needs.
  **X survives as an upper bound, and it settles the default**: 7.164 is below the clean c32 X of
  9.240 at the same size (`r2026-11-10-15-gap4-1-1080p`, `idle_waited_s` 0.0, baseline-scale barrier
  table), and a cold card makes numbers larger, never smaller, so chains off stays the right default at
  the shipping size whatever the true warm value is - the 1920x1080 ladder now reads 9.240 with the c32
  chain and <= 7.164 with chains off, against 6.385 for its own barrier total. What is still open is
  only the intra-run T-against-X question, which is why the reading is requeued as
  `runs/queue/r2026-11-10-17-gap6-1-1080p.json` rather than retired. NOT verified: no warm 1080p
  chains-off sample exists, so the production schedule's own cost at that size is unread.
* learned: the expert-stage chain was most but not all of the 1440p chaining penalty, and the
  small-size half of the pair is no read at all - it landed on a contended card (2026-11-10 tick,
  read of `r2026-11-10-13-gap2-1-1440p` and `-2-720p`, both exit 0 after 5.6 s / 5.0 s, entry
  `port-profile 2560 1440` / `1280 720`, on the binary `r2026-11-10-13-gap2-0-build` stamped **in
  sync** at patch `22337d051a3a`, port `9d08f41`, 17 shader modules / 78 PTX kernels, policy
  `92cc2c01922f`). **1440p is the clean sample**: its two lines read `total 9.397 ms (sum of
  per-dispatch spans, 2560x1440), 249 dispatches, a barrier after every launch` and `production
  schedule (counter chaining): 249 dispatches, GPU 9.525 ms (min of 7, same graph and size, no client
  in the loop)`, so with chainMask 2 the chained route is still 0.128 ms dearer than the barriers,
  against 0.694 ms with chaining fully on - the expert chain was 0.549 ms of that penalty and the c32
  chain is the rest. Two controls say the sample is a reading: the barrier total is where it was with
  chaining on (9.397 against 9.380), and the fixed-cost probe reads 0.409 ms, inside the usual
  0.406-0.421 window. The gate is `gpu_before` WARN (util 3%), `gpu_after` BUSY (34%),
  `idle_waited_s` 0.0 - the before-gate passes and the T-against-X comparison is intra-run, so the
  after-BUSY is recorded rather than disqualifying. **720p is quoted nowhere**: barrier total
  **21.030** ms against 3.393 with chaining on (6.2x) while its own fixed-cost probe reads 0.411 ms -
  the contended-card signature where the probe holds and the table inflates - with `gpu_after` BUSY
  at 92%, so neither its T nor its X of 3.536 (against 3.277) is evidence. So the item's first
  question is answered - the expert chain was not the whole 1440p penalty, and `X >= T` still holds -
  and its second is open, because the void sample cannot say whether the small size's 0.116 ms was
  ever real. The move the readable half authorises was made: `src/nr_graph.cpp`'s `chainMask` default
  **2 -> 0** in `experiments/opendlss_port/linux-port.patch` (odl-src's one commit amended,
  `22337d0` -> `5c075a8`, patch re-cut `22337d051a3a` -> `5c075a8a7bfb`; only that file moved, the
  `From` line, the stat lines, the blob index and the hunk differ), suite **598 passed / 9 failed /
  38 skipped** - the same nine libGL/SDL2 environment failures this box always has. Queued behind a
  rebuild: `r2026-11-10-14-gap3-1-1440p` and `-2-720p`, the second because the small-size half of
  this pair has to be replaced, not because its question is settled. NOT verified: no device here, so
  chainMask 0 has not been timed at either size.

* learned: the two-route comparison put the 1440p cost in the chaining, not the barriers - the
  launch path is not the lever at any size, and the schedule has a size-dependent one (2026-11-10
  tick, read of `r2026-11-10-12-gap-1440p`, exit 0 in 10.1 s, entry `port-profile 2560 1440`, card
  WARN before (util 20%) and after (9%), `idle_waited_s` 0.0). Its own two lines read `total
  9.380 ms (sum of per-dispatch spans, 2560x1440), 249 dispatches, a barrier after every launch` and
  `production schedule (counter chaining): 249 dispatches, GPU 10.074 ms (min of 7, same graph and
  size, no client in the loop)`, with the fixed-cost probe at **0.413 ms** (the usual 0.406-0.421
  window, so the card was at baseline scale) and T near `r2026-11-08-profile-1440p`'s 9.714 - so the
  run's own internal comparison stands: **the shipping route is 0.694 ms dearer than the barrier
  route at 2560x1440**, where at 1280x720 the same comparison read it 0.116 ms cheaper
  (`r2026-11-10-11-gap-720p`, T 3.393 / X 3.277). A sign flip means the gap is not a
  barrier-per-dispatch constant, so `src/kernels.cpp` is not the pick at either size and the item's
  own definition leaves `src/nr_graph.cpp`; the change made is `routesFromEnvironment`'s `chainMask`
  default **3 -> 2** - the expert stages' FFN -> attention -> projection chain is no longer taken,
  the c32 blocks' chain is kept - with that reading written above it in the code. Patch re-cut: id
  `b609638dda05` -> `22337d051a3a` (odl-src's one commit amended; the `From` line, the two stat
  lines, the `src/nr_graph.cpp` blob index and the hunks differ). Suite **598 passed / 9 failed /
  38 skipped**, the same nine libGL/SDL2 environment failures this box always has;
  `g++ -fsyntax-only -std=c++20 -DVK_ENABLE_BETA_EXTENSIONS` clean on `nr_graph.cpp`. Queued behind
  the build: `r2026-11-10-13-gap2-1-1440p` and `-2-720p`. Debt the item's fence leaves standing, for
  whoever holds a file named for it: `src/nr_graph.h`'s `int chainMask = 3;` and README's
  `Default 3` still read the old default - both are inert, since `routesFromEnvironment` always
  assigns, but they are now the wrong number and no item this tick authorised editing either. NOT
  verified: no device here, so the new default has not been timed; both halves are unread until the
  pair lands.

* learned: the per-dispatch table cannot separate a dispatch's own span from the gap after it, and
  that is measurable in one run now (2026-11-10 tick, code change in the patch's `src/main.cpp` -
  no device here). Read of the table in `r2026-11-08-profile-1080p-b` as the item asked: **120
  kernels**, and the shape is a flat tail - the top row is `ffn_ptx 8640x256 e8 r3` at **0.694 ms
  (10.7%)**, `ffn_ptx 34560x128 e4 r4 +proj` 0.548, then ~110 rows between 0.016 and 0.353 ms whose
  sum is the remaining ~80%, so no single dispatch is the target. The fixed-cost probe in the same
  run reads **0.411 ms for 400 trivial dispatches + barriers (1.03 us each)**, and the size curve is
  3.620 / 6.494 / 9.714 ms at 720p / 1080p / 1440p - fitting T = N*F + A*pixels to those three gives
  F ~ 11-13 us per dispatch, i.e. **~1.3-1.6 ms of the 1080p pass is a per-dispatch constant** - but
  the three points do not fit that two-parameter model to better than 8% and they are different
  days, so that is a direction, not a number. What blocks the item's own question is the
  instrument: the profile route forces chaining off (`main.cpp`: `setChainEnabled(false)` before the
  graph is built, "per-dispatch timings need the barriers") while the worker ships counter
  chaining, so the 6.494 ms table is the barrier route and nothing on the box times the shipping
  route outside a live frame (`parity` does, and it has no policy entry, which is why a queue
  request cannot reach it). The change: `runProfile` now runs the same graph and size on the
  production schedule through `runGraph` and prints `production schedule (counter chaining): N
  dispatches, GPU X ms`, with the dispatch count and the route named in the `total` line - so
  T - X, what a barrier after every launch costs, is readable at 720p. Patch re-cut: id moves
  `f1908586c80c` -> `b609638dda05` (odl-src's one commit amended; exactly the `From` header, the two
  stat lines, the blob index and the two hunks differ), so every port run stamps OUT OF SYNC until
  `r2026-11-10-10-gap-build` lands. Verified here: `g++ -fsyntax-only -std=c++20
  -DVK_ENABLE_BETA_EXTENSIONS` clean on `main.cpp`; suite **596 passed / 9 failed / 38 skipped**,
  the same nine libGL/SDL2 import failures this box always has. Queued behind the build:
  `runs/queue/r2026-11-10-11-gap-720p`. NOT verified: no device, so neither number has been printed
  and the barrier's cost is still unmeasured.

* learned: the policy is now readable from here, and both installs landed (2026-11-10, interactive).
  `tools/auto_runner.py` publishes the deployed file to `runs/policy.toml` on the results branch
  whenever its hash changes, whether or not anything runs - `bc26217` is the first such commit, and
  the published file is byte-identical to `ops/policy.toml` at `92cc2c01922f`, so the box is running
  exactly the reviewed copy. That closes the circle that had the tick waiting for a file only a run
  could change. The gate's bar is now `busy_util = 25` in the policy (was 15 in the code), passed to
  the probe as `--busy-util`, and every report line carries the utilisation it was reached at -
  `WARN [util 18% of the 25% bar] (resident: chromium)` - because "WARN" alone hid whether a sample
  passed at 3% or at 24%. A browser playing video is the live source under test, not a contender
  with it, which is why the bar moved.

* learned: the internal-size curve is decided whole and **0.75 is the optimum** - 1.0 is clearly worse, so
  the setting stays where it is and no code changes (2026-11-10 tick, read of `r2026-11-10-9-small-ws100`,
  exit 0 in 16.8 s, entry `minimal-small`, 300 frames, `--size 2560x1440 --work-scale 1.0 --headless --shm
  --worker-log`, repo `f660b9a` (+63 uncommitted), worker in sync on patch `f1908586c80c` at port `9d08f41`,
  policy `28b387ec388f`, card WARN before and after, `idle_waited_s` 60.0, so it passes the gate). Median
  **32.9 ms / 30.4 fps steady** (headline 20.67; the 47.7 ms mean is frame 0's 4033.3 ms recv) against
  0.75's **24.1 / 41.6** (`r2026-11-10-6-small-video`) and 0.5's **31.3 / 31.9** (`r2026-11-10-7-small-ws50`)
  on the identical shape - **8.8 ms worse than 0.75**, and 1.6 ms worse than 0.5, so the curve is monotone
  the wrong way past 0.75 and the two bilinear resizes are not a wash: they are cheaper than the network
  running at full 1440p. The banner reads `serve: 2560x1440, model /opt/neuralscreen/model-small` with **no**
  work-scale line, so the argument took and no resize ran. The worker's own line says where the 8.8 ms went:
  **20.93 ms mean** against 0.75's 14.48, and its component split puts it in `network+composite`
  **10.2-14.1** against 5.1-8.7, while proxy (2.5-3.5), readback (3.0-5.7) and reply (1.6-2.5) stay near
  0.75's 2.5-3.9 / 2.7-3.6 / 1.2-1.7 - i.e. the pass is area-bound and the work size is what buys the frame,
  which is the same reading the 0.5 sample gave from the other side. Artifact check passes:
  `small-ws100-after.png` is **2560x1440 RGBA** (colortype 6, 4,449,392 bytes, sha256 `8931179a`), different
  from both 0.75's `small-ws-after.png` (`7e6e13de`) and 0.5's `small-ws50-after.png` (`ae2afdca`) - MAD
  **2.469 / 2.341 / 2.542** per channel (alpha 0), 62.83% of pixels moved >2, 5.77% >8, max 145 against 0.75;
  against 0.5 MAD 2.691 / 2.257 / 2.498, 53.94% >2. One flag of record only: the capture spread's max
  **37.7 ms at frame 87** against a 5.0 ms median, outside the warm-up - the same frame-43/87 one-off shape
  the earlier 1440p runs carry, and it does not enter the median. NOT verified: the 0.75 baseline is a
  different run ~40 min earlier, so the 8.8 ms delta crosses a card state; the direction is corroborated by
  the worker's own line and by 0.5 reading worse still, which is why the setting stays at 0.75.

* learned: the missing 1.0 point is queued, and the only thing that was blocking it was the card
  (2026-11-10 tick, no run - no device here). `runs/queue/r2026-11-10-9-small-ws100.json` (entry
  `minimal-small`, `r2026-11-10-8-small-ws100`'s argv character for character, 900 s) is the same request as
  the BUSY sample, so the pair differs only in the card, and the evidence that the game has gone is the
  newest landed run's own gate: `r2026-11-10-6-ws-window-b` (20:31Z) read `gpu_before` **WARN** with
  Telegram / signal-desktop / msedge / chromium resident and **no** `DyingLightGame_TheBeast_x64_rwdi.exe`,
  where the game had held the card at 86-98% from 19:47 on. Checked before queueing, because the entry had
  to exist: the deployed policy (`runs/policy.toml` on results, digest `28b387ec388f`) carries
  `minimal-small` **once and plain** - `argv = ["uv","run","python","-m","minimal"]` with `NS_WORKER_CMD`
  pointing at `/opt/neuralscreen/model-small` - so the run will exercise the 31-block network and not the
  `xvfb-run` copy. One drift for the next editor, not fixable from here: `ops/policy.toml` has since gained
  a `busy_util = 25` line (with the comment about a browser held open as a live capture source) that the
  deployed file does not carry, so the box is still running the default 15% BUSY bar and a 17-24% reading
  still goes out as BUSY there; reinstalling the policy is a hand step at the box. NOT verified: the queue
  file is unread until the box picks it up, and the card can be taken again before it does.

* learned: the repeated window run could not run at all - it died at the portal handshake with no picker
  clicked, so the window leg still has no second sample and the video leg stays the sample of record
  (2026-11-10 tick, read of `r2026-11-10-6-ws-window-b`, exit **2** after 121.8 s, entry `minimal`,
  `--source window --size 2560x1440 --work-scale 0.75 --shm`, `manual: true`, repo `a2fe26b`, policy
  `28b387ec388f`, `gpu_before` WARN with no game resident, `gpu_after` BUSY 17%, `idle_waited_s` 30.0). Its
  stdout ends at `CreateSession / SelectSources / Start (the compositor will ask you to choose a screen)` and
  its stderr reads `startup failed: the portal handshake failed (TimeoutError)`: the dialog went unanswered,
  so there is no frame, no median and no PNG. It is the second time this shape has failed this way
  (`r2026-11-08-1080p-window` is the first), and it is the item's own `manual: true` doing its job - the box
  was free, the human was not at the picker. Nothing is requeued off it: the window leg was already read as
  a wash and closed (`r2026-11-10-4-ws-window`), and this repeat existed only because that one was muddied
  by the same busy card. If the window leg is wanted again it needs a person at the box for the couple of
  seconds the dialog is up, and that is the one thing this loop cannot supply.


* learned: the internal-size lever is spent - 0.5 reads **worse** than 0.75 and the network does not get cheaper
  (2026-11-10 tick, read of `r2026-11-10-7-small-ws50`, exit 0 in 15.4 s, entry `minimal-small`, 300 frames,
  `--size 2560x1440 --work-scale 0.5 --headless --shm`, repo `5fc29e8` (+61 uncommitted), worker in sync on patch
  `f1908586c80c` at port `9d08f41`, policy `28b387ec388f`, card WARN before and after, `idle_waited_s` 0.0, so it
  passes the gate). Median **31.3 ms / 31.9 fps steady** (headline 21.9; the 44.9 ms mean is frame 0's 3816.9 ms
  recv) against `r2026-11-10-6-small-video`'s **24.1 ms / 41.6 fps** at 0.75 on the identical shape - **7.2 ms
  worse**, not the 17-19 ms the item's good branch wanted. The banner reads `serve: 1280x720, model
  /opt/neuralscreen/model-small`, so the small network ran at the smaller internal size, and the artifact check
  passes: `small-ws50-after.png` is **2560x1440 RGBA** (colortype 6, 2,709,726 bytes, sha256 `ae2afdca`),
  **different** from 0.75's `small-ws-after.png` (3,494,079, `7e6e13de`) - MAD **2.249** per channel, 56.55% of
  pixels moved >2, 6.53% >8, max 75 - so the resize ran and the picture moved. **The worker's own line is where the
  reading is**: 17.98 ms mean against 0.75's 14.48, and its component split says why - `network+composite` is
  **flat** (5.9-8.1 against 5.1-8.7) despite 0.44x the pixels, while every frame-sized component rose ~1 ms (proxy
  3.4-4.5 against 2.5-3.9, readback 3.5-4.7 against 2.7-3.6, reply 1.7-2.9 against 1.2-1.7). So the pass's cost is
  not pixel-bound at this size - the two bilinear resizes are sized by the 2560x1440 frame, not the work size, and
  they do not shrink when the work does - and the internal-size lever buys nothing on the network while the fixed
  costs stay. NOT verified: the 0.75 baseline is a different run ~20 min earlier, so the 7.2 ms delta crosses a card
  state; the flat `network+composite` is the part that does not depend on it. The missing point on the curve is 1.0,
  where there is no resize at all - that is the item above.

* learned: the small network's client-level pair landed and it is the better configuration - **24.1 ms / 41.6 fps
  steady** against the large network's 30.2 ms / 33.2 fps on the identical shape (2026-11-10 tick, read of
  `r2026-11-10-6-small-video`, exit 0 in 13.3 s, entry `minimal-small`, 300 frames, `--size 2560x1440 --work-scale
  0.75 --headless --shm`, repo `8f96f4c` (+60 uncommitted), worker in sync on patch `f1908586c80c` at port
  `9d08f41`, policy `28b387ec388f`, card WARN before and after, so it passes the gate). All three checks the item set
  pass: the worker banner reads `serve: 1920x1080, model /opt/neuralscreen/model-small`, so the small network really
  ran; `small-ws-after.png` is **2560x1440 RGBA** (colortype 6, 3,494,079 bytes, sha256 `7e6e13de`); and it is **not**
  `r2026-11-10-5-ws-video`'s `ws-video-after.png` (`4c6d0d93`, 3,232,828 bytes) - the weights swapped and the pixels
  moved, which is the parity reading. 6.1 ms / +8.4 fps off the frame, where the port pass at profile scale is only
  3.05 ms cheaper (`r2026-11-10-profile-small-c` 3.446 against b / c's 6.494 / 6.522), so the gain is not only the
  pass: the worker's own line falls to **14.48 ms mean** (frames 119-299 read 11.7-14.6 ms) from the large network's
  ~21, and the client's median frame decomposes as capture ~4 + send 2.4 + recv 14.7 + display 2.4 - the client now
  waits on the worker almost exactly, so what is left is the pass's internal size and the fixed per-frame round trip
  at 1440p output, not the transport. One flag of record only: the capture spread's max **48.2 ms at frame 43** against
  a 4.0 ms median, outside the warm-up - the same frame-43 one-off shape `r2026-11-10-5-ws-video` carries, and it does
  not enter the median. NOT verified: nothing was re-run here (no device on this box), so the 0.75 -> 0.5 step is
  unmeasured until the run above lands.

* learned: the box's policy carries the plain `minimal-small` at last, so the small network's fps / parity half is unblocked
  and queued in the same tick (2026-11-10 tick, no device here - nothing measured). `ops/policy.toml` (`ed69c43`) drops the
  `xvfb-run` wrapper that made `minimal-small` unusable as a comparison, with `tests/test_policy_copy.py` asserting the two
  argvs are equal so the pair cannot drift apart again; and the runner's new policy publish (`2b1f636`, which exists for
  exactly this: with an empty queue nothing published, so "never installed" and "installed, nothing has run since" looked
  identical from here) has put the deployed file in the repository as `runs/policy.toml`. Its digest `28b387ec388f` is the
  sha256 of `ops/policy.toml` to the byte, so the file the box runs is the reviewed copy and the entry the last four ticks
  asked for is live. The rule this settles for the next tick: read `runs/policy.toml` (or `runs/done/<id>/policy.toml`) to
  see what may be queued - a policy edit nobody can see is an edit a tick cannot act on, which is the circle `2b1f636`
  closes. NOT verified: no device here, so no small-network frame has been measured; the pair's numbers are unread until
  `r2026-11-10-6-small-video` lands.

* learned: the ordinary profile runs the large network again and its own sample dates the card rather
  than the code - `r2026-11-10-profile-large-1080p` (2026-11-10 tick, exit 0 in 4.5 s, 4.46 s wall,
  entry `port-profile`, `bash tools/port_profile.sh 1920 1080`, repo `87a5e7b`, policy `e735408303da`)
  has the `model:` line reading `/opt/neuralscreen/model` and the large network's own kernel table,
  so the first half of the request is answered: the entry is not swapped. **Its total is not a
  reading of anything**: **17.056 ms** against `r2026-11-08-profile-1080p-b` / `-c`'s clean
  **6.494 / 6.522**, with the fixed-cost probe at **0.410** against their 0.406-0.409 - i.e. every
  row up by its own ~2.5-3x factor (`block32_ptx 34560w f74` **1.036** against the 0.351/0.352 the
  sweep reads at baseline, `ffn_ptx 8640x256 e8 r4` **1.656**) while the dispatch-bound control does
  not move, the same cold/throttled signature the 13.733 ms run wore, and `idle_waited_s` **90.0**
  against b / c's 0.0 - which is the request's own "a non-zero idle_waited_s means say so and do not
  compare" branch, so it is quoted nowhere. Card WARN before and after (Telegram, signal-desktop,
  msedge, chromium resident, none contending). What else the copy settles: `port-profile-small`
  carries `NEURALSCREEN_MODEL_DIR = "/opt/neuralscreen/model-small"`, matching the 3.446 ms small
  sample, and `minimal-small` is still defined twice with the `xvfb-run` copy winning. NOT verified:
  there is no comparable large-network total at 1080p this tick - the pair b / c stays the baseline.

* learned: the 31-block small network has been re-measured on the port and it is **1.88x** the large
  one at profile scale (2026-11-10 tick, read of `r2026-11-10-profile-small-c`, exit 0 in 4.1 s,
  entry `port-profile-small`, `bash tools/port_profile.sh 1920 1080`, revision `3ecf0542b68b`, card
  WARN before and after with `idle_waited_s` 105.0, so by the standing gate rule it is a usable
  sample and it counts). Its `model:` line reads `/opt/neuralscreen/model-small` and its report
  header reads `env from policy: NEURALSCREEN_MODEL_DIR` - the policy edit the last four items asked
  for has taken at last, and the run is the proof. Total **3.446 ms** at 1920x1080 (sum of
  per-dispatch spans; fixed-cost probe 0.410 ms against the usual 0.406-0.409 window) against the
  large network's clean **6.494 / 6.522** (`r2026-11-08-profile-1080p-b` / `-c`) and 6.296
  (`r2026-11-10-1-profile`, BUSY gate, quoted for reference only): **0.53, i.e. 1.88x**, in line with
  the 2026-11-09 survey's 1.78x claim and clear of the older October sample (`r2026-10-30-aq` 26.5 ms
  / 37.8 fps against the large network's 24.6). The kernel table is the small graph's own - `block 0
  c32` 0.352 ms and `block 70 c32` 0.339 ms top the per-stage list and the ffn/gemmv rows are the
  small shapes - so the model really swapped rather than the large one re-reading. What this does NOT
  settle: fps and pixel parity on the small network, which is the item above and waits on the box's
  `minimal`-shaped policy entry.

* learned: the window half of the work-scale pair landed and its sample is muddied - the source,
  not the pass, set the frame (2026-11-10 tick, read of `r2026-11-10-4-ws-window`, exit 0, 120
  frames, entry `minimal`, `--source window --size 2560x1440 --work-scale 0.75 --shm`, repo
  `c6cc22341f5e`, worker in sync on patch `f1908586c80c` at port `9d08f41`, card WARN before and
  after, and the item's artifact check passes: both PNGs are **2560x1440 RGBA**). Median **93.9 ms /
  10.6 fps steady** (headline 0.68, mean 1462.5) against the control `r2026-11-08-1440p-window`'s
  **48.3 / 20.7**, but the frame is not a reading of the pass: the capture split is **wait 1337.7 /
  read 8.1** against the control's 0.5 / 9.0, the pipeline used **1% of one core**, and the run's own
  spread flags a one-off **5745.3 ms at frame 93** outside the warm-up - the window the picker chose
  published about 0.7 fps, so the median is taken over frames the compositor dribbled. The worker's
  own line carries the same mud: **70.09 ms mean** with network+composite swinging **8.8 -> 136.9 ms
  inside the one run** (frames 1/2/59 read 11.7/11.7/8.8, frames 29/89/119 read 55.9/43.1/136.9), so
  a busy card sat on top of a starved source and the sample neither vindicates nor refutes the
  port-side resize. The one field that does read is the **read 8.1 against the control's 9.0** (wait
  0.5), the same "the resize has left gst and the read did not move" answer the video leg gave, so
  the route stays a wash to be left off and the window leg is closed rather than repeated. Nothing is
  queued off it: the top item below is unchanged and still waits on the box's policy.

* learned: the port's own resize is built, it runs, and it does not beat the capture chain's - the
  picker-free work-scale route lands **between** the two older routes rather than past them
  (2026-11-10 tick, read of `r2026-11-10-5-ws-video`, exit 0, 300 frames, entry `minimal`,
  `--source video --input-video fixtures/stream-1440p-2s.mp4 --size 2560x1440 --work-scale 0.75
  --headless --shm`, repo `9593992`, worker **in sync** on patch `f1908586c80c` at port `9d08f41`
  - the same stamp `r2026-11-10-3-ws-build` stamped, so the 17 shader modules it read (was 16) are
  this binary's and `resize_rgba8` is dispatchable - card WARN before and after, `idle_waited_s`
  45.0). Median **30.2 ms / 33.2 fps steady** (headline 22.3; the 44.9 ms mean is frame 0's 4006.8
  ms recv, and the spread's maxima in send and recv are that same warm-up frame) against
  `r2026-11-08-1080p-video`'s **27.4 ms / 36.5 fps** (1080p internal, the resize in gst, captured
  on patch `f2cd1f272c4c`) and `r2026-11-07-video-b`'s **35.2 ms / 28.4 fps** (1440p internal, no
  resize, patch `088280e62d50`) - so the network at 1080p with the port doing both bilinear
  dispatches is **5.0 ms cheaper than running it at 1440p** and **2.8 ms dearer than handing it a
  frame gst already scaled**, which is the opposite way round from what the port-side route was
  built for; both controls are earlier builds, so the delta crosses a build as well as the route,
  and that caveat travels with it. The worker's banner is the proof the change is what ran:
  "the client's frame is 2560x1440 and the network runs at 1920x1080, so the colour is resized down
  on the way in and the published image back up (one bilinear dispatch each way)". **The named
  capture split does fall, by 0.5 ms and not by the 2.3 ms the gst resize was priced at**:
  capture **5.9 ms** (send 2.6, recv 33.8 = copy 1.7 + waiting 32.1, display 2.5) against
  video-b's 6.4, where the 1080p-in-gst run read 8.7 for a chain still carrying `videoscale` - so
  the resize has left gst and the pass has taken it back on, and at this size that is close to a
  wash. The item's artifact check passes: `ws-video-after.png` is **2560x1440 RGBA** (colortype 6,
  3,232,828 bytes), so the published frame really comes back at the display size with the work at
  1080p. One one-off of record only: the capture spread's max **38.0 ms at frame 43** against a
  4.8 ms median, outside the warm-up and unexplained, and the same shape the send spread carries at
  frame 14 in `r2026-11-08-1080p-window-b`. Nothing is queued off it and the route is not reverted:
  the video leg's verification is complete and it reads the port-side resize as no win on this
  fixture, while the window leg of the same change,
  `runs/queue/r2026-11-10-4-ws-window.json`, is still in the queue as `manual: true` for the portal
  picker and still waits on a person at the box - if it is read and the window source disagrees
  with this, that is the sample that decides, and if it is never read then the port's
  `fullWidth != workWidth` path is a wash to be left off and the gst route stays the one every
  number on the record was measured on.

* learned: the port takes `fullWidth != workWidth` now, so `--work-scale` no longer needs the
  capture chain to do the resize - the change is made, the patch re-cut to `f1908586c80c` and pushed
  (`8e22ffe` on main), and both verification runs are queued (2026-11-10 tick, code change - no
  device here). Inside the patch: `src/serve.cpp` takes the client's frame at the display size, does
  **one bilinear resize down to the work size** before the proxy expand (`shaders/resize_rgba8.comp`,
  new: RGBA8 in, RGBA8 out, in/out sizes as push constants, texel-centre mapping so a 1:1 call is the
  identity to the byte), runs the network, the composite and the history exactly as before, and
  resizes the composite's output **back up to the frame size** before the readback, the pixel channel
  and the reply (the mid-frame too); `Kernels::resizeRgba8` in `src/kernels.{h,cpp}`, and
  `"resize_rgba8"` added to `Kernels`' fixed module list - a shader that is not in that list is not
  dispatchable, which is what `tests/test_opendlss_port.py` pins and what would have thrown at the
  first scaled frame. What is deliberately unchanged: fullWidth 0 or equal records no resize at all,
  so every earlier run's code path is byte-for-byte what it was, and in the scaled case the two
  resizes are extra dispatches and nothing else; a frame *smaller* than the work size is still refused, with a line
  that names both sizes; and the colour is now the frame size while the motion field stays the work
  size, which is how the client already sends them (protocol.py sizes the colour channel for the full
  frame, loop.py's `work_size` gives the field). Suite **582 passed / 9 failed / 38 skipped**, the
  same nine libGL/SDL2 environment failures this box always has; `g++ -fsyntax-only` clean on
  `serve.cpp` and `kernels.cpp`. **NOT verified: no glslang on this box and no device, so the new
  shader has never been compiled or dispatched** - its first compile is the box's build, which is why
  `runs/queue/r2026-11-10-3-ws-build` says to read the module count as **17** (it was 16) and to
  treat a compile error naming `resize_rgba8` as this change's fault. Queued behind the build:
  `runs/queue/r2026-11-10-4-ws-window.json`, the retired item's own window run (`--size 2560x1440
  --work-scale 0.75`, `manual: true` for the picker), reading the median against
  `r2026-11-08-1440p-window`'s 48.3 ms / 20.7 fps and the capture split against its read 9.0 ms, with
  both PNGs required at 2560x1440. Also of record, because it is a trap for the next editor: the
  repo's own `experiments/opendlss_port/build_linux.sh` is a stale copy whose emitter list reads
  `"64 4 0" "128 4 0"`, where the source of truth `/opt/data/tmp/odl-src/scripts/build_linux.sh`
  reads `"64 4 64" "128 4 64"`; the box builds from the patch, so odl-src is the copy that counts.


* learned: the shm-window reading closes the capture leg - the memfd's read is not cheaper than the
  pipe's (2026-11-10 tick, read of `r2026-11-10-2-shm-window`, exit 0, 120 frames, entry `minimal`,
  `--source window --size 1920x1080 --shm --capture-transport shm`, repo `20c4f6b`, worker in sync on
  patch `a522cd30b`, card WARN before and after, `idle_waited_s` 15). Median **30.3 ms / 33.0 fps
  steady** (headline 13.74; the 69.3 ms mean is frame 0's 4602.6 ms recv) against its control
  `r2026-11-08-1080p-window-c`'s **30.5 ms / 32.8 fps**, and the named reading is the capture split:
  **read 6.6 ms against the control's 5.1** (wait 0.0 against 0.5) - so the frame is unchanged and the
  read did not fall, which is the item's "does not fall" branch. The transport is therefore settled
  as not the lever and the capture leg is closed for good rather than tried in another shape. The
  `capture cpu:` line reads 75% of one core against the control's 25% (window-b read 90%), so that
  field is not a stable comparison either. The portal picker was clicked and the run landed, so
  nothing here waits on a person any more; the other half of the item, `r2026-11-10-1-profile`,
  landed exit 0 at 6.296 ms against b / c's 6.494 / 6.522 and is already on the record. One caveat of
  record only: both PNGs are new blobs (`b1b7a96b` before, `14740a1b` after against the control's
  `b1e9aa01` / `7b9c9cf5`), and a live window at a different moment could not have matched them - so
  the pixel-equality check the item wanted is not available from hashes and no pixel claim is made.

* learned: the rebuilt worker is fixed - the 1080p smoke test landed **exit 0 at 6.296 ms** against
  `-profile-1080p-b` / `-c`'s 6.494 / 6.522, so the patch `a522cd3` build at port `9d08f41` is the one
  the box runs and the `vkQueueWaitIdle ... -4` signature is gone (2026-11-10 tick, read of
  `r2026-11-10-1-profile`, entry `port-profile 1920 1080`, 4.3 s). The fixed-cost probe reads 0.411 ms
  against the usual 0.406-0.409 window and no row is out by its own factor, so the sample is at baseline
  scale; it carries one caveat of record only: `idle_waited_s` 297.9 s and `gpu_before` still **BUSY**
  (46%) when the gate gave up, with `gpu_after` WARN, so by the standing rule this number is not compared
  against earlier runs. The other half of the item is what stays open: `runs/queue/r2026-11-10-2-shm-window.json`
  is still in the queue as `manual: true`, so the shm-window read waits on a person clicking the portal
  picker on the box - nothing on this side can move it.

* learned: the rebuild is queued and the capture comparison is aimed at a fresh binary (2026-11-10 tick,
  no run - no device here). The box's worker is still built from patch `25cf5f62fbc4`, the `.maxnreg 80`
  that loses the device, and `8b6fc8f` reverted it in the repo with nothing rebuilding since - so every
  GPU run dies at frame 0 and `r2026-11-09-shm-window` was one of them. Three requests queued behind that
  diagnosis, the names carrying the order (`tools/auto_runner.py:446` sorts `runs/queue/*.json`):
  `runs/queue/r2026-11-10-0-rebuild.json` (`port-build`, args `[]`, 900 s - read the stamp: it must name
  patch `a522cd3` at port `9d08f41`, in sync, 16 shader modules / 78 PTX kernels), 
  `runs/queue/r2026-11-10-1-profile.json` (`port-profile 1920 1080`, 600 s - the dispatch smoke test, exit
  0 at ~6.5 ms against b / c's 6.494 / 6.522), and `runs/queue/r2026-11-10-2-shm-window.json`
  (`r2026-11-09-shm-window`'s argv character for character plus the same two PNGs, `manual: true`). The
  reading for the last one is `read` against `r2026-11-08-1080p-window-c`'s **30.5 ms / 32.8 fps steady,
  capture split wait 0.5 / read 5.1 ms, chain 25% of one core**, with the unchanged caps (RGBA 1920x1080)
  meaning the before / after PNG hashes must match the control's; if read falls the next move is the
  port's `fullWidth != workWidth` refusal, if it does not fall the capture leg closes for good. If the
  rebuilt worker dies with the same `vkQueueWaitIdle(queue_) failed: -4`, stop queuing: that is the card
  or the driver, not a code question, and it needs the developer. NOT verified: no device here, so no
  rebuild and no profile has actually run - the stamp is unread until `r2026-11-10-0-rebuild` lands.

* learned: the shared-memory capture comparison could not be read - the box is still running the
  binary that loses the device, so the run died before its first frame (2026-11-09 tick, read of
  `r2026-11-09-shm-window`, exit **3** after 10.0 s on repo `5cb5ac2`). It is the first run behind the
  new `--capture-transport shm` route and it produced no number at all: the worker's own banner reads
  "the worker was built from patch `25cf5f62fbc4`, this checkout has `a522cd30bbb2` - OUT OF SYNC",
  and its stderr ends `[worker] serve: vkQueueWaitIdle(queue_) failed: -4` followed by "the worker
  stopped after 0 of 4 reply bytes" - `VK_ERROR_DEVICE_LOST` at the warm-up, the same signature the
  FFN sweep's sixth pair wore at both sizes on that same build. So the transport is neither vindicated
  nor refuted: there is no capture split, no median and no PNG. The cause is a stale binary, not the
  capture change - `8b6fc8f` reverted the cap in the repo and no `port-build` has run since, so the box
  is executing the patch that was already known to lose the device. What the item did establish
  cheaply: a window run with `--capture-transport shm` gets all the way through the portal, the
  memfd handshake and the shared-memory frame channel ("shared memory agreed: 16.6 MB, the frame does
  not go through the pipe") before the worker dies - the capture half of the route survived, and the
  worker is what did not. Card WARN before and after on both probes, so not contention. NOT verified:
  nothing was re-measured here (no device on this box), and no rebuild has been queued - that is the
  item above.

* learned: `--capture-transport {pipe,shm}` is wired to the CLI and the transport comparison is
  queued one variable apart from its control (2026-11-09 tick, code change in `minimal/__main__.py`,
  `minimal/capture.py` and `tests/test_cli_params.py`, commit `0d26324`, suite 582 passed / 9 failed
  / 38 skipped - the same nine libGL/SDL2 environment failures this box always has; the 8 new tests
  are among the passed). `open_capture` gained `capture_transport: str = "pipe"` and hands it to
  `PortalCapture` on both the `wayland` and `window` branches (every other source ignores it), and
  `--capture-transport` sits beside `--capture-no-scale` with argparse `choices=("pipe", "shm")`, so
  an unknown value is a refusal at parse time and the default stays the pipe that every number on
  the record was measured on. The four wiring tests read the transport off a recorder standing in
  for `PortalCapture`, so no compositor and no dialog is needed: the default is `pipe` from either
  portal source, `--capture-transport shm` arrives as `transport == "shm"`, `dma-buf` / `shmem` /
  `PIPE` / empty all exit 2 from argparse, and a synthetic source has no `transport` attribute to
  set. Queued and pushed behind it: `runs/queue/r2026-11-09-shm-window.json` (`manual: true` - the
  window source wants a picker), `r2026-11-08-1080p-window-c`'s argv plus `--capture-transport shm`,
  120 frames at `--size 1920x1080` with before/after PNGs. What it reads, and what it has to beat:
  **30.5 ms / 32.8 fps steady, capture split wait 0.5 / read 5.1 ms**, chain 25% of one core - the
  reading is `read`, which should fall toward a memory copy while the frame time holds or improves;
  the before/after PNG hashes are the check that no pixel moved, and if `read` does not fall the
  transport is settled as not the lever and the capture leg closes for good. NOT verified: no gst
  and no compositor on this box (the suite skips the transport probe for want of `gst-launch-1.0`),
  so the CLI was exercised only through the recorder and argparse - no `gst-launch` has run on the
  memfd route, and the comparison is unmeasured until the window run lands.

* learned: the shared-memory capture is built, and the route is the memfd; the pipe stays the
  default (2026-11-09 tick, code change in `minimal/capture_wayland.py` with
  `tests/test_capture_wayland.py`, commit `fc59861`, suite 574 passed / 9 failed / 38 skipped -
  the same nine libGL/SDL2 environment failures this box always has). `PortalCapture` now takes
  `transport=` (`pipe` default, `shm` the option): on `shm` the chain's end becomes
  `fdsink fd=<memfd> sync=false` and the reader takes each frame with one `pread` at its own
  offset, so a frame's boundaries are the reader's arithmetic instead of a byte count, and the
  wait/read split the report prints survives intact. **`shmsink` was the item's named alternative
  and is rejected for a reason worth keeping**: it hands the segment over its own socket protocol,
  so a client would either reimplement that framing or run `shmsrc` as a second gst process whose
  pipe re-adds exactly the copy the change exists to remove - and a hand-written protocol client
  could not be tested here at all, because this box has no gst. The memfd is single-process and
  its read path is testable without a compositor, which is the item's own testability rule.
  Kernel behaviour verified here (6.12): sequential writes into a memfd at growing offsets, one
  `pread` returns the whole frame, and `fallocate(PUNCH_HOLE|KEEP_SIZE)` frees the consumed pages
  without moving the file's size - so the memfd does not accumulate 8.3 MB a frame for the length
  of the run, and the punch cannot race a writer that only ever moves forward. A `memfd_create`
  that fails, or a chain that will not start, falls back to the pipe with one line saying so.
  Two things also fell out of it: `_start_pipeline` was leaking the `mkstemp` descriptor it keeps
  the pipeline's stderr log open on (one per capture), and the transport defaults now live on the
  class as well as in `__init__`, so a test double built without `__init__` is on the pipe route
  rather than raising `AttributeError` - four existing pipe tests in `tests/test_capture_pipe.py`
  and `tests/test_pipeline_mock.py` build exactly such objects, and they are what caught it.
  NOT verified: no gst and no compositor here, so no `gst-launch` has ever written into one of
  these memfds - the read path was driven against a writer that behaves as `fdsink` does, not
  against `fdsink`. The option is also unreachable until it is wired to the CLI, which is the
  item below.


* learned: the FFN sweep's sixth pair came back **dead at both sizes** - a crash, not a number - so 80 against 64 on the C=256 R4 entry is unmeasured and the sweep is stopped pending one word from the developer (2026-11-08 tick, read of `r2026-11-08-ffn8-0-build`, `-1-720p` and `-2-1080p`). The build landed in sync (`25cf5f62fbc4`, 16 shader modules / 78 PTX kernels, `ffn_e4m3_C256_R4` and its `+proj` sibling both emitted), and both profiles are exit **1** on the same line: `error: vkQueueWaitIdle(queue_) failed: -4` (VK_ERROR_DEVICE_LOST), in 3.6 s and 3.9 s, immediately after the fixed-cost probe read its usual **0.421 ms** at 720p (1.05 us per dispatch) and **0.409** at 1080p - so the port dies at the first real dispatch and prints no kernel table at all, which is why this pair carries neither a total nor a row. `gpu_before` and `gpu_after` are WARN on both (signal-desktop 155.0 MiB, chromium 60.0 MiB, resident but not contending) and `idle_waited_s` 0.0, so neither sample fails the idle gate - the shape is a repeatable fault, not a contended card and not a cold one. **The signature is new**: every earlier `port-profile` run of this entry on `origin/results` exits 0, and `vkQueueWaitIdle` appears nowhere else in `runs/` but these two reports and their stderr logs (the only other hits are Wine DLLs inside `r2026-10-11-a`). The one build carrying the `.maxnreg 80` on the C=256 R4 entry is therefore the first to die this way, at both sizes minutes apart - the change is the prime suspect, and it is NOT proven to be the kernel rather than the card, because both samples are the same build and nothing here can re-run the previous one. What is needed is not another number: the revert of that emitter argument (in the patch and its source of truth at `/opt/data/tmp/odl-src`) is a fenced-file edit, and the item that named those two files was retired to a learned line by the previous tick while its own reading condition was still unmet, so this tick may not make the change. The last clean reading of the family stands as it was: `r2026-11-08-ffn7-1-720p` total **3.385 ms** (that row 0.310), `-ffn7-2-1080p` total **6.267** (row 0.607).

* learned: the FFN sweep's sixth change is made and queued - the C=256 R4 entry's cap goes 64 -> 80 (2026-11-08 tick, no run - no device here). `scripts/build_linux.sh`'s emitter list now reads `"64 4 80" "128 4 64" "256 3 80" "256 4 80"`, one emitter argument moved and one change per build, and the entry feeds both its emitter calls, so `ffn_e4m3_C256_R4.ptx` and its `+proj` sibling both move. Edited at `/opt/data/tmp/odl-src`, the one commit amended (`058df08` -> `25cf5f6`), the patch re-cut with `git format-patch -1` into `experiments/opendlss_port/linux-port.patch` - exactly three lines differ, the `From` sha, the `blob index` and the tuple - and pushed, so every port run stamps OUT OF SYNC until `r2026-11-08-ffn8-0-build` lands and the stamp reads patch `25cf5f6` at port `9d08f41`. The build plus the same 720p / 1080p profile pair is queued behind it, the names carrying their order. Suite 564 passed / 9 failed / 37 skipped, the same nine libGL/SDL2 environment failures this box always has; the PTX count stays 78, since only an emitter argument moved. Why 80 on C=256 R4 next: it is the sweep's last register-cap entry, its R3 sibling keeps its own 80, and the C=64 and C=128 R4 entries are already read at their candidates; after it the sweep goes to the `.maxntid` argument and then the `proj` emitter pair as its own variable. NOT verified: no device here, so no kernel has been re-timed - 80 against 64 on this entry is unmeasured until `r2026-11-08-ffn8-1-720p` and `-2-1080p` land.

* learned: the FFN sweep's fifth pair landed and the reading is flat-to-good - cap-80 on the C=64 R4 entry moves nothing beyond the noise bar, the fourth change's revert is confirmed by the same table, and by the item's own branch the sweep moves on rather than reverting (2026-11-08 tick, read of `r2026-11-08-ffn7-1-720p` and `-ffn7-2-1080p`, both exit 0, both `idle_waited_s` 0.0, gpu_before WARN on both; `-2`'s `gpu_after` reads BUSY at 30%, recorded, and that sample counts anyway because its total is at baseline scale and its untouched rows are flat). **720p is the reading**: total **3.385 ms** against the last clean pre-change 720p table `r2026-11-08-ffn4-1-720p`'s **3.388**, with the fixed-cost barrier probe identical (0.409 against 0.408). The change's own two rows are the C=64 R4 pair: `ffn_ptx 64512x64 e2 r4` **0.047** against **0.048** and `ffn_ptx 64512x64 e2 r4 +proj` **0.159** against **0.156** - both inside the 0.03 ms noise bar, so 80 pays nothing on this entry at this size and it is NOT the bad direction, which is the item's "inside the bar" case: nothing is reverted and `"64 4 80"` stays. Every row the change does not touch comes back inside 0.003 ms (`ffn_ptx 4032x256 e8 r4` 0.310 against 0.309, `ffn_ptx 16128x128 e4 r4` 0.044 against 0.043), with the c64 / c128 stage rows held to the same bar (block 8 c64 0.064 against 0.063, block 14 c128 0.049 against 0.049). **The revert half of the fifth change is confirmed by the same table**: `ffn_ptx 16128x128 e4 r4 +proj` reads **0.247** against `r2026-11-08-ffn6-1-720p`'s cap-80 **0.316** and the pre-fourth-change **0.250** - the 64 value restored, so `"128 4 64"` is right and the fourth change's -0.066 ms penalty is gone. **The 1080p half is a countable sample and it corroborates**: total **6.267 ms** against `r2026-11-08-ffn5-0-1080p`'s 6.315, probe 0.408 against 0.407, the change's own `ffn_ptx 138240x64 e2 r4` **0.086** against **0.101** (-0.015, inside the bar) and its `+proj` **0.314** against 0.312 (+0.002), untouched `ffn_ptx 8640x256 e8 r4` 0.607 against 0.607 and `34560x128 e4 r4 +proj` 0.418 against 0.418 - so unlike the fourth pair's three inflated attempts (ffn6-2's 30.165 ms) this 1080p table is at baseline scale and inside the bar on both halves, and it says the same thing as 720p. Next candidate written into section 1: `.maxnreg 80` on the C=256 R4 entry, with the two files named. NOT verified: no device here, so nothing was re-timed this tick.


  **The ceiling, so the sweep is not mistaken for the road to 60.** Every change it can make moves
  a few rows by 0.04-0.10 ms against a whole pass of 6.5 ms at 1080p and a 10.7 ms gap to 16.7,
  while the instrument's noise bar is 0.03 ms and the shared card adds 0.04-0.06. It is a real
  lever, and a small one: its entire span is a few tenths of a millisecond. If the candidates run
  out without a win, what matters next is the pass's structure - the dispatch count and the gaps
  between dispatches - not another register cap.

* learned: the FFN sweep's fifth change is made and queued - `.maxnreg 80` on the C=64 R4 entry,
  with the fourth change's C=128 R4 entry reverted to 64 in the same patch (2026-11-08 tick, no run
  - no device here). `scripts/build_linux.sh`'s emitter list now reads `"64 4 80" "128 4 64"
  "256 3 80" "256 4 64"`, one emitter argument moved and one change per build, and the entry feeds
  both its emitter calls, so `ffn_e4m3_C64_R4.ptx` and `ffn_e4m3_C64_R4_proj.ptx` both move. Edited
  at `/opt/data/tmp/odl-src`, the one commit amended (`5cbae49` -> `058df08`), the patch re-cut with
  `git format-patch -1` into `experiments/opendlss_port/linux-port.patch` - exactly three lines
  differ, the `From` sha, the `blob index` and the tuple - and pushed, so every port run stamps OUT
  OF SYNC until `r2026-11-08-ffn7-0-build` lands and the stamp reads patch `058df08` at port
  `9d08f41`. The build plus the same 720p / 1080p profile pair is queued behind it, the names
  carrying their order. Suite 564 passed / 9 failed / 37 skipped, the same nine libGL/SDL2
  environment failures this box always has; the PTX count stays 78, since only an emitter argument
  moved. Why 80 on C=64 next: the C=128 R4 entry was the entry the third change moved at both sizes
  but cap-80 read worse there on its clean 720p sample, so the entry with the most room left is the
  C=64 R4 sibling, while C=256 R4 stays at 64 and the `.maxntid` argument and the `proj` pair stay
  behind all of it. NOT verified: no device here, so no kernel has been re-timed - 80 against 64 on
  this entry is unmeasured until `r2026-11-08-ffn7-1-720p` and `-2-1080p` land.

* learned: the FFN sweep's fourth pair has landed - the 720p half reads the change as worse and the
  1080p half is contended, so one second identical run is queued under the item (2026-11-08 tick, read
  of `r2026-11-08-ffn6-0-build`, `-1-720p` and `-2-1080p`). All three exit 0, `gpu_before` WARN and
  `idle_waited_s` 0.0, and the build landed in sync (patch `499bd294cc3` at port `9d08f41`, 16 shader
  modules / 78 PTX kernels), so unlike the earlier contended pairs these profiles measured the change
  they were queued for. **720p is a clean single-variable sample and it says the cap-80 change pays
  nothing**: `ffn_ptx 16128x128 e4 r4 +proj` reads **0.316 ms** against `r2026-11-08-ffn4-1-720p`'s
  **0.250** (+0.066, twice the 0.03 noise bar, in the bad direction), its sibling `e4 r4` **0.051**
  against **0.043** (+0.008, inside the bar), the pass total **3.480** against **3.388**, and every row
  the change does not touch comes back inside 0.005 ms (`ffn_ptx 4032x256 e8 r4` 0.309 -> 0.311,
  `ffn_ptx 64512x64 e2 r4 +proj` 0.156 -> 0.161, `gemmv_ptx 1056x512->512 f5` 0.186 flat,
  `block32_ptx 16128w f74` 0.169 -> 0.171) with the barrier probe 0.408 -> 0.409 - so the one row that
  moved is the change's own and the reading is that 80 is worse than 64 on the C=128 R4 entry at this
  size. **The 1080p half is not a number**: total **30.165 ms** against `ffn5-0-1080p`'s **6.315**
  (4.8x), `block32_ptx 34560w f74` **5.460** against **0.351** (15.6x) and `ffn_ptx 8640x256 e8 r4`
  **2.005** against **0.607**, every row up by its own factor while the fixed-cost probe sits at 0.406 -
  the signature `r2026-11-08-ffn5-1-1080p` and `-ffn4-2-1080p` both wore, so it is quoted nowhere and
  the item's own clause applies. Queued and pushed behind it: `r2026-11-08-ffn6-2-1080p-b`
  (`port-profile 1920 1080`, same binary, the item's "a second identical run may be queued"), so the
  item stays standing on that sample. If it comes back inflated too, the pair has no 1080p number and
  the item stops there for a human; if it lands at baseline scale the next tick reads it and, on the
  present 720p reading, reverts the C=128 R4 entry to 64 rather than taking the next candidate. NOT
  verified: no device here, so nothing was re-timed this tick.

* learned: the FFN sweep's fourth change is made and queued - the C=128 R4 entry's cap goes 64 -> 80
  (2026-11-08 tick, no run - no device here). `scripts/build_linux.sh`'s emitter list now reads
  `"64 4 64" "128 4 80" "256 3 80" "256 4 64"`, one emitter argument moved and one change per build,
  and the entry feeds both its emitter calls, so `ffn_e4m3_C128_R4.ptx` and
  `ffn_e4m3_C128_R4_proj.ptx` both move. Edited at `/opt/data/tmp/odl-src`, the one commit amended
  (`b7e051c1` -> `499bd2949cc3`), the patch re-cut with `git format-patch -1` into
  `experiments/opendlss_port/linux-port.patch` (the diff is the emitter line plus the two `From` /
  `index` header lines) and pushed, so every port run stamps OUT OF SYNC on patch `b7e051c1` until
  `r2026-11-08-ffn6-0-build` lands and the stamp reads patch `499bd2949cc3` at port `9d08f41`. The
  build plus the same 720p / 1080p profile pair is queued behind it, the names carrying their order.
  Suite 564 passed / 9 failed / 37 skipped, the same nine libGL/SDL2 environment failures this box
  always has; the PTX count stays 78, since only an emitter argument moved. Why 80 here and nowhere
  else: C=128 `e4` is the entry the third change moved at both sizes and it paid at both (`+proj`
  0.551 -> 0.418 at 1080p, 0.313 -> 0.250 at 720p), so it is the entry with the most room, while the
  C=64 and C=256 R4 entries stay at 64 and the `.maxntid` argument and the `proj` pair stay behind
  both. NOT verified: no device here, so no kernel has been re-timed - 80 against 64 on this entry is
  unmeasured until `r2026-11-08-ffn6-1-720p` and `-2-1080p` land.

* learned: the third change's 1080p half landed clean on its first sample and the new caps pay at
  that size too, so nothing is reverted and the next knob is 80 on the C=128 R4 entry (2026-11-08
  tick, read of `r2026-11-08-ffn5-0-1080p` and `-1-1080p`, both exit 0, entry `port-profile 1920
  1080`, `gpu_before` WARN and `idle_waited_s` 0.0 on both). **ffn5-0 is the usable sample**: total
  **6.315 ms** against `r2026-11-08-ffn-2-1080p`'s **6.550**, barrier probe **0.407** against 0.409
  (inside the 0.406-0.409 window), all 120 (kernel, args) rows present - and the row the third change
  was made for moves in the good direction, four times the noise bar: `ffn_ptx 34560x128 e4 r4 +proj`
  **0.418** against **0.551** (-0.133 ms, -24%), its sibling `e4 r4` **0.076** against 0.090, and the
  ten c128 stage rows it sits in each fall ~0.014 (block 14 c128 0.103 -> 0.087 down to block 13 c128
  0.084 -> 0.071). The revert half is invisible here as it was at 720p - `ffn_ptx 8640x256 e8 r4`
  **0.607** against **0.613** and `ffn_ptx 138240x64 e2 r4 +proj` 0.312 against 0.318, both flat, and
  `.maxnreg 64` is what that kernel carried in the baseline too, so the sample reads the two new caps
  and not the 48 -> 64 step. Nothing regressed: the largest rise anywhere is `gemmv_ptx 640x4096->1024
  f5 s4` +0.013. **ffn5-1 is the discarded `ffn4-2-1080p`'s signature and is quoted nowhere**: total
  **30.677 ms** (4.7x) with the fixed-cost probe unmoved (0.409) and every row up by its own factor
  (`block32_ptx 34560w f74` 0.352 -> 5.463, 15.5x; `upsampleResidual` 0.050 -> 0.839, 17x) - a
  contended card wearing a WARN gate, so the pair yielded one sample and it is the first. Caveat: ~14
  rows the change does not touch moved 0.012-0.017 (largest `qkv_ptx 40w x16 K512` 0.365 -> 0.349), a
  little over the item's 0.01 bar, but all in the same direction as the change's own rows with the
  probe held, so they are read as one sample's noise rather than as a second effect.

* learned: the FFN sweep's third change is a clear win at the size that read it cleanly, and its
  1080p half did not land at all - a contended card, not a number (2026-11-08 tick, read of
  `r2026-11-08-ffn4-0-build`, `-1-720p` and `-2-1080p`). All three exit 0, `idle_waited_s` 0.0 and
  `gpu_before` WARN on all three, and the build landed in sync (`b7e051c1`, the patch applied, so
  unlike the two earlier pairs these profiles measured the change they were queued for). **720p is a
  clean single-variable sample and it says the revert pays**: `ffn_ptx 4032x256 e8 r4` reads
  **0.309 ms** against `r2026-11-08-ffn3-1-720p`'s cap-48 **0.464** (-33%, -0.155 ms) and the pass
  total **3.388** against `r2026-11-08-profile-720p`'s **3.620**, while every row the change does not
  touch comes back inside 0.003 ms (`block32_ptx 16128w f74` 0.169 against 0.170, `gemmv_ptx
  1056x512->512 f5` 0.186 against 0.184, `qkv_ptx 77w x8 K256` 0.113 against 0.112, `block32_ptx
  16393w f48` 0.162 against 0.162) and the fixed-cost barrier probe reads 0.408 against 0.406 - so
  the cap-48 build's 0.464 was not a slow-card artifact and `.maxnreg 48` was costing the C=256 R4
  kernel about 0.16 ms at 720p as well as the 0.354 ms it cost at 1080p, which is the same direction
  twice and makes the revert the keeper. **The new caps are quiet at this size**: `ffn_ptx
  64512x64 e2 r4` **0.048** against 0.051 and `ffn_ptx 16128x128 e4 r4` **0.043** against 0.050, both
  inside the 0.03 noise bar, and of their `+proj` siblings `64512x64 e2 r4 +proj` **0.156** against
  0.159 is also flat while `16128x128 e4 r4 +proj` **0.250** against 0.313 is the one C=64 / C=128
  row that moved by more than noise, in the good direction. **The 1080p half is unusable and it is the
  whole table, not one row**: total **28.123 ms** against `r2026-11-08-ffn-2-1080p`'s 6.550 (4.3x),
  `block32_ptx 34560w f74` 5.448 against 0.351 (15.5x), `block32_ptx 34945w f48` 3.089 against 0.337,
  `upsampleResidual` 0.832 against 0.049 (17x), `ffn_ptx 8640x256 e8 r4` 1.741 against 0.613 - every
  row up, each by its own factor - with the dispatch-bound barrier probe identical (0.409 against
  0.408) and `gpu_after` reading BUSY at 93% where `-ffn3-2-1080p` read 72%. A fixed-cost probe that
  does not move under a table that inflates 2-15x is a throttled or contended card wearing a WARN
  gate, the state `-ffn-720p` was in, and not a single-variable signature - so neither the revert nor
  the caps has a 1080p number, the run is quoted nowhere, and the queue is re-aimed at the missing
  half instead of at the next knob. Standing: the caps are unread at the size the change was made for,
  and the ~4x inflation landed after a 720p run that was itself at baseline scale, so the two profiles
  of one build differ by where the contention fell and not by anything the build does.

* learned: the FFN sweep's second change came back WORSE at the one size that can read it, so the cap
  is reverted and the sweep moves on to the family's other kernels (2026-11-08 tick, read of
  `r2026-11-08-ffn3-0-build`, `-1-720p` and `-2-1080p`). All three exit 0, the build landed in sync
  (patch `2c263a21`, 16 shader modules / 78 PTX kernels), `idle_waited_s` 0.0 on both profiles and
  gpu_before WARN on both; the 1080p one's `gpu_after` reads BUSY at 72%, recorded because the plan's
  standing rule says to - the request's own gate invalidates on a BUSY *before* only, and the
  fixed-cost control below is what says the sample is still a reading. At 1080p the C=256 expert FFN
  reads `ffn_ptx 8640x256 e8 r4` **0.967 ms** against `r2026-11-08-ffn-2-1080p`'s **0.613** on the 64
  build - **+0.354 ms, +58%**, twelve times the 0.03 noise bar - and the pass total **6.792** against
  **6.550**. The row is the whole of it: no other kernel row moved by more than 0.014 ms (the largest
  are qkv_ptx 40w x16 K512 0.365 -> 0.351, gemmv_ptx 2160x512->512 f5 0.288 -> 0.278 and its own
  sibling ffn_ptx 138240x64 e2 r4 0.099 -> 0.085), the added ~0.35 ms is visible as the 16 c256 stage
  rows each rising ~0.02 (block 15 c256 0.072 -> 0.099 and its fifteen siblings), and the barrier
  probe is identical (0.408 against 0.409) - a single-variable signature, not a contended run. At
  720p the change is invisible: total **3.619** against `profile-720p`'s **3.620** and
  `ffn_ptx 4032x256 e8 r4` **0.464** against the pre-change `e8 r3` **0.461**, and this 720p sample
  is usable where the previous one was not - its rows land at baseline scale (`block32_ptx 16128w
  f74` 0.170 against 0.170), which is the test the queue note had set. So `.maxnreg 48` costs the
  C=256 R4 kernel at 1080p and buys nothing at 720p; the reading is the direction, since one pair
  cannot separate the cap from the clock. Third change made: `scripts/build_linux.sh`'s emitter list
  now reads `"64 4 64" "128 4 64" "256 3 80" "256 4 64"` - the 48 reverted, and the C=64 / C=128 R4
  kernels capped at 64 for the first time (their `0` meant the directive was omitted entirely:
  `ptxgen.py`'s `if max_regs:` and `ffn_e4m3.py` passes the argument through). 64 is the value the
  family's own comment already claims - `src/kernels.cpp`'s `ffnRowTiles()` says "build_linux.sh
  emits the R4 kernel at .maxnreg 64" - so that comment debt clears without a comment edit, and the
  same cap on all three entries keeps it one change. The item's other debt (its 1.431 ms quote for
  the C=256 1080p row, where b / c read 0.694) goes with the item, which this tick deleted. Edited at
  `/opt/data/tmp/odl-src`, the one commit amended (`2c263a21` -> `b7e051c1`), the patch re-cut into
  `experiments/opendlss_port/linux-port.patch` (patch id `2c263a2182cf` -> `2b6cd6b90c00`; the diff is
  the emitter line plus the two `From` / `index` header lines), pushed, and the build plus the same
  720p / 1080p pair queued behind it, the names carrying the order. Suite 564 passed / 9 failed /
  37 skipped, the same nine libGL/SDL2 environment failures this box always has. NOT verified: no
  device here, so neither cap has been re-timed - the revert and the first cap are unmeasured until
  `r2026-11-08-ffn4-2-1080p` lands.

* learned: the FFN sweep's first change came back neutral-to-better, so its successor is made and
  queued (2026-11-08 tick, read of `r2026-11-08-ffn-0-build`, `-1-720p` and `-2-1080p`, all exit 0,
  all WARN card before and after, `idle_waited_s` 0.0 - so all three pass the gate, and the 720p one
  still is not usable, below). The build landed in sync (stamp `f687b4340237`, 16 shader modules / 78
  PTX kernels), so unlike the void first pair these profiles measured the change. At 1080p the C=256
  expert FFN reads `ffn_ptx 8640x256 e8 r4` **0.613 ms** against `-profile-1080p-b`'s `e8 r3`
  **0.694** (-12%, -0.081 ms) and the pass total **6.550 ms** against b / c's 6.494 / 6.522 - inside
  the run-to-run spread, so R4 is not worse and the sweep continues rather than reverting. The 720p
  half is not evidence about the change: **6.191 ms** against `profile-720p`'s 3.620 with every one of
  its kernel rows ~1.7x (`block32_ptx 16128w f74` 0.170 -> 0.361, `gemmv_ptx 1056x512->512 f5` 0.186
  -> 0.333, `qkv_ptx 77w x8 K256` 0.114 -> 0.200) while the fixed-cost barrier probe does not move
  (0.407 against 0.409 ms, 1.02 us each) - a slow-card run wearing a WARN probe, which is a state the
  idle gate cannot see - and the void `-ffn-720p` read 1.437 ms for a row `profile-720p` reads at
  0.461, so 720p rows swing 3x across runs on one binary and that size cannot carry a comparison.
  Second change made: `scripts/build_linux.sh`'s emitter list now emits `"256 4 48"` where it emitted
  `"256 4 64"` (the C=256 R4 kernel's `.maxnreg`), edited at `/opt/data/tmp/odl-src`, the one commit
  amended, the patch re-cut (`git format-patch -1` into `experiments/opendlss_port/linux-port.patch`)
  and pushed - **id moves f687b434 -> 2c263a21**, so every port run stamps OUT OF SYNC until
  `r2026-11-08-ffn3-0-build` lands - and the build plus the same 720p / 1080p profile pair is queued
  behind it, the names carrying the order. Suite 564 passed / 9 failed / 37 skipped, the same nine
  libGL/SDL2 environment failures this box always has; the PTX count stays 78, since only one emitter
  argument moved. Two debts left in the patch for whoever makes the third change: `src/kernels.cpp`'s
  `ffnRowTiles()` comment still says "build_linux.sh emits the R4 kernel at .maxnreg 64", which this
  change makes wrong, and the plan's own item quoted the 1080p baseline C=256 row as 1.431 ms where
  b / c read 0.694 (1.431 is the cold 13.733 run). NOT verified: no device here, so the cap's effect
  on the kernel is unmeasured until the pair lands.

* learned: the sweep's first pair measured the wrong binary, because the runner runs the queue in
  name order and `ffn-build` sorts last (2026-11-08 tick, read of `r2026-11-08-ffn-720p`,
  `-ffn-1080p` and `-ffn-build`, all exit 0). `tools/auto_runner.py:446` is
  `sorted((worktree / "runs" / "queue").glob("*.json"))`, so the three ids ran in the order
  `-1080p` (15:21:34), `-720p` (15:21:42), `-build` (15:21:54) - the prerequisite last, in direct
  contradiction to the note in its own `request.json` ("It needs r2026-11-08-ffn-build to have landed
  first"). The profiles' own output is the proof: both still name the C=256 expert FFN
  `ffn_ptx 4032x256 e8 r3` at 720p and `ffn_ptx 8640x256 e8 r3` at 1080p, and the 1080p total is
  **6.530 ms** against the pre-change binary's 6.494 / 6.522 - the same code, so no R3-vs-R4
  comparison exists yet and R4's direction is still unmeasured. The 720p total (**17.042 ms against
  3.620 ms**) is not a measurement at all: its `gpu_after` probe reads BUSY at 60%, which by this
  plan's own gate rule invalidates the sample, and that run's card was contended throughout. So the
  item's second change is not available and the item stands (nothing was edited in
  `/opt/data/tmp/odl-src` this tick). Re-queued so the name IS the order:
  `r2026-11-08-ffn-0-build`, `-1-720p`, `-2-1080p`. Rule for any future multi-run item: a queue id
  cannot express a dependency unless its name sorts right - alphabetical order is the run order, and
  a prerequisite whose id ends in a letter lands last.

* learned: the FFN sweep's first change is made in the source and queued, one change per build
  (2026-11-08 tick, no run - no device here). `ffnRowTiles()` no longer special-cases C=256, so the
  family's largest kernel takes the R4 variant (`warps = E * rowTiles = 32`, the A tile's full 64
  rows instead of 48) and the `.maxnreg 64` that goes with it, where C=64 and C=128 already were.
  Edited at `/opt/data/tmp/odl-src/src/kernels.cpp`, the one commit amended, the patch re-cut and
  pushed: id moves `f2cd1f27 -> f687b434`, so every port run stamps OUT OF SYNC until
  `r2026-11-08-ffn-build` lands. The build needs no new emitter entry - `scripts/build_linux.sh`
  already emits `"256 4 64"` beside `"256 3 80"`, so only the selection moved and the PTX count
  stays 78. The queue carries the build and the pair (`-ffn-720p` against 3.620 ms, `-ffn-1080p`
  against 6.494 / 6.522), and the item above says what reads them. Suite 564 passed / 9 failed /
  37 skipped, the same nine libGL/SDL2 environment failures this box always has. NOT verified: no
  device here, so no kernel has been re-timed - R4 against R3 is unmeasured until the pair lands.

* learned: the pass is area-bound and the three sizes settle it - kernels, not dispatch structure
  (2026-11-08 tick, read of `r2026-11-08-profile-720p`, exit 0: 3.620 ms against 6.494/6.522 at
  1080p and 9.714 at 1440p; the full reading is at the top of Learned).

* **60 fps is the goal, restated 2026-11-08 with the constraint and the caveat: "60fps is the goal,
  or as close as we can get to it, with 1440p output. I accept that it might not be achievable."**
  So: 1440p *output* is fixed, 60 is the target rather than a gate, and the task is to get as close
  as the architecture allows. That also settles the inside of the pipeline - the output is what must
  be 1440p, so an internal 1080p pass scaled to a 1440p output is in scope, which is the largest
  measured lever. The earlier position ("aim for max FPS, accepting that 60 may not be reached") is
  superseded in framing but not in substance: the caveat stands.

  **Where that leaves the ceiling, from measured numbers only.** Best measured frame so far is
  **27.4 ms / 36.5 fps at 1440p output** (`r2026-11-08-1080p-video`, 1080p internal, present scaled
  by the renderer), against 35.2 ms / 28.4 fps at 1440p internal. 60 fps needs 16.7 ms, so 10.7 ms
  is still on the table and the ranked levers do not obviously add up to it. Reading the two
  worker logs frame-for-frame is what says why, and it moves the target:

  | stage | 1440p (frame 299) | 1080p (frame 299) | pixels scaled would be |
  |---|---|---|---|
  | proxy | 2.2 ms | 1.7 | 1.2 |
  | network+composite | 11.5 | 9.9 | 6.5 |
  | readback | 3.6 | 1.7 | 2.0 |
  | reply | 2.0 | 0.7 | 1.1 |

  Readback, reply and proxy scale roughly as pixels demand. **The network does not**: 11.5 -> 9.9 is
  14% off for 44% fewer pixels, where a pixel-bound pass would be 6.5. NGX scales - 7.1 ms at 1440p,
  4.6 at 1080p - so this is the port's own shape, not the model's. The gap to NGX is therefore 1.6x
  at 1440p (12-13.5 against 7.1, or 9.75 against 7.1 on the profile's own sum) but **2.15x at 1080p
  (9.9 against 4.6)**, because NGX gets cheaper with the frame and the port does not. That is
  consistent with ~5 ms of the port's network being independent of resolution, which would make it
  the largest single item in the project - larger than the "close the NGX gap, ~2.6 ms" item this
  plan used to rank second.
  **The repeat pair has run and the contradiction is resolved: the dearer 1080p reading was a cold
  clock.** `r2026-11-08-profile-1080p-b` and `-c` (same entry, args and binary as the 13.733 run,
  queued directly behind each other) read **6.494 ms** and **6.522 ms** - a 0.03 ms equal pair, both
  *below* the 1440p run's 9.714 ms, which is the direction the pixels demand. The one field that
  differs is the one the queue note named: the 13.733 run waited **45.0 s** in the idle gate where b
  and c waited **0.0 s**, so the outlier is the run that woke a cold card. So the earlier cross-size
  table stands (a smaller frame is cheaper, roughly as area says - 6.5/9.714 = 0.67 against 0.56 for
  the pixels), and the "the pass is not pixel-bound / a smaller frame is dearer" reading built on the
  single 13.733 sample is withdrawn. What the pair does not touch: the worker-line table above
  (network 11.5 -> 9.9 for 44% fewer pixels) is a *wall-clock* measurement from a different
  instrument, and the profile route runs with barriers on, so it sees span cost and not the gaps
  between dispatches - consistent with that ~5 ms being gaps rather than spans, but not evidence
  either way. Nothing is queued off this reading: the only lever it names that is not already
  measured (the port's `fullWidth != workWidth` refusal, so `--work-scale` can do the 1080p pass'
  resize inside the pass) is a port change that needs a device.

  Two further instructions came with it, and both change what is buildable:

  * **A quality cost is acceptable when it is a setting.** "Some decisions might result in a human
    negative perceived output, so they can be switched in settings." So the choices that trade
    picture for speed are no longer blocked on a call: they get built behind a switch, defaulted
    deliberately, and the user turns them off if the picture offends. That covers upscaling, a
    reduced internal resolution, a coarser motion field, and a downscaled mid-frame. It does not
    cover anything irreversible: a setting that silently costs picture quality with no switch is
    still the thing to avoid.
  * **A periodic survey of what is out there is wanted.** "It is also acceptable to review what is
    out there on the internet periodically, there are lots of dlss5 projects out there." The
    Skynizz/optiscaler-dlss5 review (cards t_abbb86af, t_0a3913f0) was a one-off; this asks for it
    to recur. Set up as its own schedule rather than a ticker item, because a survey is not a
    measurement and does not belong in a queue that runs every two minutes.
    **Not the ticker's to do (2026-11-08):** a recurring schedule is a Hermes cron job and this
    tick is not allowed to create one, so the survey stays unbuilt until the developer adds it
    (or says where it should live). Everything else in this item is the ticker's.

  **The ranked levers toward 16.7 ms, from measured numbers only:**

  1. **Run the pass internally at 1080p and let the present scale it up - ~51 fps against ~38.**
     `bg` (1080p, pixels, `--shm`) is **19.5 ms** against `be`'s (1440p, pixels, `--shm`) **26.4 ms**.
     That is the largest single lever measured on the product path, it needs no change to the
     worker's arithmetic, and the upscale is free: the client's present is
     `SDL_RenderCopy(renderer, texture, None, None)`, which stretches the texture to the window -
     so a 1080p frame in a 1440p window costs nothing to scale. What blocks it today is one assert
     and one refusal: the client raises "the screen changed size" when the frame is not its
     configured size, and the port refuses `fullWidth != workWidth` outright
     (`serve.cpp` "No NGX upscaling"). Neither is fundamental. Quality cost: real, and exactly what
     the settings instruction covers.
     **Both client-side halves are in now** (2026-11-08 tick): the present states the stretch
     (`SDL_RenderSetLogicalSize` + the linear scale hint, which is what makes a 1080p frame
     present correctly in a 1440p window), and the capture makes a named `--size` the run's
     frame size instead of letting the compositor's reported size win - so
     `NEURALSCREEN_SIZE=1920x1080 ./neuralscreen.sh` runs the pass at 1080p and presents it on
     the 1440p desktop, with no port change (full and work are the same 1080p). What is left is
     the port's refusal, which would let `--work-scale` do the same thing with no capture-side
     resize at all - a port change, and a device to verify it on. **Measured end to end**
     (2026-11-08 tick, read of `r2026-11-08-1080p-window-b`, exit 0, 120/0 frames,
     `--source window --size 1920x1080 --shm`, patch f2cd1f27 in sync, card WARN before and
     after, both PNGs back): the pass ran at 1080p and the present stretched it into the 1440p
     window with no port change - the worker banner reads `window stream reports no size; using
     the requested 1920x1080`. Median **36.2 ms / 27.7 fps steady** (headline 12.63) against
     `r2026-11-03-live-1440p`'s 46.6 ms / 21.5 fps, so the lever is real on a real source - but
     it is not free, and the price lands where `1080p-video` guessed: the gst chain used 8.52 s
     over 9.50 s = **90% of one core** for the `videoscale`, work that runs while the worker
     waits. Stages: capture 7.6 (split wait 0.7 / read 6.9), send 2.8, recv 22.9 (the worker's
     own 21.71 ms mean), display 3.5. The same-build companion has since landed:
     `r2026-11-08-1440p-window` (same patch f2cd1f27, same 1024 KiB pipe, `--size 2560x1440`,
     exit 0) reads **median 48.3 ms / 20.7 fps steady**, so the resolution step is a same-build
     **~17.8 ms** (30.5 -> 48.3, +12 fps), and the 1440p figure lands near `live-1440p`'s 46.6 ms,
     so `-c`'s saving is the pass and not the build or the pipe - the caveat is retired and the
     lever is stronger than the ~10 ms direction it was quoted as. What is left is still the port's
     `fullWidth != workWidth` refusal, which would move the resize inside the pass instead of
     gst - a port change, and no device here to verify it. The run's own send spread carries one
     unexplained one-off (max 5.8 ms at frame 14 against a 2.5 ms median, outside the warm-up).
  2. **Close the implementation gap against NGX - ~2.6 ms at 1440p, and more at 1080p.** The port is
     11.8-12.4 ms at 1440p where NGX is 7.1 ms for the same weights (1.6x), and the profile's own
     sum says 9.749 against 7.1 (1.37x) - so chasing the network recovers at most ~2.6 ms at 1440p.
     Superseded in emphasis by the table at the top of this section, which says the same gap is
     **2.15x at 1080p** (9.9 against NGX's 4.6) because NGX scales with the frame and the port does
     not. That run has landed and its pair contradicts itself (Learned), so which half - spans or
     gaps - is the target is still open; the repeat pair at the top of this section closes it. This
     is the only lever that costs no picture quality at all, which is why it stays second.
  3. **The 31-block small network - 1.78x claimed at 1440p.** `model-small` is extracted and the
     claim is measured on NVIDIA's own runtime, but the port cannot use it as a swap: `kBlockCount`
     is compile-time and `nr_graph.cpp` hardcodes the layer layout, so it needs a second graph.
     Real work, biggest multiplier, and the extraction is already done.
  4. **Foveated or partial processing** - the user asked how the foveated DLSS5 mods do this
     (docs/interpolation.md records the caveats). A settings-shaped quality trade.
  5. **The reply format (FP8, changed-tiles).** Re-priced under shm the whole channel is 4.0 ms at
     1440p, so this now buys less than it costs in complexity. Lowest of the five.

  The interpolation route is **not** on this list: measured, it costs +42.4 ms and lands at ~26
  presented/s against 37.2/s. It was the route to 60 presented from 30 computed, and it is 11/s
  behind doing nothing. If it comes back, it comes back as a GPU-direct publish with no CPU
  readback for the mid.

* learned: the fast path is now a configuration, not a build, and the piece that was missing was
  a precedence rule rather than a scale stage (2026-11-08 tick, no run - no device here). The
  launcher documented `NEURALSCREEN_SIZE=1920x1080 ./neuralscreen.sh` and `minimal`'s `--size`
  already reached `PortalCapture`, but `PortalCapture.__init__` let the compositor's *reported*
  size win whenever it reported one and only used the request when the portal said 0x0 (window
  streams on KDE). On a screen stream - and on any compositor that reports a window's size - the
  request was therefore a no-op: the pass ran at the screen's resolution and the run looked like
  the lever not working. Fixed by making a named size the run's frame size, with the reported size
  as the default when nobody names one; the pipeline already names the size in its caps and
  already carries `videoscale`, so the resize costs a stage that was in the chain anyway. Both
  directions are pinned in `tests/test_capture_wayland.py` (the named size wins and the pipeline
  scales to it; the reported size is the default with no request). What this does NOT settle: the
  resize's own cost - `videoscale` is already measured as "33% of a core" for the window source,
  and `bg`'s 19.5 ms came off a synthetic 1080p card, so the 7 ms the lever promises is a
  prediction until a run at `--size 1920x1080` comes back. Suite 558 passed / 9 failed / 37
  skipped, the same nine libGL/SDL2 environment failures this box always has.

* learned: the generated mid-frame works end to end, and its price is the number the plan was
  waiting for (2026-11-08 tick, read of `r2026-11-08-midslot` and `r2026-11-08-midslot-run`, both
  exit 0, 300 frames, 1440p, shm, `--motion --interpolate`). The port's warp runs and the client
  receives it: **299 generated frames presented for 300 computed, 0 skipped**, and the picture half
  is now an artifact this tick could check - `midslot-mid.png` against `midslot-after.png`, both
  2560x1440 RGBA, MAD **3.17** per channel, 45.8% of pixels moved >2, 6.25% >8, max 221: a real
  different frame, not a copy of its neighbour and not a stale one. What it cannot say is whether
  it is the RIGHT in-between (occlusion/disocclusion, the 320x180 field) - that stays a human
  judgement. The price, same shape with the mids off the same day (`r2026-11-08-midslot`): the
  iteration reads **median 69.3 ms / 14.4 fps steady** against 26.9 ms / 37.2 fps, and the worker's
  own frames 31.6-49.5 ms against 17.0-19.9 ms - so **one generated mid costs ~+42 ms per
  iteration, about three times the ~13 ms the request predicted** (one dispatch + one 14.7 MB
  readback + the 8 ms hold). Presented rate with mids on is 14.4 computed + 11.9 generated = **~26/s
  against 37.2/s computed-only, i.e. interpolation currently LOWERS the presented rate at 1440p.**
  That is the price item and it is the user's call (docs/interpolation.md, points 2-4), not a run.
  Two things this run could not answer. (a) The worker's own counters - `N generated mid-frame(s)
  sent, M request(s) answered without one, X ms mean per mid` - **never printed**: `serve.cpp`
  prints them only inside the `frameLimit > 0 && frames >= frameLimit` branch (line 972), a
  client-driven serve is passed no `--frames`, and this run's stderr ends at the last per-frame
  line with no closing line at all, so the mid's device cost cannot be separated from the hold.
  (b) Unexplained: the mid frames read `network+composite` **~24 ms** against 12.3 ms at frames
  269/299 of the same run. Stamp: OUT OF SYNC (box built patch `91c8a0c768c0`, checkout has
  `043fc129a2a7`, three prose lines apart), so the code measured is the mid code as written.

* learned: the counters' exit was the one the item guessed, and printing them there is not enough
  to read them (2026-11-08 tick). A client-driven serve does end at `serve.cpp`'s "input stream
  closed" return: `r2026-11-08-midslot-run`'s report says `worker exit 0`, so the mode returned 0
  through one of its return-0 exits, and that line is absent from the run's stderr block only
  because the client discards it (inferred from the two, not observed at the pipe). So the two
  counters now go out through one helper called at every exit a caller can end the mode with - the
  stream-closed one, the two truncated-header returns and the `--frames` branch - and the closing
  line on a closed stream carries the frame count and the mean as well. The commit in
  /opt/data/tmp/odl-src is amended (not the patch), the patch re-cut: id moves 043fc12 ->
  f2cd1f27, so every port run stamps OUT OF SYNC until the box rebuilds, which is what
  `r2026-11-08-midcount-build` is for. Two tests in tests/test_native_serve.py read serve.cpp out
  of the patch: one requires the counters on the stream-closed exit, the other strips the call
  from a copy and requires the check to fail - the helper reads False on the pre-change patch and
  True on this one. `r2026-11-08-midcount-run` (a repeat of midslot-run's argv) is queued behind
  the build. Verified here: g++ -fsyntax-only with the repo's volk/Vulkan-Headers passes; the
  suite is 551 passed / 37 skipped with the same 9 libGL/SDL2 failures this box always has. NOT
  verified: no device, so no mid-frame and no counter line has actually been printed. Separating
  (b) still needs `DLSS5VK_SERVE_SPLIT` on that run, which is a policy entry = the box = not ours
  to add.

* learned: the client's closing line was being *dropped*, not misprinted, and the drain now reads
  past the EOF that causes it (2026-11-08 tick). `minimal/worker.py`'s `stop()` set `_log_stop`
  before closing stdin, so the worker's last line - printed on the very EOF that close causes - was
  read and discarded by `_drain_stderr` before it reached `worker.logs`. Fix: the drain thread reads
  to EOF, `stop()` closes stdin, waits, then joins the thread, and only then sets `_log_stop` as a
  fallback for a child that keeps the pipe open. Two tests in `tests/test_worker_stderr_eof.py`
  drive the mock worker, which prints "EOF after N frames" on that same EOF: both pass on the new
  code; the first was also run against the HEAD-before `worker.py` and fails there - `logs` ends at
  the stream-header line, no closing line. Suite 553 passed / 9 failed / 37 skipped, the same 9
  libGL/SDL2 failures this box always has. NOT verified: no device here, so no real port run and no
  mid-frame counter line has been seen yet; `r2026-11-08-midcount-run` is already in the queue with
  its argv unchanged, so no new queue file was needed. The test proves the line reaches the client;
  whether `serve` actually prints the counters on a closed stream is still the build's question.

* The client side is CLOSED as a source of waste - and the 8 ms that looked like waste was our own
  arithmetic error. Comparing like with like, `r2026-11-08-recsplit` reads client recv **mean 29.6 /
  median 22.7 ms** against the worker's own **mean 25.5 / median 21.0 ms**: the gap is 1.7 ms and
  the client's copy of the frame is 1.7-2.0 ms of it, so the handoff is ~0. The "8 ms is neither
  the worker nor our copy" came from subtracting the worker's *median* (19.7) from the client's
  *mean* (28.6) - and the mean is inflated by the warm-up frame (recv max 3828 ms over 600 frames,
  +6.4 ms on the mean). Two statistics, one subtraction, no stage. `r2026-11-08-gil` (GIL switch
  interval 5 -> 1 ms) was the probe for it and moved the split 0.2 ms, inside noise; the flag now
  defaults to 0 (CPython's) so runs stay comparable, and `tests/test_cli_defaults.py` holds that.
  **The frame is now accounted for end to end**: worker 21 + copy 1.7 + capture 5.8 + send 2.4 +
  display 2.7 ≈ 33.6 ms against a 32.6 ms median. Nothing client-side is removable.

* v1 IS BUILT (2026-11-04): `./neuralscreen.sh` starts the app with the native port as its
  worker. `pipeline_linux.start_worker` honours `NS_WORKER_CMD` (it hard-coded
  `native/run_worker.sh`, so the port could not be started from the app at all), `config.v1.json`
  is the 1440p shape (capture in this process, pixels through shm, work scale 1.0), and the
  launcher supplies the binary, the model and the config and refuses to start without any of them
  or without a display. 9 tests cover the switch, the header, the config and the refusals; suite
  397 passed / 9 known environment failures.

* The v1 acceptance item is CLOSED (2026-11-07): it described the GUI path (`main_linux.py`, Num1/
  Num5/Num5-picker), and `f6dbf8b` made v1 the MVP instead - `./neuralscreen.sh` plus the native
  port. That has now run many times and its own logs are the evidence: `runs/local/*.log` are
  launcher runs from the graphical session, each printing worker banner, capture, per-stage
  timings and a clean summary. Nothing in v1 is waiting on a person to sit at the box; the item
  was true when it was written and stopped being true two commits later.

* The shm table is complete at both resolutions, and it says the transport was the pipe:
  `r2026-11-02-bh` (1440p, no pixels, `--shm`, 120 frames, same build) reads **18.5 ms / 54.1
  fps** steady against ax/ay's pipe 25.8/26.4 on the same shape - **7.5 ms off** - so the
  transport saving does not depend on a reply crossing. Against `be`'s 1440p-with-pixels 26.4 ms
  that puts the pixel channel at **7.9 ms** under shm, down from the 13.6 ms the bb-vs-ax pipe
  pair attributed to it (~6 ms of that was the pipe's own 14.7 MB reply read). 18.5 ms is 1.8 ms
  over the 16.7 ms 60 fps budget, so the shippable 1440p floor (pixels mandatory) is `be`'s
  26.4 ms and the 9.7 ms still to find is the pixel channel (7.9) plus the neural pass (12.7,
  overlapping). Earlier context: `bg` (1080p, pixels, `--shm`) 19.5 ms against `az`'s pipe 31.6
  on the same build and shape (`bg-1080p.png` byte-identical to `az-1080p.png`, `4d1e3152cb34`),
  12.1 ms off. Also settled: `--send-ahead 2` reproducibly changes the frame (bd/bf
  `1694ccd3a506` vs `28292742c88b`) and stays off; serial shm moves no pixel (`be == bb == bc`,
  `bg == az`).

* Next: **nothing queues**, and the motion field is now priced (2026-11-02 tick, bi/mg read).
  The remaining lever is unchanged: the worker's own frame at 1440p - the pixel channel (7.9 ms
  under shm) plus the neural pass (12.7, now split-measured at 10.5-11.1 with the composite at 0.3)
  of `be`'s 26.4 ms - and any build there waits on the
  reply-format product decision in "Ask first" (FP8 vs changed-tiles vs accept <60 fps at
  1440p). The guides pair is in and it is not a cheap lever: a real field costs **+15 ms** on
  the frame (send +2.9, the worker's own `network+composite` +6, recv +11.7) to move 0.47% of
  the pixels, so frame generation / temporal upscaling now starts ~15 ms further back and that
  is the user's call, not a run. No open timing shape would add a number, and the 1080p shm
  no-pixel control is off-target now that the user has fixed 1440p, so this item stays here
  until that call is made; it is a build item, not a run.

* The shm numbers change the arithmetic, and the pixel channel is now the whole remaining gap
  (2026-11-02 tick, bg/bh read). Same build, same 120-frame shape, all with `--shm`:
  **1440p no pixels 18.5 ms / 54.1 fps** (bh); 1440p with pixels 26.4 ms / 37.9 fps (be);
  1080p with pixels 19.5 ms / 51.2 fps (bg). So the pixel channel costs **7.9 ms** at 1440p on
  shm (not 13.3 on the pipe) and the resolution step costs 6.9 ms. 60 fps needs 16.7 ms, so
  1440p-with-pixels needs 9.7 ms off and 7.9 of that is the pixel round trip. And even with the
  pixel channel gone, 1440p sits at 18.5 ms - **1.8 ms short**, against 23 ms short on the pipe
  numbers this plan was written with. The worker and the display are on the same GPU box, so a
  shared-surface path (dma-buf export, or the Spout pattern the Windows arm uses) would remove
  readback + reply instead of shrinking them. That is the largest remaining lever with no picture
  cost, and it needs code in the worker and the client.

* Next: **nothing queues.** The live pair closed the capture line (learned, top of the list):
  a 1 MiB pipe plus read-into-the-frame takes the live frame **46.6 -> 33.8 ms** and the capture
  read 13.1 -> 6.0 ms, and `--prefetch` stacked on top reads **35.2 ms** - no further gain, inside
  the run-to-run spread. So the client's capture+send+display is now ~11 ms of the 33.8 and the
  worker's own **20.5-22.3 ms** is the entire remaining lever. Every way into it (reply format,
  shared surface, frame generation) is a product call in "Ask first", so the only unblocked action
  left is the one-line policy entry for `port-profile` below; nothing is queued this tick.

* learned: the composite is 0.3 ms, not 2.5-3.7 - the split run priced it; the full reading is in
  the Learned section under `r2026-11-03-split` (2026-11-03 tick).

> Keep this section stocked: when the last item is finished, write the next one in the same
> tick. An empty section stops the pipeline - the tick only wakes on a result or a change here,
> so "no open item" means nothing queues and nothing runs, which is what happened overnight.

> A timing run is only evidence if the card was quiet: probe it with `tools/gpu_status.py
> --watch 20` (entry `gpu-status`) before any measurement run and after it. If either probe says
> BUSY or UNKNOWN, record that next to the number and do not compare it against earlier runs -
> two 1440p runs of the same config already read 29.1 and 35.3 ms an hour apart.

## 2. Ask first - do not start these alone

Four things became three on 2026-11-08: the `--shm` question is answered below (taken, on the
grounds that refusing costs nothing), so what is left is two decisions and one standing rule. The
section used to hold seven bullets and four of them were decided when they were written, so
counting the section counted seven things waiting on a person. Relabelling them was not a fix.
They are filed under Learned now - which is where the record of a decision belongs - and this
section asks only what is still being asked.

**Needs a decision (2):**

* **The mid-frame's price** — measured 2026-11-08 (`r2026-11-08-midslot-run` against `-midslot`,
  both 300 frames 1440p shm --motion; the only difference is --interpolate). The mid-frame works:
  299 of 300 frames carried one (frame 0 has no history), all 299 arrived, all 299 were presented,
  and both PNGs came back. It also **loses**: one generated mid costs **+42.4 ms** per iteration
  (median 26.9 -> 69.3 ms), so interpolation takes the presented rate to **~26/s** (14.4 computed +
  11.9 generated) from **37.2/s** computed alone. Presenting more frames is slower than presenting
  fewer - the route only wins if the mid costs a fraction of a computed frame, and it currently
  costs 2.2x one. **The mid's own device cost has since been measured and it is 8.26 ms**
  (`r2026-11-08-midcount-run`, 300 frames, same shape: "299 generated mid-frame(s) sent, 1 request(s)
  answered without one, 8.26 ms mean per mid (dispatch + readback + reply)"), about one 14.7 MB round
  trip - so the ~42 ms is not the mid's dispatch, readback or reply, and the halves that make it up
  are the client's recv (+~28) and the presentation hold (+~13) itemised below.

  Where the 42 ms goes, from the run's own numbers:
  * **+~13 ms in the worker.** Its per-frame readback line reads 11.7-13.7 ms with a mid against
    3.8 without, for a second 14.7 MB transfer that should cost about what the first does. The
    cause is in `Context::download`: each call is its own command buffer, its own submit and its own
    **fence wait**, into one shared staging buffer - so two downloads in a frame are two full
    round trips, serialised. Two halves of that were read wrong and are corrected here (2026-11-08,
    see Learned): the readback line spans both round trips because the mid's `download`,
    `publishImage` and `sendFrame` all run before the real frame's `afterDownload`
    (`serve.cpp:930-948`), and the mid's fence absorbs nothing because the frame's GPU completion
    was already waited on at `serve.cpp:851` - `endAndSubmit(commands, true)` is `vkQueueWaitIdle`.
    Combining the two into one submit and one fence is a contained change, worth about one round
    trip rather than the few ms first guessed.
  * **+~28 ms in the client's `recv`** (median 18.3 -> 46.2 ms): the second reply, the second
    copy out of its slot (measured copy 1.4 -> 2.3 ms) and the handoff for a frame that is
    published on a second path.
  * **+~13 ms in presentation**: the ~8 ms hold that makes the mid visible at all plus a second
    present per iteration (display 0.0 -> 2.9 ms mean). This one is not removable by tuning; it is
    what showing two frames instead of one costs.

  Recommendation: **park the route.** The avoidable piece is the readback (a contained change,
  maybe 5-8 ms of the 13), and even free it leaves ~29 ms against a mid that must cost near zero
  to beat 37.2/s. Removing it properly means the GPU writing the mid straight into the client's
  shared section, with no CPU round trip at all - a real project, not a flag, and not worth
  starting to serve a route that is 11/s behind the current one. The cheaper presented-fps levers
  are the pass itself (12 ms) and the 1.7x implementation gap against NGX. Say if you want the
  GPU-direct publish scoped instead, or a downscaled mid (the mid is a blend of two real frames, so
  sending it at half resolution would cut the transfer 4x) - both are product calls.


* **Reply format / pixel channel** — open, but only if 60 *computed* fps at 1440p is still the goal.
  The original trade was FP8's quality loss against ~4-6 ms of payload. Re-priced under shm (be/bg,
  2026-11-02) the worker's readback+reply is **2.3 + 1.7 ms at 1440p** and 2.2 + 0.7 at 1080p, so
  FP8's 4-6 ms would be the whole channel and more: the quality trade buys less than the arithmetic
  it costs. And the route to 60 presented fps is now 30 computed + 60 presented, which does not
  need 60 computed at 1440p at all. So this is closed as moot unless you want 60 computed, in which
  case the answer is "cut the neural pass", not "change the format".
  Decide on the shm figures; bb's ~8.3 ms was the pipe.

**Standing rule, asked when it comes up (1):**

* Anything touching /etc, system packages or the box's configuration. Every time.

## Learned

* learned: a new Linux/Vulkan NR implementation sets the ranked levers side by side and adds one
  lever shape the list does not have - running the network on only a fraction of frames and carrying
  its light along the motion (2026-12-28 survey; no device, nothing built or timed this tick).
  `ClaudesMinion/Everlit` (created 12-22, pushed 12-27, **GPL-3.0 - read, do not copy**, 0 stars) is
  a Vulkan layer for RDNA 3.5 (Radeon 8060S, RADV, Mesa 26.3.2/3, KDE Wayland) built on
  `mochizuki0323/DLSSNR-RDNA3`, the family DLSSNR-AMD comes from, reading the 310.9.16 weights out of
  the user's own DLL. Its settings are the ranked levers: **Quality** = the network's working
  resolution (at 2560x1600: Native, Quality 1472x1040, Balanced 1344x832, Performance 896x560, Ultra
  Performance 640x384 - lever 1); **Per frame** = All / 1/2 / 1/3 / 1/4 of the network each frame,
  its light carried by the motion in between; **Foveated**; **Protect HUD**.
  **Measured on the 8060S at 2560x1600, everything the layer does included**: Native+Foveated All
  28.6 ms HDR10 / 28.4 SDR, 1/2 17.0 / 16.5, 1/3 13.8 / 13.5 (Foveated off, Native+1/2: 21.1);
  Balanced All 11.4 / 11.0, 1/2 6.6 / 6.3; Performance All 6.2 / 6.0, 1/2 3.7 / 3.5, 1/3 3.1 / 3.0;
  Ultra Performance All 4.2 / 4.0, 1/2 2.6 / 2.4. So **1/2 is ~1.6-1.7x on the whole frame, 1/3
  ~2x** - the same order as lever 4's area saving. Its own picture check (1088x672, Red Dead
  walking): 1/2 keeps **about half the fine detail the network adds** and matches Native's overall
  light and colour **81 %**, a switchable quality cost. 1/3 and 1/4 need the game's motion data;
  1/2 works without. For this repo it is the only lever that composes with lever 1 on the port
  side, because the client already hands the worker a per-pixel motion field (`2 x f16`), and no
  item names it. **Lever-2 material**: its 12-27 update rewrote the attention kernels for register
  pressure ("up to 393" registers, spilling; results now used at once) and reports bit-identical
  output: ViT QKV 0.463 -> 0.204 ms (-56 %), Swin 64ch down 0.864 -> 0.680, 64ch up 0.649 -> 0.552,
  256ch up 0.548 -> 0.473, 128ch down 0.613 -> 0.532, 256ch down 0.477 -> 0.431, 128ch up 0.515 ->
  0.473; **6-9 % on the whole network** at 1344x832, kernels overlapping. A concrete lever-2 check
  for our attention kernels (do they spill?), GPL code so the technique only.
  **Other new implementations, none a lever:** `hugtemporary/compact-nr` (created 12-26, GPL-3.0)
  swaps the DLL for a **distilled smaller network**: FP8 6.06-6.08 ms at 1080p on an RTX 5060
  (NVIDIA's full net 20.3 ms in its own reference engine), INT8/FP16 8.4-8.6 ms, FP16 15.85 ms;
  an optional "Faster" mode reuses half the deepest blocks from the last frame (0.7-0.8 ms). Not
  our 31-block weights and the checkpoint is not public - lever 3 only by analogy.
  `Machad3x/dlss5-liveflow` (12-09, MIT code) is the closest product to this one: live
  whole-window/screen NR on KDE Plasma 6 Wayland through a Wine/Proton worker holding NVIDIA's
  310.9.16 DLL, plus optional DLSS SR and an optical-flow MFG - NGX-bound, nothing linkable; its
  only numbers are fast/quality model ~3.7/7.9 ms at **640x360** on a 3080 Ti. It ships an
  openNR-style DLL with sm_75/86/120. `Wildbiftek/HexEn` (MIT, 12-12) runs DLSS 5 on the Snapdragon
  X2 Hexagon NPU with experimental foveated NR and hardware box-area foveation - lever 4's shape on
  a third platform, no usable numbers. `wyydnl/OptiScaler-NR-A770-Full-v0.9.10` (12-24, GPL-3.0)
  bundles weights and SPIR-V for the full 71-block net (225 passes / 39 SPV) and a 31-block Small
  Opt3 on an Arc `8x8x16-sg32` coop-matrix backend; A770 reads 47.9 ms full / 27.2 ms small at
  360p - no lever, and it redistributes NVIDIA weights, not licence-clear.
  `HenryZ838978/kabuki-ada-nr` (12-24, **no licence, all rights reserved**) runs the HT net in
  PyTorch on a Linux 4090 at 400 ms/frame, offline video only. `Uzbekunknown/dlss-nr-on-intel`
  12-22 commits are crash fixes (MOTION root-descriptor overread on the XeSS/FSR3 proxies; one Arc
  140V run 34 fps at 1080p scale 0.3), no new lever. **Earlier misses now recorded:**
  `clshortfuse/openNR` (MIT, pushed 10-16) rebuilds a `compat-fp16` 310.9.16 DLL by lowering
  NVIDIA's SM120 PTX to SM75/86/89 (the official DLL ships SM120 only); an OptiScaler discussion
  (10-28) reports a 4070 going 6.07 -> ~3.5 ms NR cost with the rebuilt DLL, unverified and at an
  unknown resolution. No lever for us: the port already runs the weights as **E4M3 FP8 on the PTX
  route** (`DLSS5VK_PTX_*`, worth 5.8 ms), so fp16 compat is below what it does.
  `FireBurn/UniversalScalers-Vulkan` (MIT, 08-26) has built-in Vulkan **FSR1/NIS/SGSR1** spatial
  passes behind a C interface - a ready implementation if lever 1's present-side upscale is ever
  wired, which the plan already notes.
  **Model version: nothing newer than 310.9.16**; `maanHimself/OpenDLSS-NR` still static at 09-21;
  `maximedgoulet/FoveatedDLSS5` and `ClarkCheekyKent/CheekyFoveatedDLSS` unchanged at 11-23 / 11-07.
  **Recorded: this entry only, no queue entry** - temporal cadence is a design and picture call for
  the developer, and the rest is read-only evidence. NOT verified: no device this tick, all numbers
  read off other people's cards.

* learned: lever 4 now has a measured, area-linear saving on NGX and the mechanism is NGX's own
  Subrect, but still no Linux/Vulkan code (2026-12-21 survey; no device, nothing built or timed this
  tick). `willzpop/dlssnr-centre-proxy` (MIT, 12-13..16) proxies `nvngx_dlssnr.dll` so DLSS-NR runs on
  the **centre screen only** of a triple-screen Assetto Corsa setup: it intercepts
  `NVSDK_NGX_D3D12_EvaluateFeature`, and either reroutes the two side calls to a GPU Color->Output copy
  or, on one wide call, copies the side thirds and runs NR on the centre third through DLSS's own
  `*Subrect*` Base/Dimensions parameters. Measured 12-13 on an RTX 5070 Ti at 7680x1440 (three
  1833x999 screens): **NR off 51.2 fps, full NR 29.8 fps, centre-only NR ~40 fps (38-43)** - i.e. NR
  costs ~14.0 ms across three screens against ~5.5 ms for one, about a third, linear in area. A
  sibling hook `willzpop/evo-dlss-hook` (MIT) ports the same NR logic into Assetto Corsa EVO. Neither
  is linkable to this port (Windows NGX wrappers, no shader work); for a single stream the lever 4
  shape is a centre crop of the frame plus a composite of the untouched border, which lives in
  `minimal/` / `experiments/opendlss_port/` and no item names those files. **Nothing here beats the
  plan's earlier bound**: it moves lever 4, not the 20 ms budget. The same hook records EVO's DLSS SR,
  FG and NR DLLs all at **310.9.16** with Streamline 2.14.16 (checked 12-13).
  **Independent Linux/RDNA4 timing that corroborates lever 1 on the small net:**
  `gprocunier/the-outer-worlds-2-fsr4-dlssnr-mfg-linux` (12-19, RX 9070 XT, Fedora, GE-Proton,
  DLSSNR-AMD v0.1.1-alpha-hotfix) times the small network's optimised FP8 preset at **2.335 ms median
  total at 1705x960** (network 2.251, routing 0.084) and **4.92-4.99 ms at 2560x1440**, a 2.66 ms
  delta for 0.44x the pixels - the same ~0.47x shape the neural-forge fit predicts. No new lever: it
  is the small network, and this repo already rejected it on picture.
  **Other implementations:** `4firas/FrameForge` (Apache-2.0 code, 12-20, Apple M5 After Effects
  plug-in, Rust/Metal/MLX) implements both 310.9.16 networks (31-block Small default, 71-block HT) and
  extracts weights from the user's own DLL or RTX Remix 1.6.1 - the second open reference for the
  small-net layout, but the repo's shipped-network answer and the card's 1440p timing are unchanged.
  Not Vulkan, not Linux.
  **Licence:** `Merserk/dlss5-visual-enhancer` (2228 stars, NOASSERTION) is a Windows NGX/DLSS video
  and image enhancer with a "Neuroframe Engine" - a wrapper around NVIDIA's runtime, not
  licence-clear and not usable here. `BerZerker96/Neural-VR` and `hypeapps/ams2-qvfr` are VR
  foveated/quad-view wrappers that include DLSS5 NR, both NOASSERTION; `FoveatedDLSS5` and
  `CheekyFoveatedDLSS` are unchanged since 11-23 / 11-07.
  **Moved, no lever:** `Uzbekunknown/dlss-nr-on-intel` newnr commits 12-19/20 are notes only
  (Cyberpunk at B@0.4 on Mesa 26.3; GPU report naming profiled passes), latest release still 0.0.8.1;
  `labj1987/neural-forge` v4.7.1 and its opt-in pre-Ray-Reconstruction mode (12-14) plus a 4.8.0 test
  build (12-16) add no new timings; `TheAutomatic/dlss-5-amd-project` v2.3.3/v2.3.4 is launcher
  plumbing and bundled DLSSNR-AMD 0.1.1sp7; a wave of Windows launchers/managers (`DLSS5-NR-Nexus`,
  `kitbash`, `SlingNR`, `janblade/dlssnr-runtimes`, `DLSS5oneclick`, `Vodka-NR`) touches no lever.
  Spatial upscalers: nothing new that matters. **Model version: nothing newer than 310.9.16**
  anywhere; 310.9.16's two networks remain what the extraction has.
  **Recorded: this entry only, no queue entry** - nothing here implies a run the repo would not
  already do, and the plan's open half is still the developer's product call. NOT verified: no device
  this tick, all numbers above are read off other people's cards.

* learned: a third independent Linux Vulkan implementation of the same two networks publishes the
  numbers this repo has been short of, and one of its levers is not in the ranked list (2026-12-14
  survey; no device, nothing built or timed this tick). `labj1987/neural-forge` (AGPL-3.0, Rust,
  active 12-14) runs `nvngx_dlssnr`'s weights out of the user's own DLL from a Vulkan layer, needs
  RTX 40+ and `VK_NV_cuda_kernel_launch` + `VK_KHR_cooperative_matrix` + `VK_EXT_shader_float8`, and is
  derived from `bmitch87/DLSS5VKLayer` (AGPL-3.0). **Licence: read it, do not copy it** - AGPL code
  cannot enter this repo without relicensing.
  **Times on an RTX 5070 under Proton, placement matched to ours** (model on the finished 2560x1440
  frame, i.e. what this port does): full network **15.8 ms** (shown 120-122 fps against 183 off), small
  **9.2 ms**, so **1.72x** - a third corroboration of lever 3 beside AMD's 1.71x/1.75x. Before the
  upscaler at 1440p (input 1486x836) the same full net reads **6.05-6.8 ms** and small **3.4-3.9 ms**,
  which is the number this repo's 3.438/3.538 pair already sat at.
  **Independent Vulkan implementations of the large network at a true 1440p frame now span 9.70
  (RDNA4, 9070 XT, GLSL) - 11.8-12.4 (ours, 4080 SUPER) - 15.8 ms (5070)**, with NGX's 7.1 the only
  sub-10 on NVIDIA silicon. Ours is second of three, so the ~5 ms against NGX is an implementation gap
  owed to no single peer's kernel layout; the RDNA4 9.70 remains the one to read for it.
  **Lever 1 gets a scaling law, and it is not linear:** their 1486x836 input is **0.34x the pixels** of a
  true 1440p frame and costs **0.38-0.43x** its time (6.05-6.8 against 15.8); their 4K pre-upscaler
  input, 2228x1253, is 0.76x the pixels and costs 0.83x (13.1). Fit `~0.93 x area + 0.07`: about 7% of
  a frame is fixed and the rest is area-bound. At 1080p (0.56x the pixels) that predicts **~0.59x** -
  full net ~9.4 ms, small ~5.4 ms against their 15.8 / 9.2 at 1440p. So internal-1080p is a **~1.7x**
  lever, not a 2x one, and it has the same shape as this repo's own window read (26.4 -> 19.5 ms, 0.74,
  which includes the fixed capture chain). **A caveat that bounds the combination:** their reduced
  *model resolution* presets cost 8.3 / 5.4 / 3.8 ms at 1440p (0.78x / 0.5x / 0.35x) but, before the
  upscaler, below Full they kept **x1.01 added detail against Full's x1.28-1.32**. So shrinking the
  model's own resolution and shrinking the present's are not additive at full quality: the small
  network at 1080p still has to be the quality question, not the resolution.
  **`maohgad-web/Neural-coprocessor` (MIT, 255 stars, 0.6.0, 12-09) is the one licence-clear find.**
  It runs the network as a terminal stage on a *second* GPU and reports 86% of upscaling's gain
  recovered against 39% on the render card - hardware, no lever here - but two of its techniques touch
  this port's stream path: a per-frame check that the motion vectors it was handed belong to the frame
  it was handed (a frame whose vectors are not its own goes in as a still, under 0.3 ms at 1440p, off by
  default), and a reduced-size residual first pass (its `NRS`). The vector check is the only piece that
  maps onto a live stream where the guides are synthesised rather than supplied; MIT, so it may be
  lifted.
  **Moved, no lever:** `Uzbekunknown/dlss-nr-on-intel` v0.0.8.1 (12-11) is its first Linux release
  (Arc/Mesa, Apache-2.0) and fixes exposure read as 1 in DX12 games (green speckle in darks);
  `TheAutomatic/dlss-5-amd-project` v2.3.1-alpha6 (12-12) is launcher/updater plumbing plus a bundled
  OtterRR 1.0.3. `iceM0nger/DLSS5VKLayer-Enhanced` (AGPL, 0 stars) and `pantsoftime/dlss5-linux`
  (NOASSERTION, frozen 09-26) are wrappers around bmitch87's layer, not implementations. Spatial
  upscalers: NIS is still an HLSL/GLSL SDK that gamescope ships and nobody has dispatched as a Vulkan
  compute pass here; nothing new.
  **Model version: nothing newer than 310.9.16** (NVIDIA/DLSS tags newest `v310.9.16`, RankFTW's DLSS
  NR release 11-16, TechPowerUp). The extraction stands.
  **Recorded: this entry only, no queue entry** - nothing here implies a run the repo would not already
  do, and the profile runs it bears on (`r2026-12-04d`, `r2026-12-08-7`) are read. NOT verified: no
  device this tick, so all of the above is published numbers read off other people's cards.
* learned: the port's pass is **area-bound**, and the profile's third size settles what nothing else
  could - the target is the kernels, not the dispatch structure (2026-11-08 tick, read of
  `r2026-11-08-profile-720p`, exit 0, entry `port-profile 1280 720`, card WARN before and after,
  `idle_waited_s` 0.0, so a usable sample). **3.620 ms** at 1280x720 against the 6.494/6.522 pair at
  1920x1080 (`-profile-1080p-b`/`-c`) and 9.714 at 2560x1440 (`-profile-1440p`), same binary and
  instrument. 720p is 0.444 of 1080p's pixels and the pass reads 0.556 of its time
  (3.620/6.508), where a dispatch-bound pass would read ~6 ms and pure area 2.9 - so roughly
  three-quarters of the pass scales with area and the fixed residual is small enough that the
  dispatch structure is not the lever. The profile's own barrier probe bounds per-dispatch cost
  from the other side: "400 trivial dispatches + barriers: 0.409 ms (1.02 us each)". The same
  kernel names carry the time at both ends, scaled by rows rather than held constant - the FFN
  family is 0.461 + 0.314 + 0.160 + 0.053 + 0.051 = 1.04 ms at 720p (28.7% of the total) against
  0.980 + 0.908 + 0.516 = 2.40 ms at 1440p (~25%): `ffn_ptx 4032x256 e8 r3` 0.461 here against
  `ffn_ptx 14720x256 e8 r3` 0.980 there, and the two `+proj` variants scale the same way, which is
  the opposite of the signature a fixed per-dispatch cost would leave. Against NGX the port reads
  **1.25x at 720p** (3.620 vs the 2.90 the queue note predicted), 1.41x at 1080p (6.508 vs 4.6) and
  1.37x at 1440p (9.714 vs 7.1) - so the gap is roughly proportional too, and closing it is ~2.6 ms
  of kernel work at 1440p. NGX's 2.90 at this size is also what an area-scaled port pass would
  cost, which is the coincidence the request was built around and it landed. What this retires:
  the dispatch-structure branch (bigger tiles, fewer dispatches) as the target, and with it the
  framing that the pass's cost is per-dispatch. What it does not touch: the profile route runs with
  chaining off and its total is a sum of per-dispatch spans, not a frame time, so nothing here says
  whether the ~5 ms the worker's wall-clock network line carries above this sum is spans or gaps -
  the 720p run is a span reading and there is no 720p wall clock to pair it with. Nothing is queued
  off it: the item is replaced by the port change it names (top of section 1, with the exact files
  written in), and the next number is a `port-build` + `port-profile` pair after that change.

* learned: the 1440p window companion landed and it retires lever 1's caveat - the top lever now
  has a same-build delta and it is larger than the direction it was quoted as (2026-11-08 tick,
  read of `r2026-11-08-1440p-window`, exit 0, 120/0 frames, entry `minimal`, `--source window
  --size 2560x1440 --shm`, patch f2cd1f27 in sync, card WARN before and after, both PNGs back).
  Median **48.3 ms / 20.7 fps steady** (headline 11.42; the 85.1 ms mean is frame 0's 4232 ms
  recv, and both spreads' maxima are that same warm-up frame), against `r2026-11-08-1080p-window-c`'s
  30.5 ms / 32.8 fps on the same patch and the same 1024 KiB pipe - so running the pass at 1080p
  and letting the present stretch it into the 1440p window is a **same-build ~17.8 ms / +12 fps**,
  where the earlier different-build comparison (0aabc30e, 64 KiB pipe) showed only a ~10 ms
  direction. The 1440p window figure lands near `r2026-11-03-live-1440p`'s 46.6 ms, so `-c`'s
  saving was the pass and not the build or the pipe, and the caveat that travelled with the 1080p
  window pair is retired. Stages at 1440p: capture 9.5 (split wait 0.5 / read 9.0), send 4.3,
  recv median 31.1 (mean 67.0, frame 0), display 4.4; the gst chain (its `videoscale` included)
  used 2.90 s over 10.51 s = 28% of one core, so the resize's CPU price held near window-c's 25%
  rather than window-b's one-off 90%. Nothing is queued off it: the only move that would take this
  resize off gst and into the pass is the port's `fullWidth != workWidth` refusal, a port change
  with no device here to verify it - and the send spread's unexplained one-off (max 5.8 ms at
  frame 14 in window-b) did not repeat here.

* **CORRECTION, same day, from the runs' own logs: the entry below gets its central claim wrong.**
  window-c did *not* run the same chain as window-b - it was the A/B for the one-line queue move in
  `minimal/capture_wayland.py` (commit `b294583`), which is why it existed. The two pipelines as
  each run printed them: window-b `pipewiresrc fd=5 target-object=4483 ! videoconvert ! videoscale
  ! <rgba caps> ! queue max-size-buffers=1 leaky=downstream ! fdsink fd=1`; window-c `pipewiresrc
  fd=5 target-object=4762 ! queue max-size-buffers=1 leaky=downstream ! videoconvert ! videoscale !
  <rgba caps> ! fdsink fd=1`. So the 90% -> 25% of a core is that move and not "that run, not a
  stable property of the resize", and this pair does not show the resize's own CPU price at all -
  the chain's 25% now excludes the frames the queue drops, which was the point. The prediction in
  `docs/M0-FINDINGS.md` is met on both halves and the second half overshot: `capture cpu:` fell
  **4.2x** (8.52 s -> 2.05 s over comparable windows) *and* the frame time did not merely hold, it
  improved - 36.2 ms / 27.7 fps to 30.5 ms / 32.8 fps steady, from a run that also read capture 5.7
  against 7.6 ms. What the entry below still carries correctly: the stage-by-stage split, the spread
  warning, and that neither window run has a same-build 1440p companion.

* learned: the 1080p window route reads its second clean sample and the spread is the story - 30.5 ms / 32.8 fps against window-b's 36.2 ms / 27.7 fps - and the gst "90% of a core"
  price did not repeat (2026-11-08 tick, read of `r2026-11-08-1080p-window-c`, exit 0, 120/0
  frames, entry `minimal`, `--source window --size 1920x1080 --shm`, patch f2cd1f27 in sync, card
  WARN before and after, both PNGs back). Same argv and same chain as window-b
  (`pipewiresrc ! videoconvert ! videoscale ! RGBA 1920x1080 ! queue max-size-buffers=1
  leaky=downstream ! fdsink`, pipe 64 -> 1024 KiB, portal reported no size and used the requested
  1920x1080), but the frame is 5.7 ms cheaper: stages capture 5.7 (split wait 0.5 / read 5.1)
  against 7.6 (0.7/6.9), send 2.4 against 2.8, recv 55.6 mean against 62.8, display 2.3 against
  3.5, worker's own line 18.89 ms mean against 21.71 (its frames 29/59/89/119: 20.9/16.5/20.9/19.1
  against 18.2/26.1/23.3/21.6). The one field that moves *against* the plan's cost model: window-c's
  gst pipeline used **2.05 s over 8.16 s = 25% of one core** where window-b read **8.52 s over 9.50 s
  = 90%** - identical chain, so the 90% was that run, not a stable property of the resize, and the
  capture-side resize's real CPU price sits near a quarter of a core. So lever 1 on a real source is
  **30.5-36.2 ms (27.7-32.8 fps steady)** against live-1440p's 46.6 ms / 21.5 fps - a 10-16 ms gain,
  direction firm, magnitude a 5.7 ms spread - over two clean runs (`-window` itself is exit 2: the
  portal handshake timed out before any dialog was clicked, so it carries no number). Still
  unmeasured: neither window run has a same-build 1440p window companion, so the delta against
  46.6 ms (build 0aabc30e, 64 KiB pipe) is a direction and not a delta; and the port's
  `fullWidth != workWidth` refusal - which would move this resize off gst and into the pass - is
  still the only move that removes the capture-side cost, a port change with no device here to
  verify it on.

* learned: the capture chain's convert+scale runs on frames nobody sees, because the leaky queue
  sits at the *end* of the pipeline (2026-11-08 tick, source read of `minimal/capture_wayland.py`
  `_pipeline_args` against `r2026-11-08-1080p-window-b`'s own stdout). The chain is `pipewiresrc !
  videoconvert [! videoscale] ! <rgba caps> ! queue max-size-buffers=1 leaky=downstream ! fdsink`,
  so the drop point is downstream of both expensive elements: every frame the compositor produces
  is converted and scaled, and only then discarded when the client is not reading. That is not a
  rounding error in the run's own numbers - the chain used **8.52 s of CPU over 9.50 s (90% of one
  core)** while the client presented 120 frames, and **3.75 s of that window was the worker's JIT
  warm-up** (frame 0 recv 4735 ms) with nothing draining the pipe, so at least that share of the
  8.52 s went on frames that were thrown away, with a core busy while the worker wanted the CPU
  for its own 21.71 ms frame. Moving `queue leaky=downstream` ahead of `videoconvert`/`videoscale`
  - the queue then holds raw PipeWire buffers and the expensive pair runs only on the frames the
  pipe actually takes - changes no pixel (the caps stay 1920x1080 RGBA) and is a client change in
  `minimal/capture_wayland.py`, which this tick may not edit. Not settled by it: how much of the
  8.52 s is discarded-frame work rather than genuine per-frame cost (the producer's rate is the
  compositor's, so the saving is at most produced/presented); that needs the change and a window
  run. It is independent of the port's `fullWidth != workWidth` route, which removes the resize
  outright - and it is the cheap half of the same residual.

* learned: the 1080p window run landed clean and the resize price is real, not free (2026-11-08
  tick, read of `r2026-11-08-1080p-window-b`, exit 0, 120/0 frames, entry `minimal`, `--source
  window --size 1920x1080 --shm`, port patch `f2cd1f27` in sync, card WARN before and after, both
  PNGs back). This is the lever-1 end-to-end measurement the item was waiting on, and the portal
  answered: the window stream reported no size and the requested 1920x1080 was used, so the pass
  ran at 1080p and the present stretched it into the 1440p window with no port change - the
  `NEURALSCREEN_SIZE` precedence fix holds outside its tests, and the 1080p PNGs confirm the pass
  size. Client: median **36.2 ms / 27.7 fps steady** (headline 12.63, mean 76.7 inflated by frame
  0's 4735 ms recv), stages capture 7.6 (split wait 0.7 / read 6.9), send 2.8, recv median 22.9
  (worker's own 21.71 ms mean, 120 frames, exit 0), display 3.5 - so the frame is the same shape
  as the live runs and the worker is still the largest single leg. Against `r2026-11-03-live-1440p`
  (46.6 ms / 21.5 fps) the 1080p window frame is ~10 ms cheaper, i.e. the lever survives contact
  with a real source; the caveat is that the 1440p side is a different build (patch 0aabc30e) on a
  64 KiB pipe, so that is a direction, not a same-build delta, and no 1440p window run exists on
  this build to pair it with. The part that is not free: the run's own capture line says the gst
  pipeline used 8.52 s over 9.50 s = **90% of one core** doing the `videoscale`, and the report's
  own note reads the same frame as 114.2 ms through the portal against 67.3 ms synthetic - that
  CPU work runs while the worker waits, which is exactly the cost `1080p-video` predicted (capture
  6.4 -> 8.7) rather than the free resize the synthetic `bg` suggested. Nothing is queued off it:
  the only move that would remove the resize (the port's `fullWidth != workWidth` refusal, so
  `--work-scale` does it inside the pass) is a port change with no device here to verify it. One
  loose end left standing: the send spread's one-off max 5.8 ms at frame 14 against a 2.5 ms
  median, outside the warm-up.

* learned: the mid-frame's own device cost is measured, and it is small - 8.26 ms per mid, so the
  route's ~42 ms price is not the worker (2026-11-08 tick, read of `r2026-11-08-midcount-run`, exit 0
  on `dab7ec895dfd`, 300 frames, 1440p, `--shm --motion --interpolate --save-mid --save-after`, and
  of `r2026-11-08-midcount-build` behind it, exit 0 on the same checkout). The counter line the plan
  was waiting for printed on the stream-closed exit, which is also the proof of the printing fix:
  "`299 generated mid-frame(s) sent, 1 request(s) answered without one, 8.26 ms mean per mid
  (dispatch + readback + reply)`", followed by "input stream closed after 300 frame(s), 42.07 ms
  mean". Both runs in sync (patch `f2cd1f272c4c` at port 9d08f41 - the same patch the build stamped
  and the run's worker banner repeats), card WARN before and after in both, so it is a usable sample;
  both artifacts came back (`midcount-mid.png`, `midcount-after.png`; the mid PNG exists, so 299
  mids really arrived). Client side: 300 done / 0 skipped, median **67.6 ms** and **14.79 fps**
  steady (headline 12.01), which reproduces `r2026-11-08-midslot-run`'s 69.3 ms / 14.4 fps - so the
  pair is stable and the +42 ms/iteration price stands (+40.7 here), and the 1 unanswered request is
  frame 0's no-history case the worker logs. What the counter decides: one generated mid costs the
  worker **8.26 ms** of device round trip - about one 14.7 MB transfer, not the ~13 ms its
  frame-level readback line reads - which is the serve.cpp reading confirmed rather than corrected
  (two labelled downloads, one round trip each). What it does NOT decide: where the rest of the
  ~42 ms goes. 8.26 against ~42 means the price is not the mid's dispatch, readback or reply, and
  the client-side halves this plan already localised (recv +~28, presentation hold +~13) are the
  candidates; this run is a compute-only `--source video --headless` iteration, so its 67.6 ms is
  not the presented rate either. Nothing is queued off it and the recommendation is unchanged: park
  the route, since even a free mid leaves ~29 ms against a mid that must cost near zero to beat
  37.2/s.

* learned: `run_manually.sh --include-manual` was reported as "finds no policy" and was not
  that - the script took its policy from `$1`, so the flag became a filename and the error named
  a path nobody passed. The runner's unit reads `/opt/neuralscreen/policy.toml` and has been
  executing runs, so the policy exists; a missing-file message is not evidence that the file is
  missing, it is evidence that the argument was. Fixed by parsing (`4870499`): the flag is
  accepted and implied, help exists, and an unknown flag exits 2 rather than becoming a path.

* learned: the goal item's first lever has one measurement left and it needs a human, so it is
  queued rather than run (2026-11-08 tick, no run - no device here, and this one is a portal run
  the box cannot do unattended). Lever 1 (run the pass at 1080p, let the present scale it to the
  1440p output) has both client halves in and was priced on a file source, but `r2026-11-08-1080p-video`
  is `--headless` and never presented anything, so neither the portal leg nor the present stretch
  has been exercised end to end. `r2026-11-08-1080p-window` is queued for it: entry `minimal`,
  `--source window --size 1920x1080 --shm`, 120 frames, before/after PNGs. It is `"manual": true`
  deliberately - the portal wants a dialog clicked, and `tools/auto_runner.py` skips manual
  requests on the timer by design (`run_manually.sh --include-manual` is the only thing that takes
  them), so this tick moves nothing on the box and plants the request the developer runs on
  return. What was considered and not queued: the port's `fullWidth != workWidth` refusal would
  move the same resize out of gst and into the pass for the ~2.3 ms the video run measured the
  resize costing, but it is a new upscale path in `serve.cpp` that nothing here can verify,
  against a client-side path that already works - not worth writing blind for 2.3 ms. Still not
  the ticker's: the recurring dlss5 survey (a Hermes cron job) and anything in "Ask first".

* learned: the profile pair's contradiction was a cold clock, and the smaller frame is the cheaper
  one after all (2026-11-08 tick, read of `r2026-11-08-profile-1080p-b` and `-c`, both exit 0,
  entry `port-profile 1920 1080`, WARN card before and after, `idle_waited_s` 0.0 on both).
  **b 6.494 ms, c 6.522 ms** - an equal pair 0.03 ms apart, both under the 1440p run's 9.714 ms and
  both far under the 13.733 the first 1080p run read on the same binary. The single field the queue
  note named as the discriminator is the one that shows: the 13.733 run waited **45.0 s** in the
  idle gate where b and c waited 0.0, so the dearer reading came from waking a cold card and 13.733
  is the artifact, not the pass's shape. Cross-size reading now: 6.5/9.714 = **0.67** against
  **0.56** for the pixel ratio, i.e. the pass costs roughly what area says, so the earlier
  cross-size table stands and the "the pass is not pixel-bound / a smaller frame is dearer"
  conclusion drawn from the one 13.733 sample is withdrawn. Not touched by this: the worker's own
  line (network 11.5 -> 9.9 for 44% fewer pixels) is a wall-clock measurement from a different
  instrument, and the profile route runs with barriers on so it reads span cost and not the gaps
  between dispatches - the two are consistent with the ~5 ms being gaps rather than spans, but this
  pair is not evidence either way and the "target the network's fixed ~5 ms" reading should not be
  built on it alone. Nothing queued: the goal item's blocker is retired and the one lever it names
  that is not already measured (the port's `fullWidth != workWidth` refusal, so `--work-scale` moves
  the 1080p pass' resize off gst and into the pass) is a port change that needs a device.

* learned: the profile pair's contradiction is being repeated at one size before any port work is
  chosen, and one instruction in the goal item is not the ticker's to carry out (2026-11-08 tick).
  The goal item's blocker is retired: the 1080p-vs-1440p profile comparison has run
  (`r2026-11-08-profile-1080p` 13.733 ms against `r2026-11-08-profile-1440p` 9.714 ms, same binary,
  minutes apart) and answered neither of its two branches - the smaller frame came back dearer - so
  what it means is unresolved rather than decided. Two readings survive and nothing else
  distinguishes them: the pass carries a per-dispatch cost a smaller frame does not reduce, or the
  1080p run's spans were inflated by a cold clock (it waited 45.0 s in the idle gate where the
  1440p run waited 0.0 s). Same shape twice, back to back, is the cheap discriminator, so
  `r2026-11-08-profile-1080p-b` and `-c` are queued (entry `port-profile 1920 1080`, 600 s each,
  ~4.2 s of box time apiece) and the reading is in their queue notes; nothing is built until they
  are read. Also recorded in the goal item: the periodic survey of other dlss5 projects is to be
  its own schedule, and a recurring schedule is a Hermes cron job - this tick is forbidden to
  create one, so that instruction waits on the developer. Nothing else was open: the queue held no
  unfinished run and the box has published nothing since 06:47Z.

* **WITHDRAWN - the conclusion in this entry is wrong; the correction is in the entries above.**
  The "a smaller frame is dearer" reading came from a cold card, not from the pass's shape: the
  repeat pair at the same size read 6.494 ms and 6.522 ms, against this entry's single 13.733 ms,
  and the discriminator was the 45.0 s the 13.733 run spent waiting in the idle gate. The
  measurement below is what it was; the inference drawn from it is not available, and the
  cross-size reading is 0.67 against a pixel ratio of 0.56 - roughly what area says. Kept rather
  than deleted so that a single cold sample's reach is visible to the next reader.

* learned: the port is not pixel-bound, and the profile says a SMALLER frame is dearer - same
  binary, same size, opposite of expectation (2026-11-08, `r2026-11-08-profile-1080p` and
  `r2026-11-08-profile-1440p`, both exit 0, both WARN card before and after). The pair is clean:
  same binary (f2cd1f27), same instrument, minutes apart. **1440p 9.714 ms, 1080p 13.733 ms - 0.51x
  the work at 1.41x the time**, where the work sum is the leading dimension across the tables
  (1,335,918 against 682,132). Neither figure is a build artifact: the 1440p run reproduces
  r2026-11-03-profile's 9.749 to 0.4%, so the mid-frame dispatch and the counter work changed the
  pass by nothing, and the `400 trivial dispatches + barriers` probe is identical in both (0.408 ms,
  1.02 us each) - which is also what says the two runs saw the same GPU clocks, since that probe is
  pure fixed cost.

  Both tables have 120 kernel rows, so the dispatch *count* is the same at both sizes and only the
  shapes moved: **81 of 120 (kernel, args) pairs are identical across the two**, 39 differ. Across
  the 81 shared, the median ratio is **1.48** (1080p slower) and the best is 0.93 - **no shared
  kernel gets meaningfully faster when the frame halves**. The worst is 2.26x. So this is not one
  pathological kernel; it is the pass's shape.

  What that means for the ranking. "Run the pass at 1080p" is still worth 7.8 ms end to end
  (`r2026-11-08-1080p-video` against `video-b`), but **the network is not where it comes from**:
  the worker's own line moves network+composite 11.5 -> 9.9 (-1.6) where the pixels demand -5.0,
  while readback 3.6 -> 1.7, reply 2.0 -> 0.7 and proxy 2.2 -> 1.7 all fall roughly as the pixel
  count says. The gain is in the pixel channel and the proxy. Resolution is close to a dead end for
  the pass, and the pass is where the 10.7 ms to 16.7 has to come from - so the target is what makes
  it 9.7-13.7 ms at ANY size, which is per-dispatch and per-kernel cost, not area.

  Caveat that must travel with this: the profile route disables chaining by design, and at 1080p its
  sum (13.733) is *above* the production wall clock for the same region (9.9-11.4), which it cannot
  be if the spans were a subset of that wall clock. So the instrument's reading is inflated at
  1080p and its cross-size numbers are not frame times. The direction is what to take from it -
  halving the frame does not halve the pass - and the magnitude needs a wall-clock pair, which the
  worker's own line already gives.

* learned: the 1080p lever is real on real video, and the capture resize is what eats part of it
  (2026-11-08, `r2026-11-08-1080p-video`, exit 0, 300 frames, video source, shm). Against the same
  fixture at 1440p (`r2026-11-07-video-b`, 600 frames, 35.2 ms median / 28.4 fps steady) the
  1080p run reads **27.4 ms median / 36.5 fps steady** - a **7.8 ms gain, +8.1 fps**, close to the
  7 ms the synthetic pair predicted. The cost split moved as guessed and as feared: the worker's
  own pass got cheaper (15.90 ms mean at 1080p, network+composite 9.9-12.9) but **capture rose
  6.4 -> 8.7 ms**, because the gst chain now resizes the 1440p fixture down with `videoscale`
  (the synthetic `bg` never had a capture chain, so its 19.5 ms never paid this). So the lever's
  end-to-end price is ~2.3 ms of resize against ~10 ms of pass saved, not 7. The obvious next
  step is the port's own refusal: `--work-scale` would do the resize on the GPU inside the pass
  instead of in gst, which would remove the 2.3 ms - a port change and a build, not a run. Also
  read: the 1080p frame really is 1080p end to end (PNG dimensions), so the capture precedence fix
  holds outside its tests. Suite unchanged.
* learned: the mid-frame's cost is inside the frame's own timers, not beside them - and the fence
  story in "Ask first" was wrong (2026-11-08 tick, reading /opt/data/tmp/odl-src at `f2cd1f2`; no
  device, no run). Two facts from `src/serve.cpp`, and they decide how `r2026-11-08-midcount-run`'s
  counters should be read. First: `midWarpToRgba8` is recorded into the same command buffer as the
  graph and the composite (`serve.cpp:846-848`) and the frame ends with
  `context->endAndSubmit(commands, true)` (`:851`), which is a `vkQueueWaitIdle`
  (`vk_context.cpp:587-597`) - so a mid frame's "network+composite" is the CPU record **plus the
  whole frame's GPU execution**, the mid warp included. Second: the mid's `context->download`,
  `publishImage` and `sendFrame` all run before the real frame's `afterDownload` (`:930-948`) while
  "readback" is `since(afterRecord, afterDownload)` - so a mid frame's readback line is the mid's
  round trip **plus** the real frame's. The 11.7-13.7 ms against 3.8 ms is that label spanning two
  14.7 MB round trips, not a download that slowed down. What this corrects: "the mid's fence
  absorbs the frame's GPU completion and the real frame's then looks free" cannot hold - the queue
  was already waited on at `:851`, before either download, so there is nothing left for the mid's
  fence to absorb; the pair costs two independent copy round trips, each with its own command
  buffer, submit and wait. One submit and one fence is still the right change, but for about one
  round trip, not 5-8 ms. Still unexplained, and now with an instrument that would localise it: the
  mid frames' `network+composite` ~24 ms against 12.3 ms at frames 269/299 of the same run. With
  `DLSS5VK_SERVE_SPLIT` the second timestamp pair brackets the composite **and** the mid warp
  (`:843-850`), so composite ~12 ms on mid frames against 0.3 ms without would name the mid warp as
  the cost; that flag is a policy entry = the box. Nothing queues this tick: the next number is the
  mid counters' own `X ms mean per mid`, and `r2026-11-08-midcount-build`/`-run` (queued 16:17Z)
  have not come back - the box has published nothing since 13:19:41Z, where its turnaround all day
  has been 1-12 minutes.

* learned: `--shm` became the default, and asking for it exposed a bug in the refusal path
  (2026-11-08). The question had sat in "Ask first" for six days on the grounds that it changes the
  shape of every future run. The reason not to was never weighed against the reason to: the pipe
  path under-reports by 7.5-13 ms on the shapes measured, every recent request already passes
  `--shm` explicitly, and a worker that cannot do it refuses the handshake - so the default cannot
  cost a run. It is on now, with `--no-shm` kept because comparing the two transports is the only
  remaining use for the slower one. Asking for it found the bug immediately: on a refused SHMI the
  client still opened and sent the OUTPUT channel (OUTS), which is the second half of the same
  handshake, so the refusing worker read a channel name as the next frame's header and died. The
  negotiated result was also being set to True by the caller *after* the negotiation failed. Both
  fixed: `_negotiate_shm` returns whether the section was agreed, and the caller returns early
  instead of sending OUTS. The mock worker refuses SHMI exactly as the Wine worker does, so the
  test that pins this ("a worker that refuses shared memory still runs") is the Wine path's
  behaviour as well. Reachable before this only by passing `--shm` to a worker that refuses it;
  reachable everywhere now, which is why it is worth a test rather than a note.

* learned: the decisions that used to sit in "Ask first" waiting for an answer (2026-11-08
  housekeeping). The fixture keeps the whole frame, no crop (2026-10-11). Stay at 1440p and aim
  for max FPS, accepting 60 fps may not be reached, so "drop to 1080p" is off the table
  (2026-11-02) - which also supersedes the older resolution bullet that still claimed nothing
  would be built until it was decided. Frame generation / alternate frames is authorised ("do
  both", 2026-11-07) and is work in progress rather than a decision: the port half is written
  and the mid-frame has been measured. The argument for the route still holds - at 30 computed a
  frame gets 33.3 ms against 1440p-with-pixels at 39.7 ms, where 60 computed needs 23 ms.

* learned: a queued run can be null for reasons that look like the feature failing (2026-11-08,
  reading r2026-11-08-midslot before it ran). Two defects found by reading it rather than by
  running it, and neither was in the port. **First:** the port's mid path is `wantInterp &&
  wantPixels` - a generated mid-frame IS a pixel reply - and `--interpolate` was not in the list
  that decides `want_pixels`. A headless `--interpolate` run therefore asked for no pixels, got no
  mid-frames, and would have reported zero mids: a null that reads as a broken feature rather than
  as a question nobody asked. The decision now lives in `wants_pixels(args)` with the reason beside
  it and a truth table in the tests, including the plain headless case which must keep asking for
  none (29.5MB a frame the caller throws away). **Second:** the mid presentation lived only in the
  serial loop. The window path (`--send-ahead N`) collected every mid-frame into the map and
  presented none, so `--send-ahead 2 --interpolate` asked for a mid, paid for it, and showed
  nothing - a run indistinguishable from the feature being off except in the timing, and the path
  a throughput run uses. It is now one method (`_show_generated_mid`) called by both, and the new
  test was proved to fail without it.

* learned: a picture that no artifact holds cannot be checked by anyone not at the box (2026-11-08).
  `--save-after` writes a real frame, and the generated mid-frame - the entire point of the flag -
  was written nowhere, so the only way to see whether the warp is right was to sit in front of the
  screen while the run happened. That is the one check this whole path has, because a wrong warp is
  a picture and not a number. `--save-mid PATH` writes the last generated mid-frame; the queued
  request takes it beside `--save-after`, so the mid and the real frame it belongs to both come
  back in the artifacts. The test writes the captured array through the same writer and requires
  the files to be identical, and a second test requires that no mid-frame arriving writes no file -
  the quiet failure being a real frame sitting under the mid's filename, which looks like success.
  What the artifacts still cannot say: whether the mid is the RIGHT in-between. That is occlusion
  and disocclusion, which the 320x180 field cannot express.

* learned: `mid_warp.comp` claimed a contract in its own header and nothing checked it (2026-11-08).
  It states its reconstruction is the composite's and that `historyFetch` is "identical to
  composite_serve.comp's; the two have to agree". `check_composite.py` transliterates the
  composite's copy and there was no equivalent for the second copy the mid-frame added. A new test
  reads both shaders out of the patch and compares the three shared functions comments-and-
  whitespace aside, compares the push-constant fields name for name against the host struct, and
  requires the call site to still pass 0.5 (a mid-frame is a fraction of a frame by definition).
  One test mutates a copy and requires the comparison to notice. All four pass; the three functions
  are identical today. This is a stand-in for the build, not a replacement: the shader has still
  never been compiled and no mid-frame's picture has been seen.

* learned: the port patch is generated from /opt/data/tmp/odl-src, so editing the patch is half a
  fix (2026-11-08). The prose sweep cleared 22 of 23 occurrences and the last one came back: it was
  in `shaders/mid_warp.comp`'s neighbouring file `src/serve.cpp` inside the patch, and the patch is
  `git format-patch` output - fix the patch and not the commit and the next regeneration restores
  it. Fixed in the source, the commit amended, the patch re-cut: three lines differ (the From sha,
  the blob index for the changed file, and the line itself), which is what an amendment touching
  one comment should do. The patch id moves 91c8a0c -> 043fc12, so every port run stamps OUT OF
  SYNC until the box rebuilds - which `r2026-11-08-midslot-build` does anyway.

* learned: the split measurement lands, and the composite is NOT the missing 3 ms (2026-11-03,
  `r2026-11-03-split`, 60 frames synthetic 1440p shm, exit 0). The worker's own timestamps, now
  printed per frame when DLSS5VK_SERVE_SPLIT is set: **network 10.5-11.1 ms, composite 0.3 ms**,
  proxy 2.5 [copy 1.6-1.7, submit 0.9], readback 0.0 and reply 0.0 because no pixels were asked
  for. Steady frame 29: 14.0 ms total in the worker. So "network+composite" is ~10.8 ms on shm,
  and the 12.0-13.5 ms the plan has been quoting is a PIPE-era figure that survived into the shm
  section by accident. The composite is 0.3 ms - a rounding error, not the 2.5-3.7 ms guessed at
  earlier; that guess was arithmetic on two numbers that were not measured the same way and is
  withdrawn. The client side of the same run: capture 3.1, send 1.8, recv median 14.8, display 0.0,
  median 19.2 ms/frame = **52.0 fps steady**. Note the split's own cost: its timestamps are
  BOTTOM_OF_PIPE, so they flush the queue twice a frame and the median is 19.2 against the
  un-instrumented 18.5 - about 0.7 ms, which is why the flag is gated. The consequence: the whole
  remaining gap to 60 fps at 1440p on shm is 2.5 ms (19.2 -> 16.7), and the network's 1.37x against
  NGX (10.5 measured here vs 7.1) is worth ~3.4 ms - enough to clear it if the port's FFN gets
  within a few tenths of NGX. That is now the single highest-value target in the project, and it is
  a port-side change with no picture cost.

* learned: the profile route is stable enough to be a baseline (2026-11-03, `r2026-11-03-profile-idle`
  against the profile run taken at 93% GPU). Idle total **9.751 ms** against 9.749 ms with six
  resident browsers - 0.002 ms apart, and the barrier probe 0.408 vs 0.411 ms. That is what the
  route's per-dispatch minimum over 7 frames is for: contention does not reach the numbers, so
  earlier runs taken on a busy GPU were not wasted and the baseline stands. Confirmed idle total:
  **9.751 ms**, FFN 0.974 / 0.909 / 0.517 ms, `block32_ptx 58880w f74` 0.619 ms.

* learned: `r2026-11-03-profile2` landed but is NOT a usable repeat (2026-11-03 tick). Exit 0 in
  6.9 s after waiting 297.5 s; gpu_before BUSY at 94% and gpu_after BUSY at 79%, with
  DyingLightGame_TheBeast running (6.2 GB) in both probes, so by this plan's own gate rule its
  numbers must not be compared. It reads **14.090 ms** total against `r2026-11-03-profile`'s
  9.749 ms, and the gap sits in a handful of stages (block 70 1.748 vs 0.571 ms, block 59 1.325
  vs 0.142, block 10 1.318 vs 0.142, block 3 1.311 vs 0.141) rather than across the table. The
  idle-card repeat stays unqueued: the game is running, a BUSY "before" invalidates the sample,
  so another run now would wait 300 s and land BUSY again. The composite's ~2.5-3.7 ms share
  still has no instrument.

* learned: the port's own arithmetic, measured - and the NGX gap is smaller than this plan said
  (2026-11-03, `r2026-11-03-profile` via the `port-profile` entry, exit 0 in 4.6 s). **Total 9.749
  ms** for the 2560x1440 pass (sum of per-dispatch spans), against NGX's 7.1 ms for the same
  weights - so the gap is **1.37x, not the 1.7x** the plan has been quoting. The barrier question
  is also settled by measurement rather than by reading the source: "400 trivial dispatches +
  barriers: 0.411 ms (1.03 us each)", so a full barrier costs ~1 us and the port's ~330 dispatches
  cannot be paying more than ~0.3 ms in barriers. The cost is the FFN: three dispatches are 25% of
  the total (ffn_ptx 14720x256 e8 r3 0.980 ms / 10.0%, ffn_ptx 58880x128 e4 r4 +proj 0.908 / 9.3%,
  ffn_ptx 235520x64 e2 r4 +proj 0.516 / 5.3%). Nothing else reaches 6.3%. Also note the profile
  total (9.749) is BELOW the live worker's "network+composite" (12.0-13.5), even though the profile
  runs with barriers on: so ~2.5-3.7 ms of the worker's figure is composite and/or the gaps between
  dispatches, not the network's spans. Careful with that subtraction though - a sum of per-dispatch
  spans is not a wall clock, so it cannot be subtracted from one and called "composite"; all it
  proves is that the pass's arithmetic is 9.75 ms and the worker's wall time for the same region is
  12-13.5. Chasing the network's 1.37x therefore recovers at most ~2.6 ms. The route disables chaining by
  design (per-dispatch spans need the barriers) so its total is not a frame time and must not be
  compared against one - the comparison that matters is kernel against kernel and against NGX's
  7.1 ms, both measured the same way. GPU was BUSY (93%) during the run, so the numbers carry a
  neighbour's load; a repeat when idle would firm them up.

* learned: both capture changes landed on the box and the live frame fell from 46.6 to **33.8 ms /
  29.6 fps**; `--prefetch` lost and stays off (2026-11-03, runs live-pipe1m and live-prefetch read
  against live-1440p). `r2026-11-03-live-pipe1m`: pipe buffer 64 -> 1024 KiB as asked, **capture
  13.4 -> 6.5 ms** (split: wait 0.5, **read 6.0** against 13.1 before - the prediction was ~9,
  the floor was lower), send 2.6 -> 1.5, recv median 26.7 -> 23.0, display 4.9 -> 3.2, so the
  frame is **33.8 ms steady / 29.6 fps**, and capture is no longer a problem worth a design.
  `r2026-11-03-live-prefetch` then added `--prefetch` on top and was **worse: 35.2 ms / 28.4 fps**
  - capture 0.0 ms as designed (387 drained, 386 dropped, frame age 15.6 ms mean) but send 2.7 and
  recv median 28.4 both rose, so the drain thread's CPU and the churn cost more than the 6.5 ms it
  hid. That is the whole story of the flag: it was written when a grab inside the loop measured
  ~238 ms, and against a 6.5 ms grab it is a regression. Do not queue it again without a reason
  that starts from 33.8 ms.

* learned: the live frame is now 33.8 ms and it is one leg (2026-11-03). Stage medians of
  live-pipe1m: capture 6.5, send 1.5, recv 23.0 (the worker's own frame), display 3.2 - serial, so
  they sum to the frame. The worker is 68% of it and the pass is 12-13.5 of the worker's ~20, with
  proxy ~3 and readback ~4 around it. Nothing client-side can move the number much now: even a
  free capture, free send and free display would leave the worker's 23 ms. So the programme is the
  port's arithmetic (tools/port_profile.sh) and then, if that road ends, the pixel channel's
  readback - which is a dma-buf change, not a knob.

* learned: the live capture line is closed, and the answer is the buffer, not the overlap (2026-11-03
  tick, read of `r2026-11-03-live-pipe1m` and `r2026-11-03-live-prefetch`). Both exit 0, 120/0, real
  portal capture of a live 2560x1440 window, `--shm`, same worker patch `0aabc30ec374` at port 9d08f41.
  pipe1m: the resize was **granted** (`pipe buffer 64 -> 1024 KiB`), capture split wait 0.5 / read 6.0,
  steady **33.8 ms / 29.59 fps** (headline 14.13) against live-1440p's 46.6 ms / 21.5 fps on the same
  build and shape - **12.8 ms off**, with the capture read 13.1 -> 6.0 exactly as the bench predicted.
  prefetch stacked on top: it drained 387 frames on its own thread, dropped 386, frame age mean 15.6
  max 39.0 - and still read **35.2 ms / 28.44 fps**, 1.4 ms *worse* than pipe1m's serial 33.8 (inside
  the 29.1-vs-35.3 ms spread, but nowhere near the ~30 ms the plan predicted). So handing the loop the
  newest frame on a thread buys nothing once the pipe already drains in 6 ms: the worker is idle for
  ~6.5 ms of capture, not 13, and the drop path costs what it saves. The serial loop stands; prefetch
  stays opt-in and unused, and its picture differs from the serial run by design (no byte comparison).
  Where the live frame now sits: worker 21.8/20.5/22.3/20.7 ms at frames 29/59/89/119 (pixel channel =
  readback ~4 + reply ~1.7, network+composite ~12.5) inside a 33.8 ms frame, so the worker is ~63% of
  it and capture+send+display is ~11 ms. 60 fps at 1440p needs ~17 ms off the worker's 21, i.e. the
  reply-format / shared-surface / frame-generation decision, not another run. Artifacts:
  `pipe1m-before.png` / `pipe1m-after.png`, `pf-before.png` / `pf-after.png`; gpu WARN before and after
  on both (resident, not contending), so they are usable samples.

* learned: the schedule is not the port's 1.7x gap - the arithmetic is (2026-11-03 tick, read of
  the port sources at /opt/data/tmp/odl-src). The port's pass is 12.0-13.5 ms at 1440p against
  NGX's 7.1 ms for the same weights, and the obvious suspect was barrier overhead: the port has
  counter chaining that drops the barrier between consecutive PTX launches, and it is gated in
  `nr_graph.cpp` (`routes_.chain = ... chainEnabled() && options_.fusedBlocks && ...`) with a
  resolution-dependent escape hatch - past `(fullHeight + 11) / 8 > kSyncCountersPerRegion`
  (= 2048/4 = 512) it warns "running with barriers" and drops chaining. At 2560x1440 that
  threshold is 181, and it is 271 at 4K, so **chaining is on at every resolution we ship** and
  the live run's stderr carries no such warning. Chaining also defaults on (`getenv("DLSS5VK_CHAIN"
  ) ? ... : true`) and only `profile` turns it off, deliberately, because per-dispatch timings
  need the barriers. So the gap is inside the kernels, and the port already has the instrument:
  `dlss5vk profile --model <dir> --width W --height H --frames N` prints every dispatch's span
  and totals by kernel and by stage, taking the per-dispatch minimum so other tenants cannot
  inflate it. That is `tools/port_profile.sh` now; it needs a runner entry (below) because it
  must profile the binary port-build last produced, not a fresh one.

* learned: `--send-ahead 2`'s picture change has a name, and it is not a mystery (2026-11-03 tick,
  reading protocol.py). `SharedFrameBuffer` says it outright: "there is one slot. Frame N+1 must
  not be placed until the worker has returned the result for frame N, otherwise we overwrite the
  pixels under its hands. The main loop is strictly paired (send -> recv), so the invariant holds.
  Add pipelining and a second slot will be needed." `--send-ahead 2` sends a second frame into
  that one slot while the worker is still reading the first, so bd/bf's `1694ccd3a506` is
  corrupted input, not a different picture from a different schedule. The output section has the
  same shape: one slot with a seqlock that detects a torn write, not a newer frame. So real
  pipelining needs the worker's protocol changed (a slot index in the frame header - FRAME_FMT
  already carries a reserved word - and per-slot output with the index in the header), which is a
  port change, not a client one.

* learned: the serial loop's capture cost is removable today, by a flag that already exists
  (2026-11-03 tick). The loop is capture -> send -> recv -> display with no overlap, so the 12.8 ms
  grab is dead time with the worker idle. `minimal/prefetch.py` (7 tests, opt-in `--prefetch`,
  never used in a live run) drains the source on its own thread and hands the loop the newest
  frame; its own docstring records why the flag exists: a screencast whose client stops consuming
  stops producing, so the capture leg otherwise absorbs a producer round trip every frame. This is
  safe against the single-slot invariant above, because the slot is still written at send time,
  on the main thread, after the previous reply. Expect ~13 ms off the live frame (46.6 -> ~33, and
  with the pipe/copy fixes ~30), paid for with dropped stale frames - so the picture differs from a
  serial run by design and a byte comparison against it is meaningless.

* learned: the capture leg's transport is a pipe, and its buffer was the kernel default
  (2026-11-03 tick). The live run's capture read is 13.1 ms/frame for a 14.7 MB RGBA frame =
  1.12 GB/s, which is the pipe ceiling, not the portal's - the same disease `--shm` cured on the
  frame channel, one layer out. Benchmarked both buffer sizes with the real shape (a producer
  streaming 1440p frames, a consumer draining one per grab): **64 KiB 12.70 ms/frame, 1 MiB 8.90
  ms**, and a shared-memory ring 4.93 ms. The resize is the free part and it is in: the client
  asks `F_SETPIPE_SZ` for 1 MiB (/proc/sys/fs/pipe-max-size on stock Linux) on the pipe it
  already owns, best-effort, and logs what was granted. `timing_summary` now reports
  `capture_pipe_bytes` and the report's capture-split line names the buffer, because `read` means
  different things at 64 KiB and 1 MiB - the "~19 ms means stocked" note was only true of the
  default. A test caught a real hole while writing this: `fcntl` raises ValueError on a bad
  descriptor, not OSError, so a refused resize would have taken the whole capture down.
  Then the drain loop itself: it built bytes and viewed them, a second copy of all 14.7 MB, so
  it now reads straight into the frame's own numpy buffer via `readinto1` (not `readinto`, which
  blocks for the whole request and would swallow the wait/read split). Measured at a 1 MiB pipe:
  **8.71 ms/frame through `b"".join` against 6.74 ms reading into the frame**, and 10.56 against
  12.49 at the 64 KiB default, so the loop is worth ~2 ms even if the resize is refused.
  Prediction for the next live run: capture read ~7 ms, frame ~40 ms (from 46.6). The bigger
  prize is the same one as on the frame channel - hand the frame over through shared memory or
  take the PipeWire buffer directly (4.93 ms), which needs the producer replaced, not resized.

* learned: the live end-to-end run landed and it rewrites the floor (2026-11-03 tick, read of
  `r2026-11-03-live-1440p`). Real portal capture of a live window at 2560x1440, `--shm`, pixels
  saved, 120/120 frames, exit 0, 28.0 s. Steady **46.6 ms / 21.5 fps**, headline 11.09 fps.
  Stage medians: capture 12.8 (split: wait 0.3, **read 13.1** - the portal pipe was stocked, so
  this is the portal cost itself, not a dribble), send 2.3, recv 26.7 (worker's own frame 21.2-24.7
  on frames 29/59/89/119), display 4.2. The stages are serial, so 12.8+2.3+26.7+4.2 ~= 46.0 against
  the reported 46.6. Two consequences. First, **every fps figure this plan has quoted for 1440p was
  measured on a synthetic card** whose capture+send+display cost 6.2 ms; live capture+send+display
  costs ~19.3 ms, so the real-input floor is ~20 ms above the shm figures - `be`'s 26.4 ms becomes
  **46.6 ms** end to end (its worker steady 18.1-20.2 ms against live 21.2-24.7 accounts for ~3 ms
  of the difference; the other ~17 ms is capture, send and display on a real source). Second, the
  worker's ~22 ms already exceeds the entire 16.7 ms budget before any client work, so 60 fps at
  1440p needs the worker cut by ~2.4x, not by 9.7 ms. The 9.7 ms gap this plan was written around
  was a synthetic-input figure and should not be quoted as the target any more. Artifacts:
  `live-before.png`, `live-after.png`. The capture spread's one-off at frame 29 (37.7 ms) and the
  display's at frame 27 (33.5 ms) are worth a look in the next run; both are outside the warm-up.
  Also: 39% of one core for the gst pipeline, so capture is CPU-costly as well as slow.

* learned: `r2026-11-02-motion-guides` and `r2026-11-02-bi` are the same run twice, and together
  they price the motion field (2026-11-02 tick). Both exit 0, 120/0, 1440p with pixels,
  `--shm --motion-guides --save-after`, worker patch `0aabc30ec374` at port 9d08f41;
  `bi-1440p.png` and `guides-1440p.png` are byte-identical (sha256
  `8e1f5affcd412998520ad815c2c0ccc5fa5aa2241e9209e9194dda5de85b8330`, 2,786,335 bytes), so the
  estimator is deterministic run to run and either number is the same measurement. Steady median
  **37.3 ms / 26.8 fps** (bi) and **41.8 ms / 23.9 fps** (mg) against `be`'s zero-field 26.4 ms /
  37.9 fps on the same build and shape: **the real field costs ~+15 ms, and the two identical runs
  are 4.5 ms apart**, so quote +11..+15, not a point (bi's `gpu_after` is BUSY at 35%, so mg -
  WARN before and after - is the clean sample). Where it goes: the client's send median 1.2 -> 4.1
  ms (a real field is 14.7 MB of bytes that must go out) and recv 20.4 -> 32.1, which is the
  worker's own frame - frames 29/59/89/119 read 35.4/30.6/24.7/27.4 against be's 20.2/18.1/18.1/
  19.4, i.e. `network+composite` 12.2 -> ~18 with real reprojection offsets plus the field upload.
  The estimator itself is NOT in the client's stage timers: `loop.py` calls `_guide_motion`
  between the timed capture and send blocks, so the reported stage sum (and the median fps) omits
  DIS optical flow's own cost and the 11.04 fps headline (120 frames in 10.874 s) is the only
  figure that contains it.

* learned: the motion field DOES reach the composite, and on this fixture it barely moves the
  picture (2026-11-02 tick). `guides-1440p.png` against `be`'s zero-field `be-1440p.png`
  (`28292742c88b8e01`): MAD **0.3925** per channel, max 19, **0.47%** of pixels moved >2, 0.01%
  >8 - a real but near-neutral field, the same order as bd's `--send-ahead` diff (0.41) and far
  below the blend's 5.74. So `put(rgba, motion=...)` is wired end to end (zero field is
  byte-identical, `be == bb`, MAD 0.0000; a real one is not), which is what the run was for - but
  the +15 ms it costs buys a 0.4-level change on the synthetic card, so the case for spending on
  frame generation / temporal upscaling is weaker than the plan assumed. That decision is still
  the user's ("Ask first"), and nothing was queued this tick.

* learned: the `--motion-guides` request could not run as written, so it was re-ided (2026-11-02
  22:13 tick). Commit 083de9c rewrote `runs/queue/r2026-11-02-bh.json` to the motion-guides run,
  but the box's runner had already consumed the old content - `runs/done/r2026-11-02-bh` landed at
  20:58:45, 30 s after the 20:58:17 queue push - and `tools/auto_runner.py` skips any id whose
  directory is on the results branch (`done_ids`, line 456: "done and published, skipping"). One
  run per id, so the rewritten file was inert; the same argv was queued as `r2026-11-02-bi`
  (artifact `bi-1440p.png`) and pushed as d19e1a5. The stale `runs/queue/r2026-11-02-bh.json` is
  left in the tree untouched (skipped every pass) rather than edited. Nothing else changed: the
  shm-table findings, the "nothing queues" build item and the reply-format call stand as recorded.

* learned: `r2026-11-02-bg` answers the 1080p half, and the answer is that the pipe was the cost,
  not the pixels (2026-11-02 tick). Exit 0, 120/0, 1080p with pixels, `--shm`, worker patch
  `0aabc30ec374` at port 9d08f41, gate released at WARN with no wait. Steady median **19.5 ms /
  51.2 fps** (the 55.3 ms / 18.1 fps headline is the 4.2 s frame-0 recv), against az's 31.6 ms /
  31.6 fps on the same build and shape - 12.1 ms off, at the low end of the 18-19 ms prediction.
  Same build, same n=119 input: `bg-1080p.png` is byte-identical to `az-1080p.png`
  (`4d1e3152cb345e90cdfc2b53345cb679cfa54c90`), so the serial shm path moved no 1080p pixel either.
  Split: capture 2.5, send 1.3 (min 1.0, max 3.1 at frame 0), recv 14.7 (min 13.5, max 4193.6 at
  frame 0), display 1.1; worker 12.9/13.3/14.1/13.2 ms at frames 29/59/89/119 =
  network+composite 7.9 + proxy 2.2 + readback 2.2 + reply 0.7. So at 1080p the pixel channel is
  ~2.9 ms of the worker, not the 16.7 ms the az-vs-ba pipe pair attributed to it - that delta was
  mostly the client's pipe read. 1080p-with-pixels is now 19.5 ms / 51.2 fps, 2.8 ms over the
  16.7 ms 60 fps budget; every no-pixel reference in the table is a pipe number, so
  `r2026-11-02-bh` (1440p, no pixels, `--shm`) is queued to size the channel at 1440p.

* learned: (2026-11-02 tick). Exit 0, 120/0, `gpu_before` = WARN after waiting the full 150s, `gpu_after` =
  BUSY at 59% utilisation, so all three gate fields are now populated and the require_idle flag is
  live in the policy. Steady median 26.4 ms / 37.9 fps against ax's 25.8 ms on the same 120-frame
  1440p no-pixel shape - a 0.6 ms difference, inside the 29.1-vs-35.3 ms spread already seen between
  identical 1440p runs. The gate held its full timeout and the card was still WARN when it let the
  run go, then BUSY when it finished, so this is a valid demonstration of the mechanism but not a
  quiet-card timing sample. A repeat run would just wait another 150s and start at WARN again: the
  resident set (chromium, msedge, Telegram, signal-desktop, shelly-ui, signon-ui) plus the game
  already noted means the box is chronically busy. But WARN is the bar the gate releases on - it
  means "resident, not contending" - so a WARN "before" IS an acceptable sample and only a BUSY
  "before" is not. ay released at WARN after its 150s timeout, so ay and ax are usable numbers;
  the pessimistic "nothing here is trustworthy" reading was wrong. The real finding is that the ~26 ms 1440p
  no-pixel figure is stable across both (25.8 / 26.4), and that the pixel channel costs ~18 ms at
  1080p (az 31.6 ms with pixels vs ao's 13.6 without) - which needs a same-build pair to trust.

* learned: cell is filled at 31.6 ms / 31.6 fps. ba completes the same-build pixel/no-pixel pair; the next
  tick reads its result to decide whether the ~18 ms gap is the pixel channel or the resolution.
  The resolution choice in "Ask first" remains open and still gates the next build.

* learned: steady median **14.9 ms / 67.3 fps** at 1080p no-pixel on az's checkout - near ao's older 13.6 ms
  and nowhere near 27 ms, so 1080p is not slower on this build and the ~16.7 ms gap against az's
  31.6 ms is the pixel channel, not the resolution. The "Ask first" resolution note now carries the
  verdict; the next build target still needs that product decision, so nothing was queued this tick.

* learned: `r2026-11-02-bb` answers the reply-path question, and the answer is "not the payload"
  (2026-11-02 tick). Exit 0, 120/0, 1440p with pixels on az's build: steady median **39.7 ms /
  25.2 fps**, recv median **29.4 ms** (spread 27.4 min / 3827 at frame 0 - warm-up only). Against
  the same build: az 1080p-with-pixels recv median 23.3 and ba 1080p-no-pixels 9.9. The client's
  recv above the worker's own frame is ~4 ms at BOTH 8.3 and 14.7 MB, i.e. ~0.3 ms/MB - flat, not
  payload-proportional. The 23.3 -> 29.4 rise is the worker, not the handoff: its
  network+composite goes 9.0 -> 14.4 ms with area while readback 3.5 + reply 4.8 stays 8.3 ms. So
  an FP8 reply would recover ~4-6 ms of 39.7, not 13. Also, bb's 39.7 sits above the 29.1-35.3 ms
  spread seen between identical 1440p runs (as/au read 35.7/35.8), so part of its 8 ms gap over az
  is sample noise. Verdict: the reply path is a minor lever; 60 fps needs the neural pass cut too.

* learned: * Blocked: the reply-format decision is now a product choice and sits in "Ask first" - FP8 output
  (quality loss, ~4-6 ms) vs changed-tiles vs accept <60 fps at 1440p. Nothing queued this tick:
  the next timing would repeat known numbers, and no build target can be chosen until that call is
  made. The resolution decision stays open and is now clearly secondary.

* learned: per-frame stages, not `stdout.log` - the client prints only run means plus send/recv spreads, so
  there is no per-frame capture/send/recv/display sample at 29/59/89/119 and the client row below is
  a mean, not a median. Steady values, ms, frames 29 / 59 / 89 / 119 (2026-11-01 tick):

* learned: | run | worker total | proxy | network+composite | readback | reply |
  |---|---|---|---|---|---|
  | as | 24.3 / 21.9 / 22.1 / 20.8 | 1.9 / 1.9 / 3.1 / 1.9 | 14.8 / 12.7 / 11.8 / 12.4 | 3.0 / 2.8 / 2.9 / 2.8 | 4.6 / 4.5 / 4.3 / 3.8 |
  | au | 22.5 / 22.5 / 24.1 / 21.9 | 2.4 / 1.9 / 2.2 / 2.1 | 12.3 / 13.1 / 12.5 / 12.9 | 2.9 / 2.8 / 3.6 / 2.7 | 4.9 / 4.7 / 5.7 / 4.2 |

* learned: The two runs agree within a millisecond on every stage; both workers' steady medians are ~22.3 ms.
  Client means: capture 2.9 (as) / 2.8 (au), send 4.8 / 4.6, display 2.1 / 2.2, recv median 26.2 /
  26.3 - so the 35.7 / 35.8 ms median frame is ~2.9 capture + 4.8 send + 26.2 recv + 2.1 display,
  and recv is the worker's 22.3 plus ~3.9 ms of shm handoff. as's send max 8.6 ms at frame 23 is a
  one-off (au's max is 6.9); frame 0 carries the warm-up in recv (3948 / 4389 ms) and nothing else.
  Worker split of the 22.3: network+composite 12.7, reply 4.4, readback 2.8, proxy 1.9.

* learned: (2026-11-01 tick). 60 fps needs 16.7 ms against 35.7 ms measured, i.e. 19.0 ms off. The neural
  pass is the largest identified stage at 12.7 ms - 36% of the client frame, 57% of the worker's -
  so it is the candidate; but deleting it outright still leaves 23.0 ms, and adding the pixel
  channel (readback 2.8 + reply 4.4 = 7.2 ms) only reaches 15.8 ms if model *and* pixels both go to
  zero. Client capture+send+display is another 9.8 ms and the handoff ~3.9 ms. So a 1440p build
  cannot be justified as one stage, and the only measured path under 16.7 ms remains 1080p
  (14.5 ms / 69 fps, no pixels). The resolution choice is the real lever and it is not this tick's
  to make - it is now the first item under "Ask first". Nothing queued this tick.

* learned: steady median 35.8 ms / 28.0 fps, reproducing as's 35.7 ms / 28.03 fps on the same 120-frame pixel
  shape - so au is the second clean sample and at's 43.8 ms / 22.8 fps was warm-up-bound, not a
  regression: au's worker frames 1-2 read 91.9/87.7 ms yet settle to 22.5/22.5/24.1/21.9 at frames
  29/59/89/119, matching ah's 22/22, and at's 30-frame window never left that warm-up. Quote 1440p
  against ~35.7 ms / 28.0 fps. Pixel neutrality holds: au's after.png is byte-identical to as's
  (sha256 28292742c88b..., MAD 0.0) at the same n=119 input, so the default path changes no pixels;
  the au-vs-ah `nomotion.png` diff is not a same-input pair (bar at x833 vs x203, n=119 vs n=29) and
  reads the same 38.90 fixture confound the as item already documented - it says nothing.

* learned: disagreeing samples taken on different checkouts — as 35.7 ms / 28.03 fps (client b44da39) vs at
  43.8 ms / 22.8 fps (client d666a51) — and at's 30-frame median is warm-up-bound (frames 1-2 at
  48.4/46.2 ms against ah's 22.1/22.7), so at is not the live-path figure. au repeats as's 120-frame
  pixel shape at the current checkout to give a second sample and a same-input after.png.

* learned: `r2026-10-31-ar` (`--work-scale 0.75`) exited 3 at frame 0: the worker refused "the client expects
  NGX upscaling (1920x1080 -> 2560x1440); this worker runs the network at one size", so work-scale
  cannot be measured on this port. `r2026-10-31-ap` (default, no motion flag) exited 0: 120/0,
  **24.6 ms median / 40.7 fps steady**, confirming the flipped no-motion default took effect (the
  21.8 ms prediction was 5 ms low; 24.6 is still under the 29.1 ms motion-on figure). `r2026-10-31-aq`
  (small model) exited 0 but was **slower**: 26.5 ms / 37.8 fps steady, so the small network is not
  the 1440p lever either. Per-stage scheduling cost wins by default. Picture half queued as
  `r2026-10-31-as` (default path + `--save-after`, 120 frames, 1440p) to diff its output against
  `r2026-10-30-ah`'s no-motion picture before quoting the 24.6 ms figure.

* learned: (2026-11-01 tick). The run exited 0, but the pair it was queued to diff is confounded: the
  synthetic fixture moves a 320px bar with the grab index (`minimal/capture.py`,
  `bar = (n*7) % (w - w//8)`), and both `--save-after` files hold the LAST frame — as ran 120 frames
  (n=119, bar at 833) where `r2026-10-30-ah` ran 30 (n=29, bar at 203). Offline this tick: those two
  input frames are byte-identical only outside the bar positions (MAD 37.35 with the bars in,
  0.0000 / max 0 with them excluded), so as-vs-ah's MAD 38.90 mostly measures the fixture. Cutting
  the bars out of the comparison does not rescue it (MAD 5.07, max 34, 99.46% of pixels moved) —
  the pass is a global network, so it reads the bar and the outputs legitimately differ everywhere.
  as's 35.7 ms median is the real new number, and it is the pixel-path shape, not ap's: `--save-after`
  makes `want_pixels` true, and the worker then pays a 14.7 MB readback plus a 14.7 MB reply per
  frame. ap's 24.6 ms / 40.7 fps is a no-pixels benchmark; as (35.7 ms / 28.03 fps) and ah
  (36.1 ms / 27.67 fps, same 30-frame pixel shape) agree. The live path must show or save its output,
  so quote 1440p against ~35.7 ms, not 24.6, until a same-input pair exists.

* learned: fixture's n=29 frame (MAD 0.0000, max 1, no pixels >2 — same input), and its `after.png` is
  byte-identical to `r2026-10-30-ah`'s `nomotion.png` (MAD 0.0, PSNR inf), so the default
  scheduling path changes no pixels. Steady median 43.8 ms/frame (22.8 fps) for the 30-frame
  pixel shape; quote that, not the 180.1 ms frame-0-inflated mean. The remaining 1440p levers
  are the pixel channel (readback+reply ~11 ms) and capture 3.0 + send 4.8 ms.

* learned: bb completes the same-build 1440p pixel cell and the 60 fps arithmetic at 1440p does
  not close (r2026-11-02-bb, 2026-11-01 22:21Z, exit 0, 120/0, gate waited 0.0 - card already WARN).
  **1440p with pixels: 39.7 ms median / 25.2 fps steady**, recv mean 61.6, send 5.4, capture 2.8,
  display 2.3. Same-build set, medians: 1440p no-pixel 25.8 (ax) / 26.4 (ay); 1440p pixel 39.7 (bb);
  1080p no-pixel 14.9 (ba); 1080p pixel 31.6 (az). So the pixel channel costs ~13.6 ms at 1440p and
  ~16.7 ms at 1080p - roughly a fixed ~14 ms, not proportional to payload, which is why 1080p's
  total looks worse than 1440p's delta. bb is also 4 ms slower than as/au's 35.7 on older clients;
  that is spread or a regression, not resolved here. **The arithmetic: 39.7 ms needs 23.0 ms off for
  60 fps. A zero-cost reply saves at most 13.6 ms and still leaves 26.1 ms - the no-pixel frame -
  which is itself 9.4 ms over budget. So 60 fps at 1440p is not reachable by the reply path alone,
  or by the neural pass alone (12.7 ms), or by resolution (8.1 ms). It needs the pixel channel AND
  the model AND the client's own 10.5 ms of capture+send+display. That is three levers, and the
  plain statement is that this port is not going to hit 60 fps at 1440p with the current design.**

* learned: `r2026-11-01-aw` establishes the GPU baseline but the card was BUSY (exit 0). `Dying Light The Beast` holds 5.6 GiB, plus browsers and desktop apps; the card idles at 210/3105 MHz. Timing runs are not evidence until a probe reads idle.
* learned: `r2026-11-02-ay` proves the idle gate works and also proves the card never reads idle
* learned: `r2026-11-02-ba` is queued (1080p no-pixel on az's checkout), and az's 1080p-with-pixels
* learned: `r2026-11-02-ba` answers the same-build pair question (2026-11-02 tick). Exit 0, 120/0,
* learned: the 1440p pixel path is itemized, and it is the worker's `stderr.log` that carries the
* learned: no single 1440p stage clears 60 fps; the one named candidate is `network+composite`
* learned: `r2026-11-02-ax` completed (exit 0, 120/0, steady 38.81 fps) but its result.json has gpu_before/gpu_after null and idle_waited_s 0.0 — the require_idle gate did not write the probes. The 1440p resolution decision in "Ask first" is still open and still gates the next build; ax does not answer it.
* learned: `r2026-10-31-au` settles the 1440p pixel-path number (2026-11-01 tick). Exit 0, 120/0,
* learned: `r2026-10-31-au` is queued (2026-11-01 tick). The 1440p pixel-path number rests on two
* learned: the 1440p lever decision is settled, and work-scale is dead (2026-11-01 tick, read ap/aq/ar).
* learned: `r2026-10-31-as` cannot answer the quality question, and it corrects the 24.6 ms figure
* learned: `r2026-10-31-at` is quality-neutral (2026-11-01 tick). Its `before.png` matches the

* learned: ba closes the same-build 1080p pair, and the pixel channel is confirmed as the lever
  (r2026-11-02-ba, 2026-11-01 21:28Z, exit 0, 6.4s, gate waited 0.0 - the card was already WARN).
  1080p no-pixel on az's checkout: **14.9 ms median / 67.3 fps steady** (120/0), against az's
  31.6 ms / 31.6 fps *with* pixels on the same build. So the pixel channel costs **16.7 ms at
  1080p** - more than the entire no-pixel frame - and it is not a cross-build artefact. The 1440p
  delta reads ~9.6 ms (35.7 pixel vs 26.1 no-pixel) but spans clients, so treat it as unconfirmed.
  Consequence for the resolution decision: in shippable terms (pixels mandatory, since the live
  path must show its output) 1440p is 35.7 ms / 28.0 fps and 1080p is 31.6 ms / 31.6 fps - **only
  4 ms apart, both under 60 fps**. Dropping to 1080p buys 4 ms and nothing else; the 14.9 ms
  no-pixel ceiling is not a product path. So the resolution choice is nearly moot and the build
  should target the pixel channel: readback 2.8 + reply 4.4 at 1440p, but the measured channel cost
  is 16.7 ms at 1080p, which means most of it is fixed overhead in the handoff, not per-pixel work.

* learned: the four-cell resolution set is NOT yet same-build, and the pixel channel looks like
  the real lever, not resolution (2026-11-01 21:25Z tick). Current-checkout runs: ax 1440p
  no-pixel 25.8 ms / 38.8 fps, ay 1440p no-pixel 26.4 ms / 37.9 fps, az 1080p **with pixels**
  31.6 ms / 31.6 fps. Older-checkout runs: ao 1080p no-pixel 13.6 ms / 73.6 fps (client from
  2026-10-30), as/au 1440p with pixels 35.7/35.8 ms / 28.0 fps (clients b44da39/d666a51). Read
  as-is the table says 1080p with pixels (31.6) is *slower* than 1440p without pixels (26.1) and
  only 4 ms faster than 1440p with pixels (35.7) - i.e. the ~18 ms pixel channel swamps the ~4 ms
  resolution step. But az and ao differ in client build, so the 18 ms figure is not safe. The one
  run that makes it safe is ba: 1080p no-pixel on az's checkout. If ba lands near 13.6 ms the
  pixel channel is the lever and resolution barely matters; if ba lands near 27 ms then 1080p
  itself is slower on this build and the older 13.6 was a different code path. Either way the
  next build targets the pixel channel, not the neural pass, and "keep 1440p" stops being the
  expensive option. az's gate held 285s (4.75 min) waiting out the game's BUSY - the policy is
  doing its job and the wait is the cost of numbers you can trust.

* learned: the gate works (r2026-11-02-ay, 2026-11-01 21:15Z, exit 0, 8.0s). With
  `require_idle = true` in the policy, `idle_waited_s` is **150.0** and `gpu_before` is WARN
  (chromium, signal-desktop, msedge, Telegram, shelly-ui, signon-ui resident, "not contending"),
  so it held 2.5 minutes for the card to leave BUSY and then ran. `gpu_after` reads BUSY at 59%
  utilisation - the worker's own pass fills that sample, so read the "before" line as the gate's
  decision and the "after" line as evidence the card was working. Steady median **26.4 ms / 37.9
  fps**, against ax's 25.8 ms on the same shape: the pair agrees to 0.6 ms and 1.0 fps, so the
  no-pixel 1440p figure is stable at ~26 ms. The gate costs 2.5 minutes when the card is busy and
  nothing when it is not.

* learned: the unit runs the gate code, but the policy does not switch it on (r2026-11-02-ax,
  2026-11-01 21:02Z, exit 0, 8.7s). The executor is refreshed - it wrote the new result fields - and
  yet `gpu_before`, `gpu_after` are both `null` and `idle_waited_s` is 0.0, which only happens when
  `require_idle` is false. So `/opt/neuralscreen/policy.toml` on the box still lacks the flag; the
  unit update installed the script, not the policy. Add `require_idle = true` there (top level, or
  on the `minimal*` entries) and the next run will hold on BUSY. Meanwhile ax is a usable 1440p
  no-pixel sample: **25.8 ms median / 38.8 fps steady**, 120/0 frames, reference model (`blend
  scale 0.7397`), against ap's 24.6 ms on the same shape - the pair agrees within 1.2 ms. Note the
  card was still BUSY when it ran, so quote it with that caveat.

* learned: the GPU box has a game resident, but that is weak evidence for the 29-36 ms spread
  (r2026-11-01-aw, 2026-11-01, exit 0, 21s). The probe reads BUSY: `DyingLightGame_TheBeast_x64_rwdi.exe`
  holds 5670 of 16376 MiB, with Chromium/Signal/Edge/Telegram gpu-processes and kwin_wayland
  beside it. But utilisation is 7%, power 14.2 W, P8, 47 C - nothing is taking compute time, so a
  resident idle app does not slow a frame and 6.6 GB of VRAM stays free. The likely variance
  source is the clock state at each run's start: the card sits at 210 of 3105 MHz between runs and
  ramps when work arrives. Verdict semantics now separate contention (BUSY) from presence (WARN);
  a low clock is a note, not a verdict. Close the game for a clean baseline because it removes a
  wake-up risk and the ambiguity, not because 5.6 GiB is scarce.

* learned: the zero motion field is no longer sent by default (2026-10-30 tick, commit b4bee54).
  `minimal/__main__.py` now defaults `no_motion=True` and `--motion` opts back in; `--no-motion`
  still parses so existing run requests work, and old requests that omit both now take the fast
  path instead of the 29.1 ms one. Not a quality trade: the field is all zeros and the pictures
  are byte-identical (r2026-10-30-ah vs -ad, MAD 0.0). The Wine/NGX arm needs `--motion` added to
  its argv, since it derives flow from the field. Tested in `tests/test_motion_flag.py` (default,
  opt-in, legacy flag); suite 344 pass / 32 skip, the 9 failures are the same libGL/SDL2 import
  errors this box always has. NOT verified: no queue run yet, so the expected ~5 ms send saving at
  1440p is still the measured motion-on/motion-off delta, not a run of the new default.

* learned: the motion field is all zeros - `loop.py` builds one and reuses it, because a stream
  cannot supply real vectors. So `--no-motion` is not a quality trade: `serve` zero-fills its
  motion buffer when none arrives and calls that the identity reprojection, and the pictures are
  byte-identical (r2026-10-30-ah vs -ad, MAD 0.0). At 1440p the field is 14.7 MB of zeroes per
  frame, 5 ms of send and 7.5 ms of frame. Send-ahead 2 hides only ~1.8 ms of it (1080p 19.9 ->
  18.1 ms), so stop sending it rather than overlap it. `--motion-small` matters only if real
  vectors ever arrive.

* learned: 60 fps is a resolution question, and 1080p already clears it (r2026-10-30-aj/-ak,
  2026-10-30, both exit 0, no pixels, `--no-motion`). 1080p **14.5 ms = 69.0 fps** (capture 1.9
  / send 2.9 / recv 10.0); 720p 7.3 ms = 137.8 fps. With motion on, 1080p was 19.9 ms (50 fps),
  so motion costs the 60 fps margin at 1080p and 1440p alike. 1440p no-motion is 21.8 ms
  (45.9 fps): 60 fps needs 16.7 ms, i.e. 5.1 ms (23%) off the GPU pass. The small network
  measured ~1.14x on that pass (~2 ms), so on its own it does not close 1440p; 1080p does not
  need it.

* learned: `--motion-small` hangs the port at init, reproducibly (r2026-10-30-ag and -ai,
  2026-10-30, both exit 3): serve prints 2560x1440/model/shaders/seed and the build stamp, then
  never reaches `serve: device`, and the client times out on frame 0 after 60 s. Two runs, same
  shape, so it is not a flake and not resource contention (ae/af/ah ran between them). Do not
  queue it again without fixing the init path.

* learned: `--motion-small` is dead in the pipe path, reproducibly (r2026-10-30-ai, 2026-10-30,
  exit 3 after 60.5s). It repeats ag exactly: the worker logs its two init lines and then its
  `serve: 2560x1440, model ...` banner, never reaches the device line, and the client times out
  on frame 0 after 60s, so no picture was saved and its median does not exist. Same patch
  0aabc30ec374 as af/z, so the two full-motion numbers stand (29.1 ms / 34.3 fps against
  21.8 ms / 45.9 fps with `--no-motion`); only the reduced path is unmeasurable. `minimal/__main__.py`
  already documents the flag as NOT USABLE in the pipe path, and ai ran without `--shm`, so the
  never-tested variant is `--shm --motion-small`, not a third repeat of this one.

* learned: the motion field is 5 ms of send and 7.5 ms of the frame (r2026-10-30-af/-ah,
  2026-10-30). 1440p no pixels: 29.1 ms with motion, 21.8 ms with `--no-motion` (45.9 fps),
  split capture 2.7 / send 5.1 / recv 14.0. The picture is byte-identical without it on the
  synthetic card (MAD 0.0 vs ad), so the fixture cannot judge quality. BGRA is implemented and
  measures nothing (29.3 vs 29.1): the CPU swap was already gone from the path, and the RGBA
  picture is still 9f13979b168dc3a0. The send is not the copy - 14.7 MB into shm is 1.6 ms, and
  even without motion send is 5.1 ms.

* learned: the BGRA handoff was only half wired. `0baa2fe` made the capture leg return BGRA
  (`minimal/capture.py`), added `FRAME_FLAG_COLOR_BGRA = 0x80` and the port's
  `expandRgba8ToProxy(..., bgra)` shader swizzle, and gave `Worker.send` a `bgra=` argument —
  but `minimal/loop.py` never passed it, so every real screen frame went out labelled RGBA and
  the port did no swizzle. Nothing caught it because every run so far used the synthetic card
  (`bgra = False`) or the mock. Fixed: `Pipeline.bgra` is read from the source, forwarded on
  both the serial and pipelined send paths, and `_save_rgba` converts at save time (a BGRA
  `--save-before` used to be written with red and blue swapped). Tests: 339 pass, 32 skip, and
  the 9 failures are the same libGL/SDL2 import errors this box always has; the new tests drive
  both loops with a recording worker (3 cases). NOT verified: the 1440p number — the standard
  card is RGBA and cannot exercise the path, and no device here, so the 6.9 ms claim is still
  the `swapbench.py` figure from the earlier tick, not a measured end-to-end gain.

* learned: the per-frame cost is linear in pixels with a tiny intercept, but the 1440p point is
  6.2 ms under its earlier twin (r2026-10-30-x/y/z, 2026-10-30, all exit 0, 120 done / 0 skipped,
  patch 0aabc30e in sync, reference model, fused, synthetic). Client median 9.4 / 19.9 / 29.1 ms
  at 720p / 1080p / 1440p = 3.80 ms fixed + 7.034 ms/Mpx (residuals -0.9 / +1.5 / -0.6 ms, so
  genuinely linear). The worker's own total fits 3.05 + 3.79 ms/Mpx and `network+composite`
  2.05 + 2.73 ms/Mpx, i.e. the model is ~39% of the client's per-pixel cost and the fixed part
  (upload+submit+composite) is only 2-3 ms - there is no fixed overhead worth hunting, the neural
  pass is what scales. Steady fps 106.6 / 50.3 / 34.3 tracks 1/area (4x pixels -> 3.1x slower).
  The finding is the spread: z's 29.1 ms at 1440p is 17.6% under r2026-10-30-w's 35.3 ms on the
  same patch, far outside the ±1.5 ms residuals, so run-to-run spread at 1440p is ~6 ms and the
  fit's slope is only good to a few percent - repeat the sweep before quoting either. Capture and
  send also scale with area (0.9/1.8 ms, 2.6/5.7/10.0 ms); the 3.7 s frame-0 warm-up is constant.

* learned: the small network runs in the port and is NOT the bottleneck (r2026-10-30-t/u/v/w,
  2026-10-30, all exit 0). t: 31 blocks / 77 tensors, blend_scale 0.7671. serve confirms
  `blend scale 0.7671 (block30...)`, so the path is real. 120-frame medians, same binary:
  no-pixel small 30.9 ms vs reference 35.3 ms (1.14x); pixel path small 56.4 ms vs reference
  50.4 ms (0.89x). The directions disagree, so the model difference is within noise. The old
  reference figure of 24.7 ms (r2026-10-29-f) did not reproduce (35.3 ms on 0aabc30e); never
  compare across builds - run the pair in one session.

* learned: fused and unfused are byte-identical on the port (r2026-10-30-r vs -s, 2026-10-30,
  both exit 0, three frames, 2560x1440, same card). `serve: graph unfused - reference kernels`
  produced exactly the bytes `serve: graph fused` did (MAD 0.0, 0 changed pixels, PSNR inf).
  So the generic schedule computes what the reference kernels compute, and fusion is safe to
  carry into the small network. Unfused median 234.6 ms vs fused 77.4 ms: the reference path is
  for parity only, never for speed.

* learned: the 310.9.16 small model is real and only ~9% faster end-to-end in NGX
  (r2026-10-30-o/p: preset 1 57.48 ms/frame, preset 2 52.65 ms/frame, 1.09x; pictures differ
  MAD 4.4661, p99 18; old mean [145.8,131.6,142.6], new [146.0,128.4,148.4]). Both entries run
  under xvfb-run. The gain is small because the model is ~11 ms of a ~57 ms Wine frame.

* learned: the 120-frame preset pair is queued as r2026-10-30-o (ngx-old, preset 1) and
  r2026-10-30-p (ngx-new, preset 2), 300s each; nothing measured yet. The next tick reads the
  medians and worker clocks and diffs ngx-old-120.png against ngx-new-120.png; identical
  pictures mean the hint did not switch networks.

* learned: the 310.9.16 small network RUNS on the live path (r2026-10-30-m, 2026-10-30, exit 0,
  7.2s, 3 frames, 0 skipped). Worker log: `direct feature 18 ready: 2560x1440 preset=2
  result=0x00000001`, two warm-up frames discarded, frames 1-3 delivered; worker clock 54.0
  ms/frame. `ngx-live.png` is a real picture (mean 140.8, std 65.4, max 234 - the same
  no-clipping signature as NGX's output). So the earlier six-row matrix said nothing about this
  DLL: its `--test` path creates through the DLL's `CreateFeature` and evaluates through
  `NGX_D3D12_EVALUATE_DLSS_EXT` (Core), which cannot know the DLL's handle. Do not use
  `m0_env_gate.sh`/`ngx_matrix.py` to judge a DLL until `Evaluate()` is changed to call
  `g_nr_evaluate` and the host is rebuilt. The launcher fix (1a28d42) is what made the live run
  possible: a relative `NS_WORKER_CMD` script now resolves against the repo root, because
  `xvfb-run` does not guarantee the repo as the worker's cwd (r2026-10-30-l).

* learned: r2026-10-30-l (`ngx-live`) never reached the network — exit 3 in 3.6s. The worker died
  at frame 0 with `bash: native/run_worker.sh: No such file or directory` (BrokenPipeError while
  sending frame 0), so this run says nothing about the 310.9.16 small model or EvaluateVideo, and
  the "run that decides whether 310.9.16 works" claim above is void. The worker line the policy
  supplies is relative (`bash native/run_worker.sh --prefix /opt/neuralscreen/wine`) and the box's
  staged checkout (`/opt/neuralscreen/state/repo`, per the traceback) evidently has no `native/`
  even though this repo does. Box-side staging or policy fix (absolute path, or ship `native/`):
  no worker run can reach frame 0 until it lands, so the step-1 parity comparison stays blocked.

* learned: the control matrix measured the GATE, not the DLL (r2026-10-30-k, 2026-10-30, exit 1
  in 14.3s). Every direct row failed evaluate 0xBAD00004 for both DLLs and both spoof settings;
  the core row failed earlier at create 0xBAD0000B. The cause is in
  `native/dlss5-feed-host64.cpp`: `CreateFeature` calls `g_nr_create` (the DLL's own
  `NVSDK_NGX_D3D12_CreateFeature`), while `Evaluate()` - the `--test` path - calls
  `SafeEvaluateDLSS`, i.e. `NGX_D3D12_EVALUATE_DLSS_EXT`, which ends in the NGX Core entry point.
  A handle created by the DLL is not known to Core, so it is FeatureNotFound for every preset,
  every DLL and with or without the arch spoof. `EvaluateVideo` (the live path) calls
  `g_nr_evaluate` directly and does not have the bug, which is why the earlier live runs worked.
  So the matrix is not a DLL instrument until the gate's evaluate is fixed; the earlier
  "harness/driver changed" reading of this run was wrong. `r2026-10-30-l` (entry `ngx-live`)
  tests the real path at preset 2 and is the run that decides whether 310.9.16 works.

* learned: the NGX control matrix is queued a second time as `r2026-10-30-k` (2026-10-30 tick,
  entry `ngx-matrix`, 300s, no args/artifacts, id `-j` spent on the argv[0] exec failure) because
  the plan says `xvfb-run` is installed on the box now and the old id cannot be reused. Nothing
  measured yet - the harness still has no SUMMARY row in this repo, so the next tick reads
  `runs/done/r2026-10-30-k/stdout.log` and acts on its verdict rather than queuing again.

* learned: r2026-10-30-j never ran, so the control matrix still says nothing (2026-10-30, read
  the result, no new run). Exit 125, `FileNotFoundError(2, 'No such file or directory')` for the
  entry `xvfb-run -a uv run python tools/ngx_matrix.py --baseline`; the run directory holds only
  command.txt, report.md, request.json and revision.txt - no stdout.log, stderr.log or
  result.json, therefore no SUMMARY row and no measurements. The failure is at exec of argv[0]
  (`xvfb-run` missing on the box's PATH, or the policy argv un-split), so it is not evidence
  about either DLL, the prefix or the driver; the harness never started. Box-side fix needed
  before anything can be read; do not re-queue j.

* learned: the NGX control matrix is queued as `r2026-10-30-j` (2026-10-30 tick, entry
  `ngx-matrix`, 300s, no args/artifacts) and nothing was measured yet. The item stays at the top
  of the plan so the next tick reads `runs/done/r2026-10-30-j/stdout.log` and acts on its
  `SUMMARY` line rather than queuing it a second time. The port-build `r2026-10-30-i` landed
  first, so the harness is being run on the current binary.

* learned: the unfused-parity build half is done and in sync (r2026-10-30-i, 2026-10-30 tick).
  Exit 0 in 8.8s, `port: /opt/neuralscreen/port (9d08f41)`, `patch ... 0aabc30ec374`, 17 files
  changed or added, 15 shader modules / 78 PTX kernels, and the binary's own line says
  "rebuilt: ... is patch 0aabc30ec374..., which is the patch applied - runs will be in sync". So
  the staged binary now carries `serve`'s `DLSS5VK_UNFUSED=1` handling; the only thing still
  missing for step 1 is the box-side policy entry that can set the flag. Nothing was queued this
  pass - step 1 needs `/opt/neuralscreen/policy.toml` to gain a `minimal-unfused` entry (same
  argv as `minimal`, env `NS_WORKER_CMD` + `DLSS5VK_UNFUSED=1`), and step 2 needs the box to hold
  the small model at the path the executor passes to `serve --model`. Both are box configuration
  and stay here rather than being guessed.

* learned: the unfused parity run is unreachable from a request as the box is configured (2026-10-30,
  no measurement; tick before i). `tools/auto_runner.py` builds the worker's env from the policy
  entry only - a request contributes `args`, `timeout_s`, `artifacts`, `manual`, `note` and nothing
  else - so `DLSS5VK_UNFUSED=1` can only arrive through `[entry.env]` in `/opt/neuralscreen/policy.toml`.
  The `minimal` entry there sets `NS_WORKER_CMD` and no unfused flag, and putting the flag on `minimal`
  would make every run unfused, so it needs a second entry (`minimal-unfused`, same argv, env
  `NS_WORKER_CMD` + `DLSS5VK_UNFUSED=1`) installed on the box - box configuration, not this repo.
  The build half is queued as `r2026-10-30-i` (port-build, must stamp `0aabc30ec374`), so the binary
  is current when that entry exists; step 1 stays here until the parity frame can actually be served.

* learned: serve can run the unfused graph now, so the parity comparison the plan asks for is
  actually possible (2026-10-30, patch `0aabc30ec374`, no run). `src/serve.cpp` pinned
  `nr::Graph::Options{.fusedBlocks = true}` while every other entry in `main.cpp` went through
  `fusedBlocksEnabled()` (`DLSS5VK_UNFUSED=1`), which meant a worker run could only ever measure
  the fused graph - the unfused-vs-reference comparison was unmeasurable from the pipeline no
  matter what a queue entry said. serve now has the same static helper, same variable name and
  spelling, so one env set in the policy's entry covers both binaries, and prints
  `serve: graph fused (DLSS5VK_UNFUSED not set)` or `serve: graph unfused - reference kernels
  (DLSS5VK_UNFUSED=1)` before the first frame, because a parity run is only evidence for the
  graph it names. A new test (`test_serve_can_run_the_unfused_graph_too`) reads the served
  source out of the patch and refuses a literal `true` there again. Verified here: the patch
  applies to a pristine 9d08f41 worktree, and `g++ -fsyntax-only -std=c++20
  -DVK_ENABLE_BETA_EXTENSIONS` (repo's volk + Vulkan-Headers) passes on the patched serve.cpp;
  `pytest tests/` 328 pass / 32 skip / 9 failures, the same libGL/SDL2 import errors this box
  always has. NOT verified: no device, so neither the unfused graph's output nor its dispatch
  count. Next: rebuild the staged port (the binary still stamps the previous patch), then the
  box-side comparison against `verify`/`parity` - do not fuse anything until it matches.

* learned: the small network's blend weight is read from the model's own post block now
  (2026-10-30, no run). Step 1 of the integration was half done in the patch: `blockCount_` is
  the model's and the stage table is derived (`schedule --check --model /opt/data/tmp/model-fp8`
  prints 13 stages / 31 blocks / every block in one stage), but serve.cpp still looked the blend
  scale up at a literal block 70. The small model carries it at block30.layer0.blend_scale
  (0.76708984375 against the big model's 0.73974609375 at block70), so the literal missed, the
  catch-all swallowed the throw, and the readout would have printed "absent - defaulted to 1.0"
  and served with a blend cap of 1.0 - a wrong weight that looks like a healthy run, which is
  exactly the failure `check_blend_scale.py` exists for. The read is now
  `model->tensor(blockCount() - 1, 0, "blend_scale")` and the log names the block it read
  ("block30..."/"block70..."), with the found/fallback strings on separate arms. The checker
  transliterates the derivation (refuses a literal index) and still pins the big model's value:
  0.73974609375 at the read's own coordinates, the three neighbouring reads not that value.
  Verified here: patch applies to a pristine 9d08f41 and /opt/data/tmp/odl-verify4 rebuilds in
  sync (17 files, 78 PTX, patch 03246c10b315); `pytest tests/` 327 pass, 32 skip, 9 failures are
  the same libGL/SDL2 import errors this box always has. NOT verified: a device, so neither the
  unfused parity nor any fps. Next is step 2 of the item: serve hardcodes fusedBlocks = true, so
  make it honour DLSS5VK_UNFUSED=1 before the parity run.

* learned: the one-copy upload holds and the creep is gone (2026-10-30, read g and h; tick h+1).
  g is the port-build: exit 0 in 9.6s, `stamp: port 9d08f41 (17 modified) patch 9e90de0d48d0...`,
  15 shader modules / 78 PTX, "runs will be in sync" - so h measured the new binary. h: exit 0,
  120 done / 0 skipped, **40.7 fps steady** (median 24.6ms) against f's 30.63 and 29-f's 40.48 -
  the drop is fully recovered. `proxy` is flat where it used to creep: 5.4 / 6.3 / 6.6 / 6.8 ms at
  frames 29/59/89/119 (f: 6.3 -> 21.3, e: 5.0 -> 10.2), i.e. +1.4ms over the run against +15.0,
  and the split puts it in both halves (copy 3.5 -> 4.2, submit 1.8 -> 2.6) - neither the host
  copy nor the submit carries the old per-frame cost. Strictly, "119 no higher than 29" misses by
  1.4ms on four samples; read that as flat, not as a new creep. network+composite 13.3/13.4
  (29/119) unaffected, as it should be. Headline 15.6 fps is still the frame-0 warm-up (recv max
  4396.7ms at frame 0 of 120).

* learned: the one-copy upload is queued as two entries, build then measure (2026-10-30, tick f+1;
  no run). r2026-10-30-g is the port-build (stamp must name 9e90de0d48d0) and r2026-10-30-h is the
  120-frame f-shaped run; the pair exists because a verification run queued without a build
  measures the previous binary (the a/b lesson). Nothing read yet - accept only on h's numbers,
  and read g's stamp first.

* learned: the creep is in the host copies, not in preprocess, and the upload path cannot hold
  state (2026-10-30, read d/e/f against 29-f; no run). `proxy` is `since(began, afterUpload)` -
  the two `Context::upload` calls only; the expand and preprocess dispatches are inside
  `network+composite`. That upload code is byte-identical between the fast build (4b934233b924,
  29-f, 40.48 fps) and the slow one (7b827810f679, d/e/f): the 0305d1a..56cfb43 diff adds
  nr_schedule/nr_graph/nr_model and leaves serve.cpp, vk_context.cpp and kernels.cpp's upload
  path untouched, and upload allocates nothing per frame (staging_ is created once; every command
  buffer is freed after its wait). What does move is every 29.5MB host copy around /dev/shm: the
  client's own send doubled (median 2.0 -> 3.9ms, min 1.7 -> 2.7) and the worker's proxy memory
  copy climbed (5.0 -> 10.2 in e, 6.3 -> 21.3 in f) while every GPU stage stayed flat
  (network+composite 12.7/12.7/12.8/12.9 in 29-f against 13.4/13.4/14.6 in f). "The loss is
  entirely in preprocess" was also wrong arithmetic: worker totals are 18.5 of 29-f's 24.7ms
  median frame and 19.6 of f's 32.6, so the +7.9ms/frame is capture +0.6, send +1.9, recv +5.5
  (worker only +1.1). And f's 21.3ms proxy is one sample at frame 89 on a frame that took 35.9ms
  overall - read it as one bad frame until a run prints more than four samples. Why the copies
  slow across a run is still unattributed (page pressure, CPU contention with the client, THP);
  the next item removes two of the three copies and splits the timer so a run can say which half.

* learned: the proxy creep reproduces, so it is not box contention (r2026-10-30-f, 2026-10-30).
  Exit 0 in 9.6s, 120 done / 0 skipped, stamp `patch 7b827810f679` in sync. Steady 30.63 fps
  against r2026-10-29-f's 40.48 and e's 34.51 - the third reading below 40, so the drop is real.
  Headline 13.37 fps is the frame-0 warm-up (recv max 4593.4ms at frame 0 of 120) and should be
  ignored. `network+composite` is flat at 13.4/13.4/14.6ms (frames 29/59/89) while `proxy` reads
  6.3/5.7/21.3ms - the growth is late (~frame 89) rather than linear, which points at something
  accumulating per frame in preprocess rather than a constant extra cost. Next item is the proxy
  stage itself; the recorder is not implicated.

* learned: the table-driven recorder publishes the same frame (2026-10-30, read d and e). d, on
  stamp `patch 7b827810f679`, wrote before.png/after.png whose blobs are byte-identical to 29-e's
  (a1bafe2d07 / 1975cb4479): the schedule change moved no pixel, so the recorded graph is the
  same work. e, same stamp, exit 0, 120 done / 0 skipped: 14.73 fps headline (frame-0 recv
  4260.5ms) and 34.51 fps steady against 29-f's 40.48. The worker's own lines locate the loss:
  network+composite is flat (12.9/13.4ms at frames 29/119 vs 12.7/12.9 in f) while `proxy` climbs
  5.0 -> 10.2ms across the run where f holds 3.7-5.8, and client recv median rises 19.9 -> 22.9.
  A 15% steady drop whose whole size sits in preprocess is not evidence against the recorder, so
  step 1 was not reverted; r2026-10-30-f repeats the shape to see whether it reproduces.

* learned: the port-build the schedule change needed has landed and is in sync (r2026-10-30-c,
  2026-10-30): exit 0 in 9.6s, `stamp: port 9d08f41 (17 modified) patch 7b827810f679...`, 15
  shader modules / 78 PTX kernels, and the binary's own stamp line says "runs will be in sync".
  So r2026-10-30-d/-e are the first runs that can say anything about the table; a/b still cannot.

* learned: a queued verification run is only as good as the binary the box last built (2026-10-30,
  ticks a/b). 56cfb43 changed the recorder and 47d64fb queued the two runs to prove it, but no
  port-build was queued between them, so both runs stamped the previous patch 4b934233b924 and
  said OUT OF SYNC (checkout 7b827810f679). a's before/after are byte-identical to 29-e's
  (blobs a1bafe2d07 / 1975cb4479) and b's steady rate 35.17 fps sits under f's 40.48 - both
  consistent with the old build, neither evidence about the table. When a commit changes the
  port, the same pass that queues the verification must queue a port-build first, or the runs
  measure the old binary and report a clean exit 0 while proving nothing.

* learned: the recorder now walks a table, and the table is verifiable without a GPU (2026-10-30).
  `src/nr_schedule.{h,cpp}` classifies each block from its `layer` tensors' byte lengths (the
  `layer` field is the string "layer0", not an int - parsing it as an integer collapses the
  signature and every block comes back as 4 layers of the wrong order), walks them into stages,
  and `Graph::record` takes all its boundaries from it; the six ranges and the `block < 38` ViT
  constant are gone. `dlss5vk schedule --model <dir> --check` is device-free, and on both
  extracted models it prints exactly the table `tools/nr_schedule.py` prints (71: 1..4/5..8/9..14/
  15..22/23..30/31..38/39/40..47/48..55/56..61/62..65/66..69/70; 31: one working block per level),
  with the 71-block one also equalling the ranges the recorder used to hard-code. A pytest in
  tests/test_nr_schedule.py drives that mode for both networks against the reference tool. What
  this does NOT prove is pixel parity, because nothing here has a GPU - that is r2026-10-30-a/b.
  Also: the patch applies to a pristine 9d08f41 and rebuilds in sync (patch 7b827810f679, 78 PTX).

* learned: the 31-block network is NOT a different architecture (2026-10-30, offline on the
  extracted weights). Both networks in the 310.9.16 DLL were re-extracted here (large magic
  0x08cda732: 71 blocks / 153 tensors / 140.84 MiB, blend_scale 0.73974609375; small magic
  0x06c9dfdf: 31 blocks / 77 tensors / 108.61 MiB, blend_scale 0.76708984375) and every block
  byte length in the small one is a length the large one also has. `tools/nr_schedule.py`
  classifies blocks from those lengths using `fusedLayout`'s own formula and derives the stage
  table; on the 71-block model the derived table equals nr_graph.cpp's hard-coded ranges
  exactly (a test asserts it), and on the 31-block model it gives the same six levels, the same
  eight-block ViT bottleneck and the same post block, with one working block per encoder and
  decoder level instead of 1/3/5/7. So the integration is replacing six hard-coded ranges (and
  two ViT-chain constants keyed on block 38) with that table - not porting a second schedule,
  and not re-learning the layout. The earlier "block11.layer0.layer is 4,194,320 bytes against
  197,184" reading was the ViT stage compared against a c128 block; in the small model the ViT
  stage is blocks 11-18 with the same five tensors as the large model's blocks 31-38.

* learned: the BGRA handoff is implemented: the capture leg returns BGRA and sets
  FRAME_FLAG_COLOR_BGRA (0x80); the port's expand shader reads .bgra when the push constant's
  pad0 is 1. The wire flag is in protocol.py and serve.cpp. The tests still have the 9
  pre-existing import failures (libGL/SDL2 absent) but 320 pass.

* learned: the 310.9.16 DLL carries two networks and only the first is a drop-in (2026-10-30,
  offline in the sandbox; file sha256 cdfa6c1e..., 276,162,560 bytes). Its largest resource
  (147,695,410 bytes, magic 0x08cda732) is byte-identical to the 310.8.0 network already in
  /opt/neuralscreen/model - same 11 stages, 153 tensors, 71 blocks, same blend_scale. So the
  first extraction found nothing new. The second resource (113,893,343 bytes at offset
  152,515,824, magic 0x06c9dfdf) is the small/FP8 network: **31 blocks, 77 tensors, 108.6 MiB**
  (the earlier 52/20/68.7 count was an ad-hoc regex that missed records; the extractor is the
  authority). Its layer arrangement and tensor byte lengths differ from the old model
  (block11.layer0.layer is 4,194,320 bytes there against 197,184 in the old one; blocks 10-30
  carry up to five layers each), and its magic is not the one extract.py accepted until 40da205.
  **The port's loader refuses any blockCount but 71, so this is not a weight swap** - adopting
  the new model in dlss5vk means extending extract.py for the second magic, then changing the
  loader and shaders for a different, smaller architecture. The NGX arm already runs it, and
  measured 1.08x end-to-end (27.7 fps steady against the port's 40.5), so the model's own speed
  only pays if it is ported. That is a scope decision, not a run.

* learned: comparing two NGX model presets is now one command (commit c17b5c0):
  `uv run python tools/ngx_preset_compare.py` runs presets 1 and 2 back to back, parses the
  preset/frames/timing lines itself, hashes the four PNGs, diffs the pictures through
  frame_diff.py, and exits 1 with a named reason when the comparison cannot be attributed
  (same preset reached the DLL, different before frames, identical after frames). Use it instead
  of running the pair by hand and hunting through two logs. It runs the pipeline directly, not
  through the queue: the installed unit's policy pins the worker to the port and its sandbox
  hides the Wine prefix.

* learned: the per-frame client copy is NOT the cost it looked like (measured on the sandbox
  2026-10-29, `python /opt/data/tmp/copybench.py` and `pipebench.py`). 29.5MB colour+motion into
  an mmap: **1.59ms** median (18.5GB/s). The 14.7MB motion half alone: 0.58ms. A strided window
  source through `reshape(-1)`: 2.36ms, versus 1.49ms through a 3D view (the reshape copies).
  Writing 29.5MB **down a pipe** to a reader: **24.3ms**. A 24-byte header down a pipe: 0.00ms.
  So shared memory is a 15x win over the pipe and must always be on, but the residual 9.5-16.2ms
  `send` seen on the box is not our code - it is memory-bandwidth contention with whatever else
  is touching the same pages (the worker downloading 14.7MB from the GPU at the same moment), or
  the process being descheduled. Do not spend a run making a 1.6ms copy faster. The earlier
  reading of 13-a's 13.5ms as "the motion field costs 10ms" was wrong: 13-a ran WITHOUT --shm,
  so its send was 29.5MB down a pipe, which benches at 24ms.

* learned: the capture-side colour swap is a real per-frame stage: `img[:, :, [0, 2]] =
  img[:, :, [2, 0]]` costs **6.9ms** at 2560x1440 (`swapbench.py`), and every alternative that
  touches the bytes costs the same - two plane copies 7.1ms, a full gather 6.1ms, a uint32
  byte-rotate 20.5ms. There is no faster CPU reorder; the only cheaper option is not reordering
  at all, i.e. hand the port BGRA and swizzle in the expand shader. That needs a wire flag and a
  port rebuild, so it is a later item, not this one.

* learned: throughput measured from the results branch's own logs (2026-10-28; no new run needed).
  The headline fps on every run is a warm-up artefact. Medians, per frame:

  | run | capture | send | recv | display | steady total | steady fps | headline |
  |---|---|---|---|---|---|---|---|
  | 13-a (30f) | 5.8 | 13.5 | 49.6 | 3.6 | 72.5ms | 13.8 | 4.68 |
  | 27-c (120f) | 27.3 | 9.5 | 20.3 | 12.4 | 69.5ms | 14.4 | 8.45 |
  | 27-g (30f) | - | 14.8 | 40.0 | - | - | - | 4.50 |
  | 27-i (30f) | - | 16.2 | 61.2 | - | - | - | 4.48 |
  | 27-e (3f, --bypass) | 3.0 | 2.7 | 4.3 | 2.8 | 12.8ms | 78.1 | 75.33 |

  13-a's 4026ms frame 0 over 30 frames is the whole reason the mean says 4.68: the median frame is
  72.5ms. The goal was 15 fps and the 120-frame run measures 14.4 steady, so the target is ~4% away,
  not 3x away. The bypass run sets the floor: with the model doing nothing, the loop costs 12.8ms,
  so capture/send/recv/display overhead is ~13ms and everything above that is the worker.

* learned: the worker's own per-frame breakdown, from the port's timestamps (`[worker] serve frame
  N: total (proxy, network+composite, readback, reply)`). Steady state r2026-10-27-g: 37.0-37.9ms
  total - proxy 8.6-10.4, network+composite 13.5-16.2, readback 4.5-7.3, reply 7.9-8.3. r2026-10-27-c:
  41.7-67.2ms - proxy 18.4-24.6, network+composite 14.3-17.5, readback 4.8-19.3, reply 4.2-7.9. So the
  four candidates in the old plan rank as: NGX network+composite ~16ms (the model itself, the largest
  and the least removable), proxy ~9-24ms (varies run to run, worth understanding), readback ~5ms
  steady (58.5ms only on frame 0, first touch), reply ~8ms. There is no encode stage in the loop - the
  bypass run's 12.8ms is capture+send+recv+display only. The client's own `send` (9.5-16.2ms) is a
  full 29.5MB copy per frame into shm and is the biggest client-side cost.

* learned: `recv` under `--send-ahead` does not measure worker compute. r2026-10-27-c's client recv
  median is 20.3ms while the same worker reports 54-67ms per frame - impossible unless the client's
  recv is returning a frame the worker finished earlier out of the queue. Judge worker cost from the
  worker's line and end-to-end cost from the run's elapsed time; do not read `recv` as inference time.

* learned: the fidelity gap split into tone and structure (2026-10-28, offline on the 13-a card's
  pixels; no run needed). Real per-channel shifts measured from the PNGs: port +6.99R/+0.60G/+3.75B,
  NGX -5.82R/-9.04G/-6.44B, so the port brightens where NGX darkens. That is NOT a sign error in
  the composite: the composite is byte-for-byte the demo's (`clamp(proxy + head/4)`, verified
  against nr_composite.comp's fma spelling), and the per-channel means cannot be compared directly
  because a clamp is nonlinear - the mean of the curve is not the curve of the mean. The port's tone
  curve fits as after = 0.899*before + 22.56 (R), 0.938*+9.47 (G), 0.946*+11.45 (B): contrast down
  ~10%, blacks lifted ~23 levels. NGX's goes the other way. Structure agrees: tone-match the port to
  NGX's histogram and MAD falls 14.7606 -> 2.2469 with detail correlation 0.978. NGX's output also
  has ZERO 255-clipping (max 234) where the port's has 11.71% - the fingerprint of a display
  transform. So the port's structure is already close to NGX's and the remaining gap is the demo's
  display path (upgradeToneMap + ACES + sRGB), which docs/frame.md calls "not part of NR" and the
  port omits by design. Absolute pixel parity with NGX is therefore not attainable from an LDR
  fixture. Numbers reproduced with `/opt/data/tmp/pngstat.py`, `/opt/data/tmp/tonecurve2.py` and
  `/opt/data/tmp/structtest.py` (ffmpeg decodes the PNGs; PIL is broken in the venv).

* learned: r2026-10-27-g: head -6.5039..0.5020, overall mean -0.90270, residual mean (head/4) **R +0.0147 G +0.0100 B +0.0109**, logit mean -3.7533, 0 non-finite of 15,073,280. Read the line carefully: the overall mean is negative only because the logit channel is -3.75 and it is averaged in with the RGB channels - the RGB residual is POSITIVE on all three channels. NGX's delta on this same card pulls the mean DOWN (154.4/143.0/143.4 -> 148.6/134.0/137.0), so the head's sign is inverted relative to NGX's: the port brightens where NGX darkens. That is the mechanism behind the +9R/+4G/+6B offset, not an absence of one. Scale still needs reconciling: head/4 x255 is ~+3.8R/+2.6G/+2.8B but the port's measured mean shift is ~+7.0R/+0.6G/+3.7B, so G disagrees in sign and the composite's centred mapping must be doing more than a plain add. Also: g's after.png is byte-identical to 13-a's after.png (sha256 9f13979b168dc3a0), so this run changed no pixels - it is diagnostic only, and the port-vs-NGX delta stands at MAD 14.7606 / PSNR 23.432 dB. Timing: steady state ~37ms worker, median recv 40ms, ~64ms/frame (~15fps); the 4.5fps headline is one 4561ms frame-0 warm-up inflating the mean.

* The container question is closed (2026-10-27, developer): "no idea why we would run in a
  container after all this time." nvidia-container-cli 1.20.1 is installed on the box, so the
  install cost is gone, but `container = false` stands - the unit's sandbox already enforces the
  same bound and a silent software-render fallback would report believable timings. Do not
  reopen this. (Card t_07535efe.)

* The blend (2026-10-12, patch 08e297c8a802): the composite takes a history binding, a
  `blendScale` and a `historyValid`, and the truncation to the half grid became one publication
  point after the blend (`history' = truncate_to_half(neural)`) instead of inside it. With no
  history the expression main.cpp truncates is unchanged, byte for byte, which is why the gate
  cannot see any of it. `blend_scale` is read from the model (block70.layer0.blend_scale) and
  printed at startup rather than written into the source.
* Verified here: `bash experiments/opendlss_port/rebuild.sh /opt/data/tmp/odl-verify3` against a
  pristine clone of 9d08f41 - 15 shaders, 78 PTX kernels, `stamp: ... patch 08e297c8a802`, in
  sync. `uv run pytest tests/ -q` 313 passed / 11 skipped with `GLSLANG` and
  `NS_ODL_NATIVE_BIN` set to the freshly rebuilt binary, so the native-serve tests drove it.
* Two new tests guard the pieces this change could silently break: the shader's push-constant
  list against `kernels.cpp`'s `struct Push` (a field added on one side only compiles, and the
  kernel then reads its neighbour's value), and `check_composite.py`'s own ability to fail - the
  blend line is stripped from a copy of the patch and the checker has to refuse it.
* `rebuild.sh` (2026-10-12, commit 7b9d4dd): one script for apply + build + stamp check,
  defaulting to the staged copy. It exists because the apply and the build were two commands
  and, when only the first ran, nothing failed - the apply script is idempotent - and the run
  used the previous binary. The check asks `build/dlss5vk stamp`, not the build's exit status.
* The policy entry is checked by a test now (`test_the_example_policy_can_rebuild_the_port`):
  the entry has to be in the example, its argv has to name a file that exists in the repo and
  is executable, and the default port directory has to be the staged copy. The silent failure
  this guards is the one that produced `g`.
* The history re-measure (retired here, r2026-10-12-b): exit 0, 7.7s, `in sync` on patch
  c2c4279a9623; per-frame `network+composite` 12.2/12.0ms (frames 29/59) against c's 13.1/13.1ms
  without any history - the feed is free, as designed. A still fixture with the same shape as c.
* Temporal history, step one (commit 4d3b7ec): serve expands the frame it published last into a
  `historyProxy` (`expandRgba8ToProxy`, one dispatch, no host bytes) and `preprocess.comp` samples
  it for lanes 7-9; a reset and a bypass frame drop it, and the reprojection is the identity
  because this path is handed no motion.
* Parity is untouched by construction, not by argument: `main.cpp` passes no history, so its
  features are the first-frame ones it always compared.
* The blend, queued to be measured (retired here, r2026-10-12-d): the rebuild landed - r2026-10-12-c exited 0 in 7.3s and stamped `port 9d08f41 (12 modified) patch 08e297c8a802f2642dadf402dcfd25ae7ae58d70` (15 shader modules, 78 PTX kernels), so the staged binary carries the blend, and d is queued in the shape of b, save flags included.
* Still to read when d lands: the worker-log line `serve: blend scale 0.7397 (block70.layer0.blend_scale)` - a value reported as absent, defaulted to 1.0, means the weight did not come from the model; its per-frame `network+composite` against the 12.2/12.0ms of b (frames 29/59) and the 13.1/13.1ms of c - the blend is one fma and one exp2 inside a dispatch that already exists, so anything past noise refutes the claim that it is free; and its `after.png` against the one of b, `git show origin/results:runs/done/r2026-10-12-b/after.png > /tmp/b-after.png` then `uv run python tools/frame_diff.py`, quoting the mean absolute difference - a large one means the blend is structural rather than a mild temporal filter.

* The blend, measured (r2026-10-12-d, retired here): exit 0, 8.0s, blend scale 0.7397 from block70.layer0.blend_scale - the weight comes from the model, not the 1.0 default; per-frame network+composite 12.7/12.2ms (frames 29/59) against the 12.2/12.0ms of b and the 13.1/13.1ms of c - inside noise, so the blend is free as claimed.
* Its after.png against the one of b: mean abs diff 5.7412 (p99 22.0, PSNR 30.5) - large, so the blend is structural rather than a hairline temporal filter. The recv max 4013.7ms and the send max 5.3ms are both frame 0, the warm-up, not a per-frame cost.
* The restoration question, answered (r2026-10-27-d, retired here): exit 0, 6.5s, `blend scale 0.7397` read from block70.layer0.blend_scale, so the weights are the model's. The frame pair was measured with `tools/jpeg_blockiness.py`, whose calibration is fixed on these very files: the clean 1440p source scores 0.9633 blockiness, its q20 re-encode 1.5634. **d's before 1.5634 -> after 1.5723: blockiness flat, marginally worse. Coherence flat (0.9122 -> 0.9125).** Mean abs diff 4.5 per channel, 64% of pixels moved by more than 2, 22% by more than 8, and luma correlation 0.994 - so the network does change the frame, but as a global tone shift (contrast x0.944, luma mean -0.40), not as deblocking. The 8x8 grid survives untouched. The "dead network" reading was wrong, but so is "it restores compressed input": on this evidence the port is a near-passthrough with a mild tonal transform. It is NOT a deblocker, and no run so far supports claiming restoration.
* Consequence for the plan: if restoration is the goal, it needs a network or a pipeline stage that targets the 8x8 grid, because this one demonstrably does not. Do not queue more clean-input runs to prove restoration - the instrument cannot move on input that has no grid to remove. The next useful run would isolate whether the tone shift comes from the network or from the composite, e.g. a run with the blend bypassed.
* The progress tick failed with "[CRON_FAILURE] git fetch failed because /opt/data/neuralscreen-linux was not recognized as a Git repository" (2026-10-27 17:22). Not the repo, not permissions, not the venv: the tick's own helper script ran its two commands as separate subprocess/shell calls, so the `cd` died with its process and `git fetch` ran in the original cwd. Fed back the exact case here: with the two commands split across processes the fetch returns rc=128 "fatal: not a git repository (or any parent up to mount point /opt)"; it returns rc=0 once the repo is named. Two fixes applied to the job: it now runs with workdir /opt/data/neuralscreen-linux (so a script's subprocesses inherit the repo as cwd), and its prompt tells it to name the repo on every call - `git -C /opt/data/neuralscreen-linux ...`, or `cwd=` on subprocess.run - and never to rely on an earlier `cd`. The general lesson: "one command per call, no chaining" must be paired with "name the path on every command", or the cwd silently resets between processes.

* The port against NGX, measured (r2026-10-13-a, retired here): exit 0, 30 frames, 6.4s (4.68 fps), worker patch `f0c60a1c2224` at port 9d08f41, `blend scale 0.7397` - the same worker and the same weight as d, so the only difference from pass14 is the port. **The control passed: `before.png` is byte-identical to `pass14/before.png` (sha256 82e16d3d073a5cea on both), so both paths were handed the same frame and the comparison is valid.**
* The numbers: `after.png` vs `pass14/after.png` MAD **14.7606** / PSNR **23.432 dB** (max |d| 36). The port's own delta is 6.7205 / 28.800 dB against NGX's 18.4345 / 21.589 dB - the card's quoted figure reproduced exactly, so the instrument is calibrated. **The port moves the frame only 36.5% as far as NGX does.**
* Where it loses: per-channel regression `port_delta = a + s*ngx_delta` gives R s=+0.4265 a=+9.474 R2 0.908, G s=+0.3637 a=+3.885 R2 0.787, B s=+0.2902 a=+5.620 R2 0.733. So the port **adds a uniform positive offset** (~+9R/+4G/+6B levels) and applies only 29-43% of the network's delta; per-pixel delta sign agrees only 67.5%. Saturation: before 12.61% clipped -> port 11.71% -> NGX 0.00%. NGX pulls the mean down (148.6/134.0/137.0 from 154.4/143.0/143.4); the port pushes it up (161.4/143.6/147.1).
* **Reading: this is not a scale factor, it is an offset plus attenuation.** The port's composite/output path adds a brightness term where NGX subtracts a predicted residual, and under-applies the network's change by roughly 2.5x. That is a concrete fidelity bug in the port, and the first hard evidence that "near-passthrough" is not harmless - it brightens and re-clips a frame NGX restores.
* learned: r2026-10-27-e (--bypass) exit 0, 1.5s. before.png and after.png are byte-identical: mean abs diff 0.0, blockiness 1.5634 flat, coherence 0.9122 flat. The composite is neutral without the network; d's 4.5 mean abs diff tone shift is the network's, not the composite's.

* The real motion measurement (r2026-10-27-c): the first HUMAN-run GeForce Now session that reached the pipeline (120 frames, 48.0s, genuine motion, capture split wait 0.1ms read 27.4ms at 2560x1440). Worker per-frame `network+composite` 17.0/16.5ms at frames 29/59 against b's 12.2/12.0ms and d's 12.7/12.2ms — the motion path (reprojection + five-tap) costs ~4.5-4.8ms per frame. Quality on the saved pair: mean abs diff per channel [5.486 6.218 6.536], 97.63% of pixels moved >2 and 62.37% >8; blockiness 0.9707 -> 0.9771 and coherence 0.9482 -> 0.9476, both flat. That is d's near-passthrough / tone shift again, now on real motion data: the network changes the frame globally but does not restore JPEG structure.
* The composite's arithmetic verified against the extended `check_composite.py` on the real-motion run's port build: 4000 random cases agree on both paths; zero-motion five-tap equals the centre tap in 4000 cases; motion five-tap vs the independent Catmull-Rom agrees in 1773 interior cases (worst 1.2e-06, allowed 1e-05); the reprojection stays within 2.00 ulp of the demo's uv route (allowed 4); the on-screen flag agrees. So the tone shift is not a composite-math bug — it is what the network outputs on real motion input.
* learned: r2026-10-27-i, the valid-rectangle re-measure: exit 0, 9.1s. The head mean now walks workWidth x workHeight at stride fullWidth — residual mean (head/4) R +0.0144 G +0.0112 B +0.0110 against g's +0.0147/+0.0100/+0.0109, so the 32 padded rows were NOT what polluted the mean; the fix changed almost nothing. Measured pixel shift on the pair: R +6.9936 G +0.5973 B +3.7503 (MAD 6.7205, PSNR 28.800 dB, 97.2% moved >2, 63.7% >8). Head/4 x255 predicts ~+3.67R/+2.86G/+2.80B: B agrees within ~1 level (2.80 vs 3.75), but R is under-explained by ~3.3 levels (3.67 vs 6.99) and G is over-explained by ~2.3 (2.86 vs 0.60) — so no single scale reconciles the three channels, and "within a level" is not met. The composite's centred mapping still does more than a plain add, and G is the channel to look at, not R. Control: i's before.png and after.png are byte-identical to 13-a's (82e16d3d073a5cea / 9f13979b168dc3a0), so i reproduced the earlier frame exactly — diagnostic only, no new pixels.

* learned: the run summary now quotes the steady-state rate beside the mean (commit dee5cd2).
  `timing_summary` carries `total_median`/`steady_fps` (median of the per-frame totals, not the sum
  of per-stage medians) and the CLI prints `X fps headline, Y fps steady` on the frames line plus
  `mean ... ms/frame, Z fps; median ... ms/frame, W fps steady` on the timing line. The new unit
  test reproduces 13-a's shape: one 4026ms frame 0 over 30 frames leaves the mean at 4.68 fps while
  the median 72.5ms is 13.8 fps. Full suite on this box: 9 pre-existing import failures
  (`libGL.so.1` and SDL2 absent) in capture/dependency/tool tests; the 63 timing and pipeline tests
  pass. The gate needs those system libs installed (or a run on the GPU box) before the whole suite
  can be called green here.

* learned: the readback-gate fix is verified (2026-10-29 d/e/f). b and c ran patch 819bea6f149e;
  d rebuilt the staged port to patch 4b934233b924 (different sha, so the hoist is in the binary).
  e, the 30-frame pixel run, exited 0: 30 done, 0 skipped, 19.83 fps steady, no "Bad address".
  f, the 120-frame confirmation, exited 0: 40.48 fps steady against b's 34.7 - the steady rate
  survives the fix and even improves. Headline 16.59 fps is still the frame-0 PTX warm-up skewing
  the mean; quote the steady number. The top plan item is retired.

* learned: the shm frame is copied once and both copies share one submit (2026-10-30, commit
  284b11d, patch `9e90de0d48d0`). `serve.cpp` no longer memcpys a mapped frame into `colour` (it
  only does when a bypass reply wants the client's own pixels back); `Context::uploadAll` fans the
  colour and motion jobs into ONE staging pass, ONE command buffer and ONE wait, and reports the
  two halves, so the worker line is now `proxy X [copy Y, submit Z]`. `colour`'s pipe path and the
  old `upload` are unchanged; >staging-window jobs fall back to the old per-buffer path. Verified
  here: the patch applies to a pristine 9d08f41 and `/opt/data/tmp/odl-verify4` rebuilds in sync
  (17 files, 78 PTX); `pytest tests/` 327 pass, 32 skip, and the 9 failures are the same libGL/SDL2
  import errors this box always has. NOT verified: the GPU path (no device here) and the shaders -
  glslang is not installed in this container, so the build reused the existing SPIR-V; no shader
  was touched. Two things for the next tick: `tests/test_native_serve_shm.py` now fails one case
  with `NS_ODL_NATIVE_BIN` set because it asserts inline pixels for a frame sent with
  `want_pixels=False` - that expectation predates c66c7e8 (2026-10-29) and is unrelated to this
  change, but it means "pytest green with the native binary" is not a claim anyone can make yet;
  and the box must rebuild the port before the measuring run, or it measures 7b827810f679 again.

* learned: the port's block-count guard is relaxed (nr_graph.h/.cpp): `kBlockCount` became a
  member `blockCount_`, set from the model, so a non-71 model loads beside the 71-block parity
  reference; the big model's path is untouched. The suite still has the 9 pre-existing libGL/SDL2
  import failures; 320 tests pass.

* learned: `r2026-11-02-bc` answers the pipelining question, and the answer is no (2026-11-02 tick).
  Exit 0, 120/0, 1440p with pixels, same worker patch as bb (`0aabc30ec374` at port 9d08f41) and a
  client tree that differs from bb's c44718c only by docs commits - so `--send-ahead 2` is the only
  variable. Steady median **44.7 ms / 22.4 fps** against bb's serial **39.7 ms / 25.2 fps**: 5 ms
  *worse*, not better. The mechanism is in the split, not the total - `send` median 5.2 -> **35.1 ms**
  (min 10.4) while `recv` median 29.4 -> **0.0 ms**, and the sum is unchanged (bb 34.6; bc 35.1). The
  wait did not go away, it moved into the send. A pipe with one reader cannot hold two frames in
  flight: writing frame N+1 blocks until the worker reads it, and the worker only reads after it
  finishes N - which is what `loop.py`'s own docstring already said ("pipelining would need a second
  frame slot"). The worker's own clock also reads higher under it (frames 29/59/89/119: 33.9/36.2/
  31.9/28.8 ms against bb's 25.9/25.3/29.1/24.8), 26 -> ~33 ms; whether that is two-in-flight memory
  traffic or noise is not settled. Two side readings: bc's send max 4411.9 ms lands at frame 1, which
  is exactly where a send-ahead pipeline puts the worker's JIT warm-up (the second send blocks while
  the worker warms), so the report's "a one-off at frame 1 - not the warm-up, so worth looking at" is
  wrong - the heuristic at `minimal/__main__.py:312-316` exempts frame 0 by index only; and
  **bc's `bc-1440p.png` is byte-identical to bb's (`4dc4d07bec92f58134ec01e8221e25e049557c4f`), so
  send-ahead moves no pixel** - the flag is a timing knob only, as claimed. Verdict: pipelining on the
  pipe path is a dead lever at 1440p; the serial loop stands and the only place the client can
  overlap a computing worker is shared memory, which is `r2026-11-02-bd`.

* learned: `r2026-11-02-bd` answers the transport question, and the answer is shared memory
  (2026-11-02 tick). Exit 0, 120/0, 1440p with pixels, `--shm --send-ahead 2`, worker patch
  `0aabc30ec374` at port 9d08f41. Steady median **26.5 ms / 37.7 fps**, against bb's pipe serial
  39.7 ms / 25.2 fps and bc's pipe+send-ahead 44.7 ms / 22.4 fps. The split shows why: send median
  **2.3 ms** (min 1.6, max 5.7 at frame 0) and recv median **16.8 ms** (max 4091.6 at frame 0),
  against bc's send 35.1 / recv 0.0. The send does not block on shm, and the client's steady frame
  sits *below* the worker's own per-frame time (frames 29/59/89/119 read 28.4/29.3/28.4/24.2 ms), so
  the second frame really does overlap - bc's serialisation was the pipe, not the worker's loop.
  bd changes two things at once (shm and send-ahead 2), so how much of the ~13 ms gain is transport
  and how much is concurrency is still open; `be` separates them. Also fixed the mislabel bc
  exposed: `spread_line` now treats a peak as the warm-up when its frame precedes the worker's
  first reply (`at <= send_ahead - 1`) instead of only at index 0, so a send-ahead run's 4.4s block
  at frame 1 is no longer called a stall. Suite 363 pass / 32 skip / 9 fail, the same libGL/SDL2
  import errors this box always has.

* learned: `r2026-11-02-be` is queued (2026-11-02 tick) - the shm-serial 1440p-with-pixels run,
  bd's shape (`--shm`) minus `--send-ahead 2` (`runs/queue/r2026-11-02-be.json`, artifact
  `be-1440p.png`). bd changed two variables at once (shared memory and the second frame in
  flight), so be changes one and separates transport from concurrency; nothing is measured yet.
  The next tick reads be's send/recv split against bd's 26.5 ms (send 2.3 / recv 16.8) and bb's
  39.7 ms - a steady median near 26 ms means transport alone is the win, near 40 ms means the
  overlap is. be's after.png should be byte-identical to bb's and bc's
  (sha 4dc4d07bec92f58134ec01e8221e25e049557c4f) - the flag is a timing knob only. After be the
  plan's last enumerated run is spent, and the remaining lever (the worker's own readback + reply
  + neural pass) waits on the reply-format product decision in "Ask first", so the pipeline pauses
  there rather than repeating known numbers.

* learned: `r2026-11-02-be` closes the transport-vs-concurrency question, and the answer is the
  transport (2026-11-02 tick). Exit 0, 120/0, 1440p with pixels, `--shm` serial (bd's shape minus
  `--send-ahead 2`), worker patch `0aabc30ec374` at port 9d08f41, gate released at WARN with no
  wait; `gpu_before` and `gpu_after` both WARN (resident, not contending). Steady median **26.4 ms
  / 37.9 fps** against bd's shared-memory-plus-overlap **26.5 ms / 37.7 fps** - identical to 0.1 ms
  - so the second frame in flight buys nothing once the frame is in shared memory, and the whole
  ~13 ms win over bb's pipe serial 39.7 ms is the transport. The split says it twice: be's send
  median **1.2 ms** (min 1.1, max 5.4 at frame 0) and recv median **20.4 ms** (max 3952.5 at frame
  0) against bb's send 5.4 / recv 29.4. Both ends get cheaper - the client's send stops blocking
  (~4 ms), and the worker's own frame drops from bb's 25.9/25.3/29.1/24.8 ms at frames 29/59/89/119
  to 20.2/18.1/18.1/19.4 (`network+composite` 14.4 -> 12.2, `reply` 4.8 -> 1.7) - because shared
  memory removes the worker's blocking 14.7 MB pixel write as well as the client's frame write.
  So `--send-ahead` is only ever a liability here: free where frames already overlap (bd 26.5 vs be
  26.4, inside noise) and actively harmful where they cannot (bc 44.7 vs bb 39.7, the pipe read
  serialising). be's `be-1440p.png` IS byte-identical to bb's and bc's (sha256
  `28292742c88b8e016245b5f00cadc1748b5e93...`), so on the serial path the wire moves no pixel -
  but bd's saved frame is not (mean abs diff 0.41 levels/channel, max 13), which is the loose end
  now first in section 1 and what `r2026-11-02-bf` is for.

* learned: `r2026-11-02-bf` is queued (2026-11-02 tick) - the determinism repeat in bd's exact shape
  (`--shm --send-ahead 2`, artifact `bf-1440p.png`, `runs/queue/r2026-11-02-bf.json`). Nothing
  measured yet, and there is no timing to read: it exists to arbitrate bd's non-identical frame
  (mean abs diff 0.41 levels/channel, max 13, 37% of bytes differ) against be's byte-identical one
  (`28292742c88b...`). `bf == bd` means shared memory plus the second frame in flight
  deterministically changes the output and every "moves no pixel" claim needs that caveat; `bf == be`
  means bd was a one-off and no image diff across runs can be quoted. The next tick reads
  `bf-1440p.png` against bd's and be's. With bf queued the last enumerated run is spent and
  section 1 has nothing left to queue - the next build waits on the reply-format product call in
  "Ask first", so the pipeline pauses there rather than repeating known numbers.

* learned: `r2026-11-02-bf` settles the determinism question, and bd was not a one-off (2026-11-02
  tick). Exit 0, 120/0, 1440p with pixels, bd's exact shape (`--shm --send-ahead 2`), worker patch
  `0aabc30ec374` at port 9d08f41. `bf-1440p.png` is **byte-identical to bd's** (both sha256
  `1694ccd3a5061be525512aab233df38d93bd3351803ddcc56c89ca6e0faa874f`, 2,818,146 bytes) and not to
  be's (`28292742c88b...`), so shared memory *plus* the second frame in flight reproducibly changes
  the saved frame - the diff is real, not a one-off, and "shared memory + send-ahead 2 moves no
  pixel" (bd's own note) is false as written. The safe claim is now: on the serial shm path
  (`be == bb == bc`) the wire moves no pixel; with `--send-ahead 2` it does, deterministically. So
  `--send-ahead` is not purely a timing knob - it is free where frames already overlap (bd 26.5 vs
  be 26.4 ms) but it changes the output, which matters for any pixel-identity gate. Cause still
  unattributed (the worker's temporal history under overlap, or the save path); the read was
  pixels-only, so no timing was re-measured. Nothing queued this tick: the last enumerated run is
  spent and the only remaining lever, the worker's pixel channel, waits on the reply-format product
  call in "Ask first".

* learned: `r2026-11-02-bh` completes the shm table, and the transport finding holds with no
  reply crossing (2026-11-02 tick). Exit 0, 120/0, 1440p **no pixels**, `--shm`, worker patch
  `0aabc30ec374` at port 9d08f41, same 120-frame shape as ax/ay, no `--save-after` so no byte
  comes back - that is the point. Steady median **18.5 ms / 54.1 fps** (the 50.4 ms / 19.9 fps
  headline is the 3787.1 ms frame-0 recv), against ax 25.8 / ay 26.4 on the pipe: **7.5 ms off**,
  so the shm win is not "no reply crosses", it is the transport. Split: capture 2.6, send 1.4
  (min 1.1, max 5.1 at frame 0), recv 14.7 (min 14.2, max 3787.1 at frame 0), display 0.0; worker
  14.8 / 14.8 / 14.3 / 14.5 ms at frames 29/59/89/119 = network+composite 12.1 + proxy 2.5 +
  readback 0 + reply 0. Against `be` (1440p, pixels, shm, 26.4 ms) the pixel channel is **7.9 ms**
  at 1440p under shm, not the 13.6 ms the bb-vs-ax pipe pair showed - so the pipe's own 14.7 MB
  reply read was ~6 ms of that, and the 2.3 + 1.7 ms the worker logs for readback+reply is not the
  whole channel (the rest is the client's shm read). 18.5 ms is 1.8 ms over the 16.7 ms 60 fps
  budget, so even a pixel-free 1440p frame does not clear 60 fps and the shippable floor is
  26.4 ms with pixels; the pixel channel (7.9) and the neural pass (12.7) are the only levers left,
  both waiting on the reply-format call. bh landed between the two branches the request named (14
  and 22-26 ms) and closer to neither, so quote 18.5, not an interpolation. Nothing queued this
  tick: no remaining timing shape adds a number, and the 1080p shm no-pixel control is off-target
  with 1440p fixed. The `--shm`-as-default question is now under "Ask first".

* learned: `r2026-11-03-live-1440p` ran the real product path and the input leg is NOT the
  bottleneck the plan feared (2026-11-03 tick). Exit 0, 120/0, portal capture of a live window at
  2560x1440, `--shm`, pixels saved; worker patch `0aabc30ec374` at port 9d08f41, in sync. Steady
  median **46.6 ms / 21.5 fps** (the 87.8 ms / 11.4 fps headline is the frame-0 warm-up: recv max
  4664.3 ms at frame 0). The capture split reads **read 13.1 ms** against the 19 ms "stocked pipe"
  reference - under it, so the compositor was not dribbling and the predicted ~45 ms pre-worker
  frame did not materialise. Client split: capture 13.4, send 2.6, recv 66.9, display 4.9 mean;
  worker steady 21.2/24.7/24.5/22.4 ms at frames 29/59/89/119 (proxy 3.6-4.5, network+composite
  ~13.2, readback 2.9-5.5, reply 1.1-2.0). So the live path lands within ~4 ms of the synthetic
  pixel runs' worker cost; the 46.6 ms frame is dominated by the ~40 ms recv+handoff, not by a
  slow input leg. Capture CPU 39% of one core (4.19 s over 10.82 s). gpu_before/after both WARN
  (resident, not contending), idle_waited_s 0.0. The "app case is unreal" hypothesis is refuted;
  the lever remains the worker's own frame, as recorded above.

* learned: the 2026-11-09 ecosystem survey found **nothing to re-pull and one confirmation** - the
  port's upstream is static, the model version the plan worried about has not moved, and the one
  new thing is third-party evidence for a lever already extracted (2026-11-09, first run of the
  `dlss5-ecosystem-survey` job; web search plus the GitHub REST API only, nothing built or run on
  this box). **Upstream**: the port is a port of `maanHimself/OpenDLSS-NR` (MIT; cited at
  `experiments/opendlss_port/README.md:67`), whose `pushed_at` is still **2026-09-21T16:16Z** - it
  has published no commit since the day it appeared (1023 stars, 89 forks), so there is nothing new
  to port and no divergence to reconcile. **Model version**: no `nvngx_dlssnr.dll` newer than
  **310.9.16** is public; 310.9.16 (pulled from the NBA 2K27 update, mid-October 2026) is still the
  newest NR DLL, the NVIDIA DLSS SDK releases page tops out at 310.7.0 and TechPowerUp's SR/FG DLLs
  at 310.9.1. **The 310.9.16 small network is NVIDIA's own faster model, and lever 3's payoff is now
  third-party**: `docs/small-network-layout.md`'s 31-block shape is that model, and NVIDIA bills it
  ~24% smaller (~118M params) and ~20% less VRAM at 4K with "up to 2x" fewer neural-workload
  milliseconds - figures independent reads agree with in direction. wccftech's NBA 2K27 test reads
  310.8.2 **8.8 ms / 108 fps** -> 310.9.16 **5.4 ms / 150 fps** on an RTX 4080 SUPER at 4K path
  tracing, and Borderless Gaming's SteamDB note reads **36-40% lower GPU time** at 960x960 on an RTX
  3090 and an Intel Arc B580 under DX12. So the small-network lever is not an NVIDIA-only claim; the
  artifact is already extracted to `/opt/neuralscreen/model-small` and the blocker stays the one the
  plan names - `kBlockCount` compile-time and `nr_graph.cpp`'s hardcoded layout. **Foveated mods
  (lever 4) are now two public projects, both Windows-only as code**: `maximedgoulet/FoveatedDLSS5`
  (MIT, a fork of the RenoDX-DLSS5 add-on) adds **dual foveation** - a centre zone at full NR
  resolution, a contour at reduced resolution, and an edge where NR is off entirely, per axis
  centre+contour+edge = 100%, default 50/25/25, with presets that take the NR pixel count to 43%
  (2.3x) default, 26% (3.8x) racing and 18% (5.5x) aggressive on 32:9; its own measured pairs are
  **49 -> 81 fps** in The Witcher 3 and **15 -> 25 fps** in Forza Horizon at 7680x2160 with two
  stacked NR passes; and `ClarkCheekyKent/CheekyFoveatedDLSS` (GPL-3.0, 206 stars). Neither is
  Linux/Vulkan code - both are ReShade/RenoDX hooks into a game's command stream - but
  FoveatedDLSS5 is the concrete answer lever 4 has been waiting on ("how do the foveated DLSS5 mods
  do this": a zone mask over the pass's work area, a downscaled contour, an NR-off edge, and an
  overlay that previews the saving before a frame time is spent). **Reduced-resolution-pass
  precedents (levers 1/3) exist and are switchable**: `3zwr1/AMD-NR---OptiScaler` (GPL-3.0, 885
  stars) ships an lmxxf runtime with a **"Fast mode"** that runs the network one size tier lower
  (1080->900, 720->576) for **~29% less network time at 1080p** with softer fine detail, an "NR
  resolution" control to 200%, **"Model interleave"** (network runs every second frame, the edit
  carried by motion vectors) and a "Full network" toggle that runs all 71 blocks instead of skipping
  42, 43 and 46 (+0.5 ms) - public designs for exactly the settings-shaped quality trades the plan
  allows. **Async NR (lever 2) is a live technique**: `RedDukeDev/dlss5-nr-amd-custom` (runtime and
  kernels MIT, OptiScaler fork GPL-3.0, on a ZLUDA fork) runs the network **asynchronously** instead
  of waiting on it - its README reads RDNA3 at ~20 fps / 1440p when it waits and "almost no
  performance loss" with async mode on. It is an AMD/HIP Windows DLL proxy, not portable, but the
  idea (never block the present on the network) maps onto the worker's synchronous readback.
  **Licences that block reuse**: `bmitch87/DLSS5VKLayer` (the Linux Vulkan layer that forwards
  presented frames to a Windows NGX helper under Wine/Proton) is **AGPL-3.0** and drives NGX - the
  path the port exists to avoid (the repo already cites its issue 18 at `docs/M0-FINDINGS.md:2140`);
  CheekyFoveatedDLSS and AMD-NR's OptiScaler half are GPL-3.0; dlss5-nr-amd-custom's top level is
  NOASSERTION (its folders are MIT). Told-no-lever, one line each: `NIGos/dlss5-bridge` (MIT, 320
  stars) drives NR in DX11/Vulkan games and synthesises motion with NVIDIA Optical Flow where a game
  has none; `faisalkindi/DLSS5oneclick` (MIT, 1295 stars) installs the leaked build in one click;
  `Bandukids/DLSS-Runtimes` on Hugging Face hosts `nvngx_dlssnr.dll` 310.8.0.0 (~158 MB) as a weight
  source; `quarkslab/nvidia-ngx-wrapper` (2021, no licence, unmaintained) runs NGX Image Super
  Resolution on Linux, not NR. Portable spatial upscalers exist (FSR1's EASU/RCAS, NIS and Anime4K
  are all MIT and all Vulkan-compute) but touch no lever as-is - the present's SDL stretch is
  already free, so they would only be a switchable quality improvement if the 1080p present reads
  soft on a 1440p panel. **Nothing here is directly linkable** (every mod is a Windows game-hook DLL
  or copyleft) so no code was taken; the survey recorded precedent and one confirmation. **No run
  queued**: every idea above becomes a measurement only after a port change, and the queue's open
  item is the FFN sweep's 1080p repeat, which this tick does not disturb.

* learned: the 2026-11-16 ecosystem survey adds **two independent sources that speak directly to
  lever 3's blocker**, plus one line each for the rest (2026-11-16 tick, second run of the
  `dlss5-ecosystem-survey` job; web search plus the GitHub REST API only, nothing built or run on
  this box). **`iamwavecut/MLX-DLSS` (Apache-2.0, 135 stars, pushed 2026-10-17) recovers the small
  network's graph and loads it.** Its `python/mlxdlss/topology.py` states the family is built from
  **five stage depths**, one per encoder width (32/64/128/256 channels) plus the 512-channel split
  stage, mirrored by the decoder around eight global blocks: HT is depths `(4,4,6,8,8)` = 71 blocks
  = preset 1, and the small network is depths `(2,2,2,2,2)` = **31 blocks = preset 2**, the 310.9.16
  shipping default `hnet-crazy-cuckoo-small-fp8`. Its `docs/recovery-notes.md` is explicit that
  "both use the same kernel families, widths, head counts and layer packing, so one decoder and one
  package architecture serve both", with the window-origin phase fixed by position: `i & 3` for the
  i-th encoder block, `(depth + j) & 3` for the j-th decoder block of the mirrored stage, and phase
  1 for the post block. That is exactly what `nr_graph.cpp`'s hardcoded layout and the compile-time
  `kBlockCount` have to become: depths read from the weight shapes, block count derived, not
  written. The licence is permissive (Apache-2.0, MIT-compatible), so the file is a clean reference,
  and the repo's own `docs/small-network-layout.md` 31-block shape and the extracted
  `/opt/neuralscreen/model-small` are the same artifact. **`uzbekunknown/dlss-nr-on-intel`
  (Apache-2.0, 94 stars, pushed 2026-11-12) is a second Linux/Vulkan implementation of the same
  network and hits the same wall.** It recovers the network (71 blocks, 145,755,123 params; the
  310.9.16 preset B at "30 blocks, 113,893,343 B, 77 packed tensors") but its own WEIGHTS.md reads
  "the unpacker's block contracts are HT's, so this one is extracted and recorded but **cannot be
  loaded**" - an independent project with a different codebase arrives at the same structural
  blocker, which says lever 3 is a real port change and not a local oversight. Its SETTINGS.md
  measures network B against A on the same frames (~1.8x: Arc 140V A 51-52 ms vs B 27 ms at
  1920x1080 scale 0.4; 279-284 vs 156 at scale 1.0), corroborating the ~2x claim, and its "render
  scale" dial is lever 1 made a setting (1920x1080, network A: scale 1.0 279-284 ms vs 0.4 51-52
  ms, ~5.5x). Its ARCHITECTURE.md also cross-checks the port's contract (16-channel input, 4-channel
  residual head, the extent-alignment rule) against MLX-DLSS - 649 tensors, 0 mismatches - and
  records `DLSSNR.MaskBlendMode` 1/2/3 as new in 310.9.16. **Nothing moved on upstream or the
  model**: `maanHimself/OpenDLSS-NR` is still static at 2026-09-21T16:16Z; `WEIGHTS_HT` is
  byte-identical between 310.8 and 310.9.16 (same resource sha256), so 310.9.16 remains the newest
  NR DLL and no newer model exists. Forks `aloshdenny/open-dlss`, `rrui05/open-dlss` and
  `pantsoftime/dlss5-linux` (a Proton NGX route-picker) touch no lever. **Nothing is directly
  linkable as code**: MLX-DLSS is Apple/PyTorch, the Intel project is Mesa/XMX kernels - both
  describe the network, neither is a drop-in for this port's NVIDIA Vulkan. **No run queued**:
  every item above becomes a measurement only after a port change (depths-from-shapes), and the
  queue's open item is the window repeat under a fresh id, which this tick does not disturb.

* learned: the 2026-11-23 ecosystem survey **corrects one line of the 11-16 entry and adds one
  usable instrument** (third run of the `dlss5-ecosystem-survey` job; web search plus the GitHub
  REST API only, nothing built or run on this box). **Correction - lever 3 is not stuck in the
  field.** `Uzbekunknown/dlss-nr-on-intel` (Apache-2.0, 99 stars, pushed 2026-11-22T08:23Z, ~20
  commits since 11-16) has been **running preset B on Linux since 2026-10-17** on branch `newnr`,
  `NR_PRESET=B`; its `notes/HANDOFF.md` states B is "A's graph with every stage at depth 2, 31
  blocks against 71", read out of `.text` with REA and run at **0.54-0.58 of A's time** on CPU and
  device, 0.5-0.8 of A's round trip. The "cannot be loaded" line the 11-16 survey quoted is its
  `docs/WEIGHTS.md`, which is stale and contradicts its own handoff - so the second independent
  implementation does **not** hit the wall the 11-16 entry reported; it derived the layout and
  landed B. That leaves MLX-DLSS's five-stage-depth description and this repo's working B as the
  two references for `kBlockCount`/`nr_graph.cpp` becoming depths-from-shapes, and removes "the
  blocker is structural for everyone" as a reason to defer. **New instrument for lever 2's ~5 ms
  gap**: its phase74 commit (2026-11-21) runs **NVIDIA's own `nvngx_dlssnr.dll` under Wine on Linux
  without a game** - the snippet in the NGX core's place, caller's name spoofed, a `VkDevice` with
  `VK_NVX_binary_import`, the parameter block in MSVC's layout (resources through slot 8, ints 11
  and 12, floats 14), NvAPI through DXVK/dxvk-nvapi - presets 1 and 2, and 310.8's A and 310.9.16's
  A giving the same bytes. Its own A against the vendor's over eight frames: **0.989-0.997
  correlation of the change, residual 6-13 % of it, 43.6-49.6 dB**. That is a same-machine,
  same-frame vendor oracle on this port's own platform: the way to measure the 12.0 vs 7.1 ms gap
  without the portal, and to score the port's output against NGX per frame instead of by eye. It
  loads the vendor DLL, so it is a measurement harness only, never a runtime path. **Nothing else
  moved**: `maanHimself/OpenDLSS-NR` still static at 2026-09-21T16:16Z (1051 stars); no
  `nvngx_dlssnr.dll` newer than **310.9.16** (RankFTW/rhi-repo's newest NR release is still the
  310.9.16 tag, 2026-11-16); `maximedgoulet/FoveatedDLSS5` still at its 2026-11-08 commit and
  `ClarkCheekyKent/CheekyFoveatedDLSS` at 2026-11-07; `rrui05/open-dlss`'s 11-16 commit is a
  showcase video, and `mochizuki0323/DLSSNR-AMD` is now **404** (its 310.9.16 NGX-verification note
  is gone from GitHub). **No run queued**: the B and vendor-oracle items both need port work first,
  and the queue's open item is the shm publish-work pair, which this tick does not disturb.

* learned: the 2026-11-30 ecosystem survey **explains last week's 404, adds one fresh
  third-party number for lever 3, and confirms nothing else moved** (fourth run of the
  `dlss5-ecosystem-survey` job; GitHub REST API plus web search only, nothing built or run on this
  box). **Nothing is newer than 310.9.16**: `RankFTW/rhi-repo`'s NR release is still
  `dlssnr-310.9.16-nvidia` (2026-11-16) under a newer enabler (`DLSS-Enabler-4.10.0.27`, 11-25);
  `maanHimself/OpenDLSS-NR` is still static at 2026-09-21T16:16Z (1071 stars); no
  `nvngx_dlssnr.dll` past 310.9.16 is public. **The largest independent DLSS-NR project, missed by
  every earlier survey: `danielblnc/DLSS-NR-on-AMD` ("NeuralHub", NOASSERTION, 3654 stars, Alpha
  0.9.0, 2026-11-18)** - its release adds the **CC model** (the 310.9.16 small network, this repo's
  `/opt/neuralscreen/model-small`) which its author measures at **40-80% faster than HT**, with
  "Fast mode" NR a further 19-23% faster; it requires 310.9.16+. So the third-party number for
  lever 3 is now *higher* than the ~2x / ~50%-time the plan carried, from the biggest non-NVIDIA
  implementation, and selecting CC is how every other project gets it - the port's blocker
  (`kBlockCount` compile-time, `nr_graph.cpp`'s hardcoded layout) is unchanged. Licence blocks
  reuse: NeuralHub's top level is NOASSERTION and its installer bundles AMD FSR SDK and NVIDIA
  binaries. **The 11-23 "404" is not a deletion**: `mochizuki0323/DLSSNR-AMD` moved to **GitLab**
  (`gitlab.com/mochizuki0323/DLSSNR-AMD`), and its GitHub fork `mauri870/DLSSNR-RDNA3` (MIT) is a
  **Linux/Vulkan port of the same network for RDNA3** ("4K in 59 ms on a 7900 XTX") with an
  int4-mixed quantized variant - a kernel-structure reference for levers 2/3, AMD/Mesa so not a
  drop-in. Adjacent, licence-clean, leverless: `mauri870/dlssnr-pytorch` (MIT, PyTorch reference,
  45-49 dB vs NVIDIA, per-layer exact-match rates 97-100%). Copyleft, one line:
  `phly95/DLSS-Vulkan-Linux` (GPL-3.0) Vulkan-reimplements NeuralHub's SR/RR pipeline on
  Linux/Proton and bundles an MIT NR reference port - not linkable. **Moved, no lever**:
  `iamwavecut/MLX-DLSS` (11-23: MLX 0.33, M5/M6 Neural Accelerator paths, a CI fix - Apple-only);
  `Uzbekunknown/dlss-nr-on-intel` (through 11-27: its small-network preset-B work and the
  vendor-oracle harness are now on `master` as well as `newnr`); `maximedgoulet/FoveatedDLSS5` (new
  `feat/look-rim` branch 11-23 - silhouette rim mask "acts at any strength", still a ReShade/RenoDX
  Windows hook, lever 4, not linkable). **No run queued**: every item needs port work first, and the
  queue's open item is the shm publish-work pair, which this tick does not disturb.

* learned: the 2026-12-07 ecosystem survey **corrects last week's read of DLSSNR-AMD and names the model
  the port is not running** (fifth run of the `dlss5-ecosystem-survey` job; GitHub/GitLab REST plus web
  search; nothing built or run on this box). **Nothing is newer than 310.9.16**: OpenDLSS-NR is still
  static at 2026-09-21T16:16Z (1086 stars), no `nvngx_dlssnr.dll` past 310.9.16 is public, and the
  newest NR release anywhere is DLSSNR-AMD v0.1.1-alpha-hotfix (2026-12-07 07:47 UTC, hours ago: HDR
  R9G9B9E5 reads, NR-at-Present in Streamline D3D12 games, RDNA3 persistent Swin by default).
  **What changed is the record on the biggest Linux implementation.** Last survey called
  `mochizuki0323/DLSSNR-AMD` NOASSERTION and summed it up as "AMD/Mesa so not a drop-in"; it was read
  off the dead GitHub mirror. Canonical is GitLab, and it is **MIT** (LICENSE present since
  2026-09-25) with the full source: the network is GLSL compute under `linux/shaders/rdna4/`
  (`attn`, `fswin`, `ffwd3`, `vit_attn`, `decoder_upsample`, `gemm1x1`, `repack_tokens`), the host is
  C++, and the per-model layout is generated data, not code -
  `linux/src/core/nr_native_plan_data_cc_small_fp8.hpp` is "the layer table of CC_SMALL_FP8 (76
  layers: shapes, types, kernels), generated once from the frame plan ... Structure only - no
  weights", one record per layer with its shape, kind and kernel name. `THIRD_PARTY.md`: OptiScaler
  host GPL-3.0 (shipped unmodified, the NR plugin is separate), FSR1 and RenoDX MIT, NVIDIA weights
  never in the repo (extracted from the user's own DLL, exactly as this port does it).
  **Model identity, which the plan had only half:** 310.9.16 carries two networks and NVIDIA's
  **default is the small one**. Their extractor sizes match ours exactly - CC_SILVER_AARDWOLD, 599
  entries / 140.9 MiB, against this repo's large model 140.84 MiB, whose largest resource is
  byte-identical to 310.8.0; CC_SMALL_FP8, 255 entries / 108.6 MiB, against model-small's 108.61 MiB /
  31 blocks / 77 tensors. So `/opt/neuralscreen/model` is the 310.8.0 network and `model-small` is what
  current NVIDIA ships by default - the port is a model generation behind the default, and lever 3 is
  not a quality trade against current NVIDIA output.
  **Network-only GPU time on an RX 9070 XT (Linux, measured in game):** CC_SILVER_AARDWOLD 5.60 / 9.70 /
  21.89 ms at 1080p / 1440p / 4K; CC_SMALL_FP8 3.27 / 5.53 / 12.67 ms. That is **1.71x at 1080p and
  1.75x at 1440p**, from a project with no NVIDIA hardware in the loop, close to the 1.78x the plan
  carries as a claim, and consistent with the port's own 1080p expectation (3.438 ms small against
  6.296-6.522 large, 1.86x). Carry it as network-only: this repo's NGX end-to-end read of the same
  model was **1.08x** (27.7 fps against the port's 40.5), so the ratio only pays once the model is
  ported. **Lever 2 has a peer number:** their Vulkan implementation of the large network is **9.70 ms
  at 1440p**, between our port's 11.8-12.4 and NGX's 7.1. A second independent Vulkan implementation of
  this exact chain lands closer to NGX than to us, which says the ~5 ms is implementation and not
  Vulkan - their time goes to one sequential chain of about 150 layers, fused QKV/projection GEMMs,
  persistent Swin blocks and a whole-fragment FP16 epilogue (no LDS round trip,
  `linux/shaders/rdna4/include/coopmm.glsl`).
  **A lever the plan does not have: fitted-approximation networks.** Their `CC_SMALL_FP8_OPTIMIZED`
  replaces the Swin MLP activation with ReLU and some decoder window-attention with a fixed per-layer
  attention table (V and output projections merged), with the changed weights **fitted to the original
  model's outputs** and shipped as XOR differences, so the repo holds no NVIDIA weights. 1440p:
  5.53 -> 4.84 (Quality, 12%) / 4.47 (Performance) / 4.31 ms (Ultra, int4 ViT), switchable in game.
  That is 12-22% off the small network for an approximation with a quality claim, unmeasured on our
  side - a safer shape than foveation because it is one switch, but the fitting is per-network work,
  not a runtime flag.
  **Frame reuse** (network on every other frame, the gap rebuilt along the game's motion vectors, split
  so every frame costs the same, opt-in) shipped in 0.1.0 with ghosting and **two frames of added
  latency**, and `maximedgoulet/FoveatedDLSS5` canned its own half-rate NR after a Forza test ("quality
  first"). One project ships half-rate, the other dropped it on quality; for a stream that already runs
  ~33 ms a frame the latency alone rules it out here.
  **Moved, no lever:** `Uzbekunknown/dlss-nr-on-intel` v0.0.8 (2026-12-03, Apache-2.0) - Intel-only
  Windows, 11% at a small frame and 24% at 1080p from fewer passes for window blocks and feed-forwards,
  and its vendor oracle correlates 0.989-0.997 against NGX on an RTX 5060 Ti;
  `TheAutomatic/dlss-5-amd-project` v2.3.0-alpha1 (2026-12-05, NOASSERTION, RedOtter bundle, its OpenRR
  presets 8.24-9.24 ms at 4K AMD); `FoveatedDLSS5` untouched since 11-23 (`feat/look-rim`, lever 4,
  ReShade hook, not linkable). Spatial upscalers: nothing new that matters - FSR1 is MIT and already
  sits inside their pipeline as the Classic enlargement, and NIS remains an MIT compute shader nobody
  has shipped as a Vulkan dispatch here.
  **Recorded: this entry only, no queue entry.** The measurement this finding implies is already queued
  and unread - `r2026-12-04d-profile-small-1080p`, the repeat of the derived 31-block graph on the card,
  whose expected 3.4-3.5 ms is now corroborated from outside (3.27 ms for CC_SMALL_FP8 at 1080p on
  RDNA4). Two things to take from this survey when the port work is picked up: the 76-record small-model
  layer table as a third independent check on the schedule `r2026-12-04b` printed (31 blocks, every
  block in one stage), and the kernel decomposition above for the 5 ms gap. Projection, not a reading:
  model-small at the port's 1440p scaling is ~6-6.5 ms, which puts 1440p at ~20-21 ms and only reaches
  16.7 ms combined with the internal-1080p lever.
