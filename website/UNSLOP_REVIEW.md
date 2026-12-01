# Unslop review

Checklist: the signs list from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Reviewed on the QA screenshots desktop-home.png and tablet-text-200.png from the first passing run, then phone-text-250.png after the fix below. 3 screenshots opened in total.

## Direction

- Product: a study page on how often Bamboo's redundant computation loses its cover when spot nodes are reclaimed together.
- Character: exact, sober, close to an on-call log.
- World: a printed failover rota; off-white paper, graphite ink, one raspberry pen.
- Moment: the saved seed's lost-pair rows and the one histogram.
- Signature: the lost pair, two joined squares per fatal failure.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One neutral ramp. The accent marks only the bulk arm (pairs, bars, chart label, finding rule, heading mark) and the focus ring. None found.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, no italics, figures in Menlo with tabular numbers. None found.
- Icons: no emoji, no icon set; the only mark is the lost-pair glyph. None found.
- Spacing: 4px steps; sibling sheets share one padding. None found.
- Copy: no greeting, no exclamation marks, no hype words; every change carries its reference (control against groups of 4, same seeds). None found.
- Components: no pills or badges; buttons are plain bordered controls. One chart with two series, muted grid and mono ticks. None found.
- Hero: asymmetric split, one action (Open the seed bench), no badge above the headline. None found.
- Motion: one user-started, finite playback; no hover scaling, no load animation. None found.

## Found and fixed

- Chart tick and axis labels were set in px, so they stayed small while the rest of the page grew to 200% and 250%. Changed to rem so they grow with the text; the chart sits in a scroll region when it gets wider than the screen.
- Paper half described value as throughput per dollar. The paper defines it as throughput divided by cost per hour; the wording now says throughput divided by cost.
- From the first QA run (kept in qa/history): the evidence sheet's label column squeezed values at 200% text, the visually hidden status line counted as a squeezed column, and the late-appearing page body gave a layout shift of 0.95 (mobile) and 0.84 (desktop). The sheet now stacks label over value, the status line stays visible in the masthead, and the static copy renders before data loads with space reserved for the data parts.

## Not reviewed

- phone-text-250.png is 390 by 36,432 pixels, so at display scale it could not be read by eye. Its readability rests on the QA checks that passed on the final run: no horizontal overflow and no text squeezed into a narrow column at 250% text. A cropped view was not opened.
- Dark mode was checked by axe only; its screenshot was not opened, to stay within 3 screenshots.
