# 🧩 Brand Systems & Identity

Range: No. 60–62, 188 · Count: 4

Load this file only when the request matches this category. For cross-cutting writing rules, pair it with `craft.md`.

### No. 60 · Moss Radio brand identity showcase board

- Image: `docs/brand-systems-identity/brand-identity-moss-radio.png`

  <img src="../../../docs/brand-systems-identity/brand-identity-moss-radio.png" alt="brand identity moss radio" width="420"/>
- Metadata: Brand Systems & Identity · `square` · `1024x1024` · Author: @LexnLin · Source: [X](https://x.com/LexnLin/status/2046952493213429886)

```text
Create a square high-end brand identity showcase board for a fictional brand called "Moss Radio". The brand should feel analog, cultured, warm, tactile, and design-forward. It operates in independent audio hardware and café-retail and should appeal to creative professionals and music obsessives. The overall mood should be nostalgic but modern. Design a polished modular grid of multiple tiles, each showing a different application of one cohesive visual identity system. Include logo explorations, wordmarks, app icon variations, editorial posters, product cards, landing page fragments, packaging concepts, typography specimens, interface snippets, color palette presentations, sticker systems, patterns, branded mockups, and small motion-inspired compositions. Use Swiss-inspired typography, rounded industrial shapes, and a moss green / parchment / charcoal / copper palette. Dense but elegant layout, sharp alignment, strong hierarchy, premium case-study presentation.
```

### No. 61 · PS1 nostalgia reboot brand kit

- Image: `docs/brand-systems-identity/ps1-reboot-brand-kit.png`

  <img src="../../../docs/brand-systems-identity/ps1-reboot-brand-kit.png" alt="ps1 reboot brand kit" width="420"/>
- Metadata: Brand Systems & Identity · `square` · `1024x1024` · Author: @den_turbin · Source: [X](https://x.com/den_turbin/status/2046863385791467773)

```text
Create a clean brand kit presented as one square modular board for a fictional revival of the PlayStation One era called "PS1 1998 Reboot". The identity should merge Japanese editorial design, Y2K nostalgia, acid green accents, VHS texture, silver plastics, disc-menu UI motifs, retail stickers, controller packaging, startup-screen typography, and memory-card iconography. Show multiple coordinated tiles including posters, packaging, interface snippets, collectible cards, typography studies, icons, and branded mockups. Keep it polished, cohesive, art-directed, and emotionally nostalgic, like a real top-tier design studio case study rather than generic merch.
```

### No. 62 · Playful brand kit: Mochi Metro

- Image: `docs/brand-systems-identity/playful-brand-kit-mochi-metro.png`

  <img src="../../../docs/brand-systems-identity/playful-brand-kit-mochi-metro.png" alt="playful brand kit mochi metro" width="420"/>
- Metadata: Brand Systems & Identity · `square` · `1024x1024` · Author: @aleenaamiir · Source: [X](https://x.com/aleenaamiir/status/2047207315976368584)

```text
Playful brand kit for "Mochi Metro", bold colors, fun typography, modern layout, modular square board with logo studies, packaging snippets, posters, app icons, stickers, UI fragments, and a cheerful Tokyo-snack visual system. Crisp alignment, dense but clean, highly polished design presentation.
```

### No. 188 · Nine shots of one cherry can

- Image: `docs/brand-systems-identity/berry-board.png`
- Preview: `docs/assets/previews/berry-board.webp` (600 px wide, WebP).

  <a href="../../../docs/brand-systems-identity/berry-board.png"><img src="../../../docs/assets/previews/berry-board.webp" alt="Nine shots of one cherry can" width="420"/></a>

- Metadata: OpenRouter · `qwen/qwen-image-3-pro` · `1024x1024` · `1K` · 2026-12-13 · Author: @firatbilal · Source: [X](https://x.com/firatbilal/status/2130675406177026164)
- Adaptation: Describe a simple mark once and assign each frame a distinct crop, material or action.

**Prompt**

```text
A square three-by-three art director's contact sheet for a single fictional sparkling cherry drink. Nine equal square photo panels, perfectly aligned, separated by hairline cream gutters. The hero is always the same short cylindrical pale pink beverage can, silver pull tab, one oversized dark cherry-red circle printed dead center with two small white dots in it, no lettering anywhere. Repeat the identical circle mark and can proportions. First row: front view on powder pink, extreme macro of the red dot with condensation, overhead view of the silver lid beside a pair of real cherries. Middle row: can balanced diagonally on one clear ice cube, straight-on can against dark crimson with a dramatic hard shadow, tight crop of pink aluminum against a curling red ribbon. Bottom row: three cans in a diagonal line on cream, whole can surrounded by dark cherries, single small can centered in a large pink field. Punchy editorial flash, deep red and blush, geometrically simple compositions, real metal and ice, coherent brand art direction across all nine. No titles, no numbers, no type, no hands, no extra borders.
```

**CLI** · Set `PROMPT` to the text above.

```bash
gpt-image --model qwen/qwen-image-3-pro --size 1k --aspect-ratio 1:1 --format png -p "$PROMPT" -f berry-board.png
```

- Visual check: The grid has nine panels and the two-dot mark recurs. Can proportions vary slightly between crops.
