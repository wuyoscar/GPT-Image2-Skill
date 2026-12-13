# 🎨 Illustration

Range: No. 46–47, 170, 180–182 · Count: 6

Load this file only when the request matches this category. For cross-cutting writing rules, pair it with `craft.md`.

### No. 46 · Vintage Amalfi Coast travel poster

- Image: `docs/illustration/amalfi-poster.png`

  <img src="../../../docs/illustration/amalfi-poster.png" alt="amalfi poster" width="420"/>
- Metadata: Illustration · `portrait` · `1024x1536` · Author: @WolfRiccardo · Source: [X](https://x.com/WolfRiccardo)

```text
Modern pencil illustration of Vintage travel poster illustration of the Amalfi Coast, Italy, panoramic coastal cliff road scene, classic 1960s white car driving along a curved seaside road, deep blue Mediterranean sea with small sailboats, colorful pastel hillside village, bright blue sky with soft clouds, lemon tree branches with vibrant yellow lemons framing the foreground, warm summer sunlight, bold vibrant colors, retro 1950s travel poster style, cinematic composition, high detail, screen print texture, graphic illustration. Hand-drawn style, illustration with loose strokes and defined contours. High-contrast color palette, maintaining chromatic harmony between background and elements. Contemporary and decorative aesthetic.
```

### No. 47 · Paper-cut forest night market

- Image: `docs/illustration/papercut-forest-market.png`

  <img src="../../../docs/illustration/papercut-forest-market.png" alt="papercut forest market" width="420"/>
- Metadata: Illustration · `landscape` · `1536x1024` · Curated

```text
Create a landscape editorial illustration in layered paper-cut style: a tiny forest night market hidden beneath giant mushrooms and fern leaves. Include warm lantern stalls selling acorn cakes, beetle taxis, a fox calligrapher, a badger tea vendor, children holding leaf umbrellas, and fireflies forming soft dotted paths. Style anchor: mid-century children’s book illustration meets contemporary layered paper diorama, visible cut-paper edges, soft shadows between layers, muted moss green, pumpkin orange, cream, and ink-blue palette. First glance: a cozy glowing market silhouette. Second glance: many small vendor stories. Third glance: handmade paper texture, tiny signage, and playful animal gestures. No photorealism, no 3D plastic look, no cluttered unreadable faces.
```

### No. 170 · Find Ling Yuan in the night market

- Image: `docs/illustration/find-engineer-night-market-26.png`
- Display derivative: `docs/assets/previews/find-engineer-night-market-26.webp` (full-resolution lossless WebP; PNG retained).

  <a href="../../../docs/illustration/find-engineer-night-market-26.png"><img src="../../../docs/assets/previews/find-engineer-night-market-26.webp" alt="Find Ling Yuan in the night market" width="420"/></a>
- Input: [No. 31 character sheet](gallery-character-design.md), `docs/character-design/character-sheet.png`; reference prompt credited to @MANISH1027512.
- Metadata: `gpt-image-2.6-flare` · `1536x1024` · `high` · reference edit · `2026-11-09` · Author: u/Ohsusannamarie · Source: [original post](https://www.reddit.com/r/ChatGPT/comments/1w0jh1w/i_started_asking_chatgpt_to_create_images_using/)
- Adaptation: Adaptation of the original seek-and-find prompt, replacing private personal history with a fictional cyberpunk market and a supplied character. The exact executed prompt below includes our scenario and layout choices.

**Prompt**

```text
Create a densely populated hand-drawn seek-and-find picture of a multilevel cyberpunk night market. Hide exactly one small instance of the adult 26-year-old engineer in the reference: silver hair, blue glasses, white-and-navy jacket, black utility trousers. Place him in the lower-right quarter, partially obscured by hanging coats, still identifiable on close inspection. Do not duplicate him or place a portrait key on the image. Fill the scene with hundreds of tiny narrative details: robots bargaining over spare fingers, a noodle chef using six arms, a pigeon repairing a drone, an octopus operating a photo booth, a vending machine selling umbrellas inside umbrellas, a queue of delivery robots blocked by a sleeping cat, a balcony chess match, a tiny rooftop vegetable farm, glowing food stalls, laundry, cables, stairs and little bridges. All other humans are adults. Every group is doing something different. Crisp thin ink outlines, saturated flat colours, high-angle cutaway perspective, edge-to-edge landscape picture, no dominant hero, no large blank space, no title or labels.
```

- Visual QA: The night market contains the six-armed chef, robot queue stopped by a sleeping cat, rooftop plants, chess players, pigeon repair scene and octopus booth. A sufficiently recognisable single instance of the supplied character could not be confirmed. Keep reference-only; do not present it as a solved seek-and-find puzzle.
- Run record: [Image 2.6 community samples](../../../docs/image-2.6-samples.md#second-round-six-community-candidates).

### No. 180 · A kettle waters the basil

- Image: `docs/illustration/kettle-rain.png`
- Preview: `docs/assets/previews/kettle-rain.webp` (600 px wide, WebP).

  <a href="../../../docs/illustration/kettle-rain.png"><img src="../../../docs/assets/previews/kettle-rain.webp" alt="A kettle waters the basil" width="540"/></a>

- Metadata: OpenRouter · `black-forest-labs/flux-3-1-image` · `1154x866` · `1K, high` · 2026-12-13 · Author: @tisch_eins · Source: [X](https://x.com/tisch_eins/status/2126571812683178090)
- Adaptation: Turn two ordinary objects into a causal chain. Give the eye a single unbroken path from source to consequence.

**Prompt**

```text
One horizontal gouache illustration for a wordless picture book, painted on warm textured paper. A squat tomato-red enamel kettle at the left sits on a powder-blue saucer. Its curved ivory spout points right. A single curling ribbon of pale steam flows from its tip into one small pearly cloud hanging directly over a pot of sweet basil on the right. Seven separate indigo raindrops fall only from that cloud onto the leaves. One heavy drop clings to the tip of a leaf. Make the cause and effect readable across the whole image in a single glance. A pale ochre tabletop fills the lower quarter, a flat dusty turquoise wall behind, angled morning shadow. Matte opaque gouache, irregular brush shapes, speckled dry ink, ultramarine shadows, soft cream highlights. Show both objects in full. Nothing else on the table. No faces, text, numbers, panel borders or gradients.
```

**CLI** · Set `PROMPT` to the text above.

```bash
gpt-image --model black-forest-labs/flux-3-1-image --size 1k --aspect-ratio 4:3 --quality high --format png -p "$PROMPT" -f kettle-rain.png
```

- Visual check: A curl of steam reaches the cloud and the rain lands over the basil. The requested hanging drop on a leaf is less clear.

### No. 181 · Whales in indigo cloth

- Image: `docs/illustration/stitch-whales.png`
- Preview: `docs/assets/previews/stitch-whales.webp` (600 px wide, WebP).

  <a href="../../../docs/illustration/stitch-whales.png"><img src="../../../docs/assets/previews/stitch-whales.webp" alt="Whales in indigo cloth" width="540"/></a>

- Metadata: OpenRouter · `bytedance-seed/seedream-5-5` · `1110x832` · `1K` · 2026-12-13 · Author: @Ziha_ai · Source: [X](https://x.com/Ziha_ai/status/2128804061277474959)
- Adaptation: Use a fabric offcut for each silhouette and let the stitch direction describe its anatomy.

**Prompt**

```text
A horizontal macro photograph of a quiet handmade textile illustration, edge to edge natural oatmeal linen. Two humpback whales swimming in the same direction: a giant mother in faded indigo cotton, an almost weightless little calf in dusty blue directly below her long flipper. Crop the mother close on the left and leave generous open linen ahead of the pair on the right. Render their silhouettes entirely in hand-cut fabric appliqué, slightly frayed edges, two-tone bellies, long ivories of running stitches tracing the parallel throat grooves. One visible row of thick cream blanket stitches anchors each shape. A few scattered white French knots form a trail of bubbles. A single strand of dark thread loops away from the mother's tail. Oblique soft window light reveals stray fibers and the relief of real stitches. Muted three-color palette, tactile and spare, no hoop, no tools, no writing, no illustration printed onto the cloth.
```

**CLI** · Set `PROMPT` to the text above.

```bash
gpt-image --model bytedance-seed/seedream-5-5 --size 1k --aspect-ratio 4:3 --format png -p "$PROMPT" -f stitch-whales.png
```

- Visual check: The linen weave and throat stitches read clearly. The loose strand trails from a flipper.

### No. 182 · A kingfisher in two media

- Image: `docs/illustration/paper-kingfisher.png`

  <a href="../../../docs/illustration/paper-kingfisher.png"><img src="../../../docs/illustration/paper-kingfisher.png" alt="A kingfisher in two media" width="420"/></a>

- Metadata: OpenRouter · `bytedance-seed/seedream-5-5` · `832x1110` · `1K` · 2026-12-13 · Author: @Just_sharon7 · Source: [X](https://x.com/Just_sharon7/status/2131602625934041570)
- Adaptation: Repeat the pose, branch angle and palette across the seam. Change the physical medium of the lower scene.

**Prompt**

```text
A natural history print, portrait 3:4, two equal halves divided horizontally with a single sharp central seam. Above: a wildlife photograph of one brilliant turquoise and burnt-orange common kingfisher in right-facing profile on a sloping willow twig above a still moss-green river, the background a smooth olive blur. The black beak points slightly downwards. Below: recreate this exact bird, its direction, posture, orange breast and the angle of the twig as a handmade miniature theater of cut colored paper inside a deeply scalloped oval opening in warm ivory card. Individually cut cobalt wing feathers, curled turquoise reeds at the edges, concentric ripples below in thin staggered bands. Visible cream cut edges and delicate real shadows between many stacked paper layers. One small orange circle and two tiny teal color swatches outside the opening. Keep both compositions clear, with no typography, logos, borders or hands. The photograph must occupy the entire top half. The bottom is a physical paper sculpture.
```

**CLI** · Set `PROMPT` to the text above.

```bash
gpt-image --model bytedance-seed/seedream-5-5 --size 1k --aspect-ratio 3:4 --format png -p "$PROMPT" -f paper-kingfisher.png
```

- Visual check: The blue back, orange breast and sloping branch carry through. The cut-paper bird sits slightly more upright.
