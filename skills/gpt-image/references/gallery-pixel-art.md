# 🕹️ Pixel Art

Range: No. 52–53, 189 · Count: 3

Load this file only when the request matches this category. For cross-cutting writing rules, pair it with `craft.md`.

### No. 52 · Pixel art car sprite sheet

- Image: `docs/pixel-art/pixel-sprite-cars.png`

  <img src="../../../docs/pixel-art/pixel-sprite-cars.png" alt="pixel sprite cars" width="420"/>
- Metadata: Pixel Art · `square` · `1024x1024` · Author: @RoundtableSpace · Source: [X](https://x.com/RoundtableSpace)

```text
A 10x10 pixel art sprite sheet of retro video game cars, 16-bit era aesthetic. Ten rows by ten columns of small vehicle sprites on a clean light-grey grid background, each cell 64x64 pixels. Variety across sprites: sedans, sports cars, muscle cars, SUVs, pickup trucks, vans, taxi cabs, police cruisers, convertibles, and hot rods, in a full rainbow of colors. All sprites rendered in a consistent 3/4 top-down perspective with matching shading, crisp pixel edges, no anti-aliasing, palette limited to ~16 tones per sprite, SNES / Super Nintendo cart-racing game tradition.
```

### No. 53 · Pixel art breakfast still life

- Image: `docs/pixel-art/pixel-breakfast.png`

  <img src="../../../docs/pixel-art/pixel-breakfast.png" alt="pixel breakfast" width="420"/>
- Metadata: Pixel Art · `square` · `1024x1024` · Author: Unknown · Source: [Reddit](https://www.reddit.com/r/midjourney/comments/1jmodcx/animated_pixel_art_food_prompts_included/)

```text
Create a nostalgic pixel-art breakfast still life. Show a tall stack of fluffy golden pancakes drizzled with glossy maple syrup, topped with strawberries and blueberries, with pixelated steam rising into the air. The plate sits on a pastel tablecloth and a hot cup of coffee rests in the background. Use rich breakfast colors, careful lighting, and delicious texture detail while staying true to clean, readable pixel art.
```

### No. 189 · The tide observatory

- Image: `docs/pixel-art/tide-station.png`

  <a href="../../../docs/pixel-art/tide-station.png"><img src="../../../docs/pixel-art/tide-station.png" alt="The tide observatory" width="540"/></a>

- Metadata: OpenRouter · `black-forest-labs/flux-3-1-image` · `1154x866` · `1K, high` · 2026-12-13 · Author: @javilopen · Source: [X](https://x.com/javilopen/status/2130974831050891358)
- Adaptation: Separate foreground, room and distant vista. Give each prop a distinct silhouette against its surroundings.

**Prompt**

```text
One 4:3 pixel art environment for an original early 1990s point-and-click mystery. An abandoned tide observatory built into a sea cave. A dark staircase descends at the left to a wide level, walkable ledge in the foreground. A brass telescope on a tripod is angled toward an immense arched window at center right. Through the window glow a peach-colored moon, a turquoise sea and distant silhouettes of small islands. A single warm lamp on a desk illuminates an unrolled chart, a tiny wind-up clock and a red swivel chair. One circular watertight door recessed into the stone on the far left. Make each interactive prop a distinct readable silhouette. Show the entire empty room from the side, with three clearly separated planes of depth. Low resolution pixel clusters enlarged with nearest-neighbor edges, chunky staircase diagonals, checkerboard dithering to mix deep violet, navy and turquoise. Restrained 16-color look. No people, no interface, no text, no smooth gradients, no border.
```

**CLI** · Set `PROMPT` to the text above.

```bash
gpt-image --model black-forest-labs/flux-3-1-image --size 1k --aspect-ratio 4:3 --quality high --format png -p "$PROMPT" -f tide-station.png
```

- Visual check: The moonlight and lamp separate the spaces. The image evokes a limited palette without enforcing a literal 16-color file.
