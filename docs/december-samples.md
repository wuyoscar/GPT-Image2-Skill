# December gallery runs

2026-12-13 · 21 text-only requests, 20 returned images, 18 selections. Each example uses a new prompt adapted from a public X post. The source link credits the idea. The gallery records the prompt actually sent and the resulting image. No references were uploaded and no failed request was repeated.

## Results

| Route | Model | Requests | Images | Selected |
|---|---|---:|---:|---:|
| OpenRouter | Seedream 5.5 | 5 | 5 | 5 |
| OpenRouter | FLUX 3.1 Image | 5 | 5 | 4 |
| OpenRouter | MiniMax H3 Image | 4 | 4 | 3 |
| OpenRouter | Qwen Image 3 Pro | 4 | 4 | 4 |
| OpenRouter | Nano Banana 3 | 1 | 0 | 0 |
| OpenAI direct | GPT Image 2.6 Flare | 2 | 2 | 2 |

OpenRouter returned HTTP 403 for Nano Banana 3. This records one access failure. The other models received different briefs, so these counts do not rank them. We omitted a [lighthouse study](https://x.com/hakmgpt/status/2130184563087347898) because the light missed the lantern and a [fashion study](https://x.com/Hlivliver/status/2130941664978252048) because the drawn wings were missing.

All OpenRouter requests used the 1K tier. FLUX used high quality. The two OpenAI calls used medium quality at 1024×1536. The CLI saved PNGs, including any local format normalization. README previews are 600 px wide WebP copies. Follow a title below for the full image or its number for the source, prompt, settings and review notes.

## Selected prompts

| Case | Image | What to change for your own brief |
|---|---|---|
| [174](../skills/gpt-image/references/gallery-typography-and-posters.md#no-174--melbourne-in-three-inks) | [Melbourne in three inks](../docs/typography-posters/tram-print.png) | Let a single contour connect the building, trolley wire and tram. Specify which color fields can slip outside it. |
| [175](../skills/gpt-image/references/gallery-typography-and-posters.md#no-175--kyoto-in-cut-paper) | [Kyoto in cut paper](../docs/typography-posters/kyoto-orbit.png) | Wrap the landmarks around a circular silhouette and use a seated traveler to establish scale. |
| [176](../skills/gpt-image/references/gallery-typography-and-posters.md#no-176--a-building-shaped-like-光) | [A building shaped like 光](../docs/typography-posters/light-well.png) | Choose a legible character, assign the strokes a building material and use a tiny pedestrian as a scale cue. |
| [177](../skills/gpt-image/references/gallery-typography-and-posters.md#no-177--surf-through-the-letters) | [Surf through the letters](../docs/typography-posters/swell-type.png) | Run one horizon through all letters, then let a single foreground detail cross the mask. |
| [178](../skills/gpt-image/references/gallery-typography-and-posters.md#no-178--letters-from-the-tide) | [Letters from the Tide](../docs/typography-posters/sea-door.png) | Reserve a patch of dark wall for vertical type. Use one warm object to connect the room with the distant view. |
| [179](../skills/gpt-image/references/gallery-typography-and-posters.md#no-179--wind-negative) | [Wind Negative](../docs/typography-posters/blue-herbarium.png) | Describe the contact print, the brushed emulsion boundary and the uncoated paper that will carry the type. |
| [180](../skills/gpt-image/references/gallery-illustration.md#no-180--a-kettle-waters-the-basil) | [A kettle waters the basil](../docs/illustration/kettle-rain.png) | Turn two ordinary objects into a causal chain. Give the eye a single unbroken path from source to consequence. |
| [181](../skills/gpt-image/references/gallery-illustration.md#no-181--whales-in-indigo-cloth) | [Whales in indigo cloth](../docs/illustration/stitch-whales.png) | Use a fabric offcut for each silhouette and let the stitch direction describe its anatomy. |
| [182](../skills/gpt-image/references/gallery-illustration.md#no-182--a-kingfisher-in-two-media) | [A kingfisher in two media](../docs/illustration/paper-kingfisher.png) | Repeat the pose, branch angle and palette across the seam. Change the physical medium of the lower scene. |
| [183](../skills/gpt-image/references/gallery-product-and-food.md#no-183--yuzu-in-a-clear-shell) | [Yuzu in a clear shell](../docs/product-food/citrus-pod.png) | Give the shell, liquid, fruit and foil different ways to catch the same studio light. |
| [184](../skills/gpt-image/references/gallery-product-and-food.md#no-184--a-glacial-splash) | [A glacial splash](../docs/product-food/snow-water.png) | Place the arc behind the product and reserve an uninterrupted dark area for white lettering. |
| [185](../skills/gpt-image/references/gallery-product-and-food.md#no-185--a-library-inside-a-loaf) | [A library inside a loaf](../docs/product-food/loaf-library.png) | Specify what must remain of the exterior after cutting the opening. Repeat its curve in the interior shelves. |
| [186](../skills/gpt-image/references/gallery-photography.md#no-186--a-botanist-on-the-page) | [A botanist on the page](../docs/photography/field-notes.png) | Repeat one plant as a drawing and as a physical specimen. Include a familiar full-size tool to anchor the scale. |
| [187](../skills/gpt-image/references/gallery-photography.md#no-187--a-village-in-a-dewdrop) | [A village in a dewdrop](../docs/photography/dew-lane.png) | Set the scale with one oversized natural object and ask for the surroundings to refract through it. |
| [188](../skills/gpt-image/references/gallery-brand-systems-and-identity.md#no-188--nine-shots-of-one-cherry-can) | [Nine shots of one cherry can](../docs/brand-systems-identity/berry-board.png) | Describe a simple mark once and assign each frame a distinct crop, material or action. |
| [189](../skills/gpt-image/references/gallery-pixel-art.md#no-189--the-tide-observatory) | [The tide observatory](../docs/pixel-art/tide-station.png) | Separate foreground, room and distant vista. Give each prop a distinct silhouette against its surroundings. |
| [190](../skills/gpt-image/references/gallery-fashion-editorial.md#no-190--brocade-on-the-winter-lake) | [Brocade on the winter lake](../docs/fashion-editorial/snow-brocade.png) | Counter the receding stone path with a scarf blown across the image. Use backlight to reveal thread and fabric. |
| [191](../skills/gpt-image/references/gallery-scientific-and-educational.md#no-191--a-fox-emerges-from-noise) | [A fox emerges from noise](../docs/scientific-educational/denoise-comic.png) | Keep the subject in one position and let the amount of noise carry the sequence. Give each panel one short caption. |
