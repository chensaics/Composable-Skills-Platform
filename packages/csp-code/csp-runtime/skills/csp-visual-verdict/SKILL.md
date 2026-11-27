---
name: csp-visual-verdict
description: "Structured visual QA verdict for screenshot-to-reference comparisons. Compares generated UI screenshots against reference images and returns a structured verdict with deviations. Use when verifying visual output against a design reference."
layer: 4
category: workflow
phase: verify
domain: patterns
version: "1.2.0"
role: specialist
scope: testing
tools: [Read, Write, Edit, Bash, Glob, Grep]
---

<Purpose>
Use this skill to compare generated UI screenshots against one or more reference images and return a strict JSON verdict that can drive the next edit iteration.
</Purpose>

<Use_When>
- The task includes visual fidelity requirements (layout, spacing, typography, component styling)
- You have a generated screenshot and at least one reference image
- You need deterministic pass/fail guidance before continuing edits
</Use_When>

<Inputs>
- `reference_images[]` (one or more image paths)
- `generated_screenshot` (current output image)
- Optional: `category_hint` (e.g., `hackernews`, `sns-feed`, `dashboard`)
</Inputs>

<Output_Contract>
Return **JSON only** with this exact shape:

```json
{
  "score": 0,
  "verdict": "revise",
  "category_match": false,
  "differences": ["..."],
  "suggestions": ["..."],
  "unverified_interactions": ["..."],
  "reasoning": "short explanation"
}
```

Rules:
- `score`: integer 0-100
- `verdict`: short status (`pass`, `revise`, or `fail`)
- `category_match`: `true` when the generated screenshot matches the intended UI category/style
- `differences[]`: concrete visual mismatches (layout, spacing, typography, colors, hierarchy)
- `suggestions[]`: actionable next edits tied to the differences
- `unverified_interactions[]`: **required** — interactions/flows/motion that screenshots cannot prove (e.g. "submit→retry path", "back preserves input"); empty array only when click-through evidence exists. A `pass` verdict never covers these items.
- `reasoning`: 1-2 sentence summary

<Threshold_And_Loop>
- Target pass threshold is **90+**.
- If `score < 90`, continue editing and rerun `/code-skills-package:visual-verdict` before any further visual review pass.
- Do **not** treat the visual task as complete until the next screenshot clears the threshold.
</Threshold_And_Loop>

<Boundaries>
- This verdict covers **visual fidelity only**. Static screenshots cannot prove interaction, flow, or motion correctness — never claim "交互通过/流程走通/动效正常" from this verdict. Interaction claims require real click-through evidence (route to `csp-playwright-ui-test`); when only screenshots exist, state explicitly which interactions remain unverified.
- **Generic-template check** (feeds `category_match` and `differences[]`): if the design would still look plausible after swapping in a different product's name/content, it is too generic — flag it. A passing score requires a recognizable point of view, not component-library defaults.
- Judge hierarchy before decoration: can a viewer name the primary action within 3 seconds? If not, add a difference entry regardless of pixel similarity.
</Boundaries>

<Polish_Loop>
When iterating on the design itself (not just comparing to a reference):
- Each round fixes **only the 3 most damaging issues**; structure before craft (layout/hierarchy first, pixel polish second).
- Round budget: draft 1 round; production ≥2, typically 3-5. Exit condition = a careful look finds no 3 issues worth fixing.
- If round 5 still demands major changes, STOP and report a direction problem to the user — do not keep polishing a wrong direction.
- Mediocre screens get rebuilt, not patched.
- Deliver with a first-round vs final-round hero-screen comparison.
</Polish_Loop>

<Debug_Visualization>
When mismatch diagnosis is hard:
1. Keep `$visual-verdict` as the authoritative decision.
2. Use pixel-level diff tooling (pixel diff / pixelmatch overlay) as a **secondary debug aid** to localize hotspots.
3. Convert pixel diff hotspots into concrete `differences[]` and `suggestions[]` updates.
</Debug_Visualization>

<Example>
```json
{
  "score": 87,
  "verdict": "revise",
  "category_match": true,
  "differences": [
    "Top nav spacing is tighter than reference",
    "Primary button uses smaller font weight"
  ],
  "suggestions": [
    "Increase nav item horizontal padding by 4px",
    "Set primary button font-weight to 600"
  ],
  "unverified_interactions": [
    "Submit → failure → retry path not click-tested",
    "Back navigation input preservation not verified"
  ],
  "reasoning": "Core layout matches, but style details still diverge."
}
```
</Example>

Task: {{ARGUMENTS}}
