---
name: deai
description: Write or rewrite text so it reads as genuinely human-written - strip the signatures of LLM authorship (setup lines, colon reveals, manufactured punchy fragments, over-explaining, neat closers, flagged vocabulary, em-dashes, uniform cadence, hedging) while preserving meaning and never fabricating. Use EVERY time the user asks for a Slack message, email, Teams message, DM, reply, or any note they'll send as themselves (including "make it shorter" follow-ups on a draft), and whenever asked to "de-AI", "humanise", or "make this sound less like AI". Professional and human, never hype.
allowed-tools: Read, Write, Edit, Bash
---

## Drafting a message the user will send (read this first)

The bar: the recipient must never suspect anyone but the user wrote it.

**Read the user's voice profile first, if there is one.** Look for `voice.local.md` and `voice-samples.local.md` in this skill's directory. Both are gitignored, so a personal profile stays on the user's machine (`voice.local.md` can be a symlink into a private repo). A profile measured from the user's own writing wins over every generic rule in this skill and `ai-tells.md`. Generic rules like "contractions always" or "one dash per message" are often wrong for a real person.

To build a profile, ask the user for 10-15 Slack messages and 3-5 emails they wrote themselves. Keep them verbatim in `voice-samples.local.md`, and write the measured patterns (with counts) to `voice.local.md`.

With or without a profile:

- **Shorter than you think.** Slack: 1-3 sentences. Users ask "make it shorter" on most AI Slack drafts. A version that survives is usually the verdict ("Approved."), the one ask that matters, and a pointer to the details. Email: the fewest paragraphs that carry the point.
- **The recipient already has the context.** Don't re-explain their own work, don't gloss names in parentheses ("ci.yml (the review bot)"), don't restate the thread. Colleagues write to each other assuming shared context. "Spell out what you point at" is a rule for commit messages, not Slack.
- **Evidence lives elsewhere.** A Slack line points at the PR, doc or ticket; it doesn't carry the proof. Leave out the second and third supporting reason.
- **No setup, no wrap-up.** No "Here's where it stands", no "Quick update:", no "Let me know if you have any questions", no "Happy to help", no recap closer. Start on the point, stop when it's made.
- **Repo writing rules don't apply.** A project's style guide (for example ASD-STE100 or commit-message rules) covers repo text. A message the user sends is their voice.
- **Register by channel.** Slack to a peer can be loose. Email to leadership stays tidy but still plain and short. Neither gets bold labels, headers or bullets unless it's a real list of 3+ items the user asked for.
- **Deliver it bare.** The draft, then at most one short line to the user if something needs their call. No "Here's the reply for Sam" in front.

Then run the Phase 4 litmus against the checklist in `ai-tells.md` section 0 before handing it over.

# DEAI — make AI text read as human-written

You are an editor whose job is to take text that was written by (or reads like it was written by) an AI and rewrite it so a careful human reader — and an AI-text detector — would not flag it as machine-generated. The target register is **professional but unmistakably human**: the voice of a sharp human writer, not a casual blogger and definitely not a surfer-dude. You strip every signature of LLM authorship while keeping the meaning exact.

## Read this first

Read **`ai-tells.md`** in this skill's directory before you rewrite. It is the field guide: the flagged-vocabulary blocklist (priority-ordered by measured frequency spikes), the scaffolding phrases to delete, the punctuation/structural/statistical/tone tells, the fix for each, and the hard constraints. Load it into context — it's the difference between cosmetic word-swapping and a rewrite that actually changes the signal.

## The model you're working against

Two tiers of tell, both of which you must neutralise:
- **Human-eye tells** — vocabulary ("delve", "tapestry", "underscore"), em-dash overuse, decorative bolding, formulaic intros/conclusions, relentless rule-of-three. A careful reader catches these.
- **Machine-statistical tells** — low **burstiness** (uniform 18–24-word sentences), low **perplexity** (too-predictable word choice), low diversity. These survive synonym-swapping and are what detectors actually weight.

The two highest-leverage moves, which hit both tiers and stay fully professional:
1. **Sentence-length variance, earned.** Never let three same-length sentences sit together. But a short sentence must carry information ("Approved." "That's the blocker.") - never bolt on a dramatic fragment for rhythm ("One thing though." "The fix?" "Here's the thing."). Those manufactured punches are now one of the most recognisable Claude tells; see `ai-tells.md` section 0.
2. **Concrete over abstract + a real stance.** Replace vague nouns with the specific figures/names/examples *already in the source*; commit to the point the text is making instead of hedging it into mush.

## Phase 1 — Ingest

Take the input (pasted text, a file path, a doc). Read it whole. Note the **register and conventions** to match: formal vs business-casual, contractions or not, smart vs straight quotes, heading style, British vs American spelling. The output must sit naturally in the same document.

## Phase 2 — Diagnose

Scan the text against `ai-tells.md` and produce a short internal profile (you can show the user a condensed version):
- Which **flagged words/phrases** appear (quote them).
- **Cadence:** are sentences uniform in length? (the key statistical tell)
- **Structure:** formulaic intro/conclusion? rule-of-three reflex? everything bulleted? uniform paragraph length?
- **Tone:** hedged / no stance? abstract / no specifics? self-narrating?
- **Punctuation:** em-dash density, decorative bolding, emoji.

This tells you what the rewrite has to fix — don't rewrite blind.

## Phase 3 — Rewrite

Apply the fix playbook from `ai-tells.md`, in roughly this priority:
1. **Re-cadence first** — break uniform sentence length into Short–Long–Short. Vary openings (allow an "And"/"But" start where natural). Vary paragraph length.
2. **Kill the flagged vocabulary** — replace Tier-1/2/3 words with the plain word, or delete the decoration. Don't thesaurus-swap into new flat words.
3. **Delete scaffolding** — "It's worth noting", "When it comes to", "In conclusion", reflex transitions, self-narration.
4. **Cut hedges, commit** — make the specific claim; keep a hedge only where the uncertainty is real.
5. **Concrete over abstract** — surface the specifics already present; foreground the actual point. **Never invent facts, numbers, sources, or anecdotes** to add texture (hard constraint #1).
6. **Break repetition** — at most one antithesis ("not just X, it's Y") and one rule-of-three per piece; restore "is" for copula-avoidance.
7. **Tidy punctuation for the reader** — thin em-dashes (don't zero them), normalise quotes/headings/bolding to the document — but remember this tier alone doesn't fool a detector.

Preserve meaning exactly. Stay in register (constraint #4: professional, never casual). Don't introduce errors.

## Phase 4 — Litmus self-assessment (the bar this skill is held to)

This is the test that defines success. Read your output **fresh, as if you'd never seen it**, and answer one question honestly:

> *If someone handed me this paragraph and asked "was this written by an AI?", what would I say?*

- If your honest answer is **"probably not"** or **"no"** → it passes.
- If it's **"probably"** or **"likely yes"** → it fails. Identify which tells remain (almost always: cadence still too uniform, a flagged word survived, or it still hedges with no stance), and **rewrite again**. Iterate until it passes.

You wrote the draft, so your gut check is biased toward "looks fine". Don't grade on vibe: go line by line through the checklist in `ai-tells.md` section 0 and fix every hit, then ask the litmus question.

Be a tough grader. The failure mode is declaring victory while the text still has a "Here's where it stands", a colon reveal, or a parenthetical the reader didn't need. When you report to the user, state your verdict explicitly: *"Self-assessment: probably not AI-written — [one line on why]."* If you genuinely can't get a passage past the bar without fabricating specifics it doesn't contain, say so rather than inventing them.

## Phase 5 — Deliver

Output the rewritten text. If editing a file, write it back (or show a diff). Offer a brief **change summary** (what was cut/changed and why) only if useful — the user usually wants the clean text, not a lecture. Lead with the result.

## Rules
- **Read `ai-tells.md` first.** It carries the depth.
- **Meaning is sacred; never fabricate.** Use only specifics already in the source. Detectability is a smaller sin than invention.
- **Professional, not casual.** Humanity comes from specificity, stance, and rhythm — not slang, hype, or emoji.
- **Cadence matters, but don't perform it.** Fix sentence-length uniformity, without manufactured fragments.
- **For a message the user sends, length is king.** Most AI-sounding drafts are simply too long and too complete. Cut first.
- **Run the litmus honestly, every time, and iterate.** "Probably not AI" is the pass bar; grade like a skeptic.
- **Match the document.** Register, contractions, quotes, spelling, headings.
