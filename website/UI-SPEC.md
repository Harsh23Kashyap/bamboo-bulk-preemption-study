# UI spec: bulk preemption in the released Bamboo simulator

## Audience and job

A systems researcher, or Harry Xu's group, who knows pipeline-parallel training. In under a minute they should see the question, what Bamboo showed, what we reproduced and how close it came, and what changed when preemptions arrive in groups. Then they pick one simulated run (a seed), read both arms of that run side by side, compare it with another seed and download a case file that a bundled checker accepts.

## Direction

- Product: a study page about how often Bamboo's redundant computation runs out of cover when spot nodes are reclaimed together.
- Character: exact, sober, a little like an on-call log.
- World: a printed failover rota for a training cluster. Off-white paper, graphite ink, ruled hairlines, one raspberry pen used only for losses that happened at a group reclaim.
- Moment: the lost-pair rows for the saved seed, and the one histogram.
- Signature: the lost pair. A fatal failure in Bamboo means a node and the neighbour that holds its redundant copy were both lost. Each fatal failure in a run is drawn as two joined squares. In the bulk arm the pair is filled raspberry when it fell at the same time as a group reclaim and left as an outline otherwise. Control-arm pairs are graphite. The same joined-square mark sits beside each section heading in our half.

## Type pairing

- Headings and labels: Futura (system), weight 500, sentence case.
- Text: Charter (system), 1.0625rem, line height 1.55.
- Seeds and figures: Menlo, tabular figures.
- Fallbacks: Avenir Next, Georgia, ui-monospace.

## Palette and contrast

Declared in palette.json and checked by the QA runner (text pairs need 4.5, large text and lines 3.0).

- Light: page #f7f5f0, sheet #ffffff, ink #1f1d1a, muted ink #5a554e, rule #8a847a (lines only), accent #ab2a5e.
- Dark: page #17161a, sheet #211f24, ink #ece8e1, muted ink #b0aaa1, rule #77716a, accent #f08bb2.
- The accent marks the bulk arm only: bulk-arm pairs, the bulk-arm bars and label in the chart, the rule beside our finding and the lost-pair mark on our section headings. It is also the focus ring. Control data is graphite.

## Spacing

4px base: 4, 8, 12, 16, 24, 32, 48. Sheet padding 24 (16 under 40rem). Gap inside a group 8 to 12, between sections 48.

## Layout archetype

Failover rota split. First screen: question, paper result and our finding with its control on the left; the saved seed's lost-pair rows on the right (stacks under 60rem). Then the paper half beside our half under headings that name their setting. Then one seed bench: seed list, evidence sheet, compare picker and export. Then the one measured chart: fatal failures per run for both arms, 400 seeds each. Then closed disclosures for method, reproduction, limits, evidence, sources and licenses.

## Signature visualisation

Lost-pair rows (SVG, drawn from the seed's row in results/extension/rows.jsonl): one row per arm, one joined pair per fatal failure. Counts come from fatal_failures and fatal_at_bulk only; nothing about which nodes or which stage is drawn, because the rows do not record it. A text summary beside the SVG gives the same counts.

## Control states

Buttons and selects at least 44px, 1px rule border, 3px accent focus ring with 2px offset, hover darkens the sheet by one step, disabled at 50% ink. Selected seed shown in the select and echoed in the evidence sheet heading.

## Motion

One finite, user-started playback: Play draws the saved seed's bulk-arm pairs one at a time, 220 ms apart, then stops. Pause, and it pauses on a hidden tab. Under reduced motion the Play button is hidden and all pairs are drawn at once. No other animation.

## Copy tone

Plain statements with denominators. Setting named in every heading. The level gap with Table 3a is stated as a difference in setup, not as an error in the paper.

## References used

1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided quiet chrome, no uppercase tracked labels, one accent used once or twice per screen, one main chart with muted grid and mono labels.
2. The Bamboo paper's Table 3a layout: decided that the reproduction table keeps its column order (rate, preemptions, value) so a reader can map ours to theirs.
3. Printed on-call rotas and incident logs: decided the ruled sheet, Menlo seeds and the single pen colour.
4. The /ui skill type and spacing scale: decided the 1.25 type ratio and the 4px spacing steps.
