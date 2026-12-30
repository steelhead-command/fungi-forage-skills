# Capture facts: the checked facts, each held once

Written Sun 20 Dec 2026 (W1143, V401). Every other file that needs one of these facts points here and does not repeat it.

**Where they come from.** `B/refs/pipeline-1220/FACTCHECK.md` (one Fable helper, web sources, Sun 20 Dec 2026) and `B/plans/PLAN-pipeline-upgrade-1220.md` parts 1 and 2c (the plan run's own reads, the same day).
**How sure.** "Checked" = the helper or the plan run read the linked page that day. W1143 copied the verdicts and links and did not open the links again. Nothing here was measured on Luke's phone. A fact marked "measure" has no number until a card measures it.

## Luke's rulings that sit on these facts

- **V403** (20 Dec): Object Capture (the app Reality Composer; Luke installs it himself) for logs, stumps and rocks only. Flat still photos for ground and bark textures. No whole trees.
- **V409** (20 Dec), Luke: "The texture files can be used both for Norway and Oregon because the ecotype is the same." It replaces the V360 bar. Still needed: his texture yes for that file and that forest (V268); a photo of one species only for that species.
- Art is never compressed. Texture compression is out of scope (the fact-check raised it; his standing rule answers it).

## The facts

| # | Fact | Verdict | Limit | Source |
|---|---|---|---|---|
| 1 | A texture is captured as **still photos in even shade or under an overcast sky, with a colour card**. Video frames are poorer: blur, compression, exposure that moves. | Confirmed | A video is still fine as a look target. | https://blog.polyhaven.com/?p=977 ; https://www.adobe.com/ie/products/substance3d/discover/create-3d-models-from-video |
| 2 | **Apple Object Capture builds a 3D model from photos.** On a Mac from macOS 12. On an iPhone from iOS 17. Area mode (uneven ground) from iOS 18. | Confirmed, with limits | The iPhone needs **LiDAR** and an A14 chip or later. It builds **one object with its own texture, not a ground tile** that repeats. | https://developer.apple.com/documentation/realitykit/realitykit-object-capture ; https://developer.apple.com/videos/play/wwdc2024/10107/ |
| 2a | **The app is Reality Composer.** Its App Store page says Object Capture (version 1.6) needs "iPhone 12 Pro or later and iPad Pro 5th generation or later" with the LiDAR sensor; free; iOS 17 or later. | Checked by the plan run, 15:50 | Luke installs it himself (V403). Not tried on his phone yet. | Apple's App Store page for Reality Composer (plan part 2c; the plan gives no link) |
| 2b | **The phone is a recent Pro iPhone**. | Checked by the plan run from the tags of two files | A fact about those two files. | plan part 2c |
| 2c | **The MacBook can build a model from his stills with no install**: a one-file script using `PhotogrammetrySession` type-checks here. | Checked by the plan run | Type-checked only. No model has been built. | plan part 2c |
| 3 | **Mixing repeating pictures through a mask or a height picture is standard.** RealityKit has an Unlit Surface node for Shader Graph. | Partly | **`ShaderGraphMaterial` needs iOS 18.** Custom Metal materials support unlit from iOS 15. Apple gives no cost figure: **measure** on the device. | https://developer.apple.com/documentation/realitykit/shadergraphmaterial ; https://developer.apple.com/documentation/shadergraph/realitykit/unlit-surface-(realitykit) |
| 3a | **Shader Graph node support varies by system version. Some graphs work in the editor and fail on a device.** | Partly | The Simulator shows whether a graph draws. Only the phone shows that it works there and what it costs. | https://developer.apple.com/forums/thread/762182 |
| 3b | **The Unlit Surface "apply tone map" switch can shift baked colours.** | Raised by the fact-check as a missing item | The game's own look already has it off (`applyPostProcessToneMap = 0` in `Baked.usda`, plan part 1, C2). Any new graph keeps it off. | FACTCHECK, "Missing items" |
| 3c | **Fungi Forage already asks for iOS 27**, so the iOS 18 limit in fact 3 costs it nothing. | Checked by the plan run (`project.yml` line 357) | The old first app and a few test helpers still said 17 (plan part 1, C1 and C5). | plan part 1 |
| 4 | **A coarse light picture multiplied over a separate, finer colour or detail picture** is the long-standing way. | Confirmed | None stated. | https://therealmjp.github.io/posts/sg-series-part-1-a-brief-and-incomplete-history-of-baked-lighting-representations ; https://dev.epicgames.com/documentation/en-us/unreal-engine/adding-detail-textures-to-unreal-engine-materials |
| 5 | **Making several versions side by side gives better and more varied results** (Dow et al. 2010). | Partly | "Faster" was not measured. **Picking the top of several noisy critic scores flatters the winner: confirm with a fresh critic.** | https://hci.stanford.edu/publications/2010/parallel-prototyping/ParallelPrototyping2010-submitted.pdf |
| 6 | **Choosing and tuning AI judges by how well they agree with a person's own grades** is published practice (Shankar et al. 2024). Side-by-side comparison is preferred to a score on its own. | Confirmed | Judges lean by position, by length and toward their own work. Picture judges are weaker on fine detail. | https://arxiv.org/abs/2404.12272 ; https://arxiv.org/pdf/2411.15594 |
| 7 | **Removing the photo's own light** (de-lighting) is a step of its own in texture work. | Raised by the fact-check as a missing item | No tool of ours does it yet. The road gives it its own step and check (`photo-to-forest.md` step 4b; the number comes from W1158 [p]). | https://blog.unity.com/en/technology/experimental-feature-de-lighting-tool |
| 8 | **Working habits:** an art bible; a capture day; judge on the device early; budgets first; the Xcode Metal debugger's GPU capture on the device; prove the fun with plain art; small TestFlight builds. | Confirmed as habits | Habits, not measurements. | FACTCHECK item 8 (no link given) |

## The research names (for looking things up; names only)

Fact-check item 7, verdict "partly (names)": interactive evolutionary computation (Takagi 2001); mixed-initiative co-creativity (Yannakakis, Liapis, Alexopoulos 2014); generator-critic loop; Reflexion; evaluation-driven development; specification gaming. The fact-check gives no link for these.

## Not verified (said by the fact-check itself)

- The name of the Instruments template.
- The game's own minimum iOS: settled since by the plan run (fact 3c).

## Video, Object Capture and a ground texture are three different things

- **Video** is a film for the eye: each frame is squeezed and a little blurred, and it has no depth. Good as a look target. Poor as a texture.
- **Object Capture** takes many sharp stills from all sides, with the phone's depth sensor, and builds ONE 3D thing: a stump, a rock, a log.
- **A ground or bark texture** comes from neither: it comes from still photos taken straight on, in shade, overlapping.
