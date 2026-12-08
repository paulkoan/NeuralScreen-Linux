# Fixture provenance

Every file here is a test input, not product content. Licences are recorded because some of it is
other people's work and attribution is a condition of using it.

| file | source | licence |
|---|---|---|
| `cg-face-1440p.png` | A 2560x1440 crop of *Tears of Steel* (Blender Foundation, 2012), frame from `Tears_of_Steel_frame_04_5h.jpg` on Wikimedia Commons. Chosen for the CG face: photoreal skin, stubble and wrinkles filling the frame, which is the content the NR pass is meant to help. | CC BY 3.0, (c) Blender Foundation |
| `stream-1440p-2s.mp4` | Generated test card (colour bars) | ours |
| `stream-1440p-jpeg-q20.png` | q20 JPEG re-encode of the 1440p test frame, for compression-artefact work | ours |
| `youtube-1440p.png`, `youtube-720p.png` | Browser screenshots at two scales, for scale comparisons | screenshot of public content |

The CG face is a still, so it exercises the spatial half of the pass only. A face in motion, and a
face in a *game* rather than in a film, are both still unrepresented here - the point of the fixture is
that it is rendered rather than photographed, which no other file in this repository is.
