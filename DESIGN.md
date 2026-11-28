# Design direction: ktito254 lab portfolio

## Design Read

Reading this as a case-study archive for security practitioners and hiring reviewers, in a terminal-instrument style, dial ENERGY 2 / RHYTHM 2 / MOTION 1.

## Identity

A lab notebook kept by someone who reads packet captures. The palette comes from terminal status colors, not from a trend. Content is evidence first: commands, observed responses, and remediation notes. No marketing layer sits between the reader and the work.

## Dials

| Dial | Value | Reason |
|---|---|---|
| ENERGY | 2 | The work is technical and dense. One strong signal color is enough; a loud hero would compete with the findings. |
| RHYTHM | 2 | Landing page, case study, and evidence sections differ in composition, while case-study cards stay uniform because each entry has equal weight. |
| MOTION | 1 | Static archive. Only hover and focus states move, so reading long writeups is not interrupted. |

## Palette

| Role | Value | Reason |
|---|---|---|
| Background | `#000000` | Terminal lineage, and it keeps long command blocks readable. |
| Foreground | `#E0E0E0` | High legibility on black without pure-white glare. |
| Primary | `#00FF41` | Terminal success signal, used once per screen for the focal point. |
| Accent | `#FF3333` | Reserved for critical findings and primary actions, so severity reads instantly. |
| Muted | `#94A3B8` | Secondary text and labels, kept above AA contrast on black. |

## Typography

Inter for body and headings because the archive is long-form and needs reliable shape at small sizes. Monospace is limited to commands, paths, identifiers, and status rows, where character fidelity matters. No decorative large monospace headings.

## Composition rules

- One focal point per screen: the case-study title on the landing page, the result summary on a case study.
- Cards are identical because they represent equivalent completed boxes; hierarchy comes from ordering, not size.
- Status counters are real: four machines and eight flags at the time of writing. They are not decorative statistics.
- No hero screenshot, testimonials, logo mark, or trust badges. None of those exist in this project, and inventing them would be dishonest.
- Every navigation item resolves to a real page or section.
- Focus outlines stay visible; all controls are native links or buttons.

## Content rules

- No em dashes. Commas, periods, and colons do the work.
- No arrows appended to links. The link text already says where it goes.
- Section labels are plain text, not capsule badges above headings.
- Every claim in a writeup is backed by recorded command output. Flags and credentials never appear in public files.

## Decision log (R-31)

Every major choice above has a one-line reason attached. If a future edit cannot explain a color, layout, typeface, or component in one line, the edit is rejected.
