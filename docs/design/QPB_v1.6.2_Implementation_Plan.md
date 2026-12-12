# Quality Playbook v1.6.2 — Implementation Plan (Precision)

*Companion to: `QPB_v1.6.2_Design.md`. Created 2026-10-20 by moving Track 2 (Phases 5 to 8), its risks, and three open backlog items out of `QPB_v1.6.1_Implementation_Plan.md`; the content below is moved verbatim except where marked. Phase numbering is kept (5, 6, 7, 8) so landed commits and cross-references stay valid. Inside the moved sections, "this release" and "v1.6.1" refer to the precision release, which is now v1.6.2.*

---

## Operating Principles

Carried unchanged from the v1.6.1 plan (`QPB_v1.6.1_Implementation_Plan.md`, "Operating Principles"), with the design doc for this release being `QPB_v1.6.2_Design.md`. New for this release: **v1.6.1 must be shipped before Phase 5 starts**, and this release runs the v1.6.0 and v1.6.1 fixture suites before merging.

---

# Track 2 — Precision (independent; parallelizable with Track 1)

## Phase 5 — Slice 3: NFR discovery + FP-audit core (Features A + B)

Carried from the 2026-05-24 plan in substance; Design §3-§4 are the spec.

- **Feature A:** `nfr_class` + mandatory `acceptance_criterion`/`verification_method` in `schemas.md` + manifests (backward-compatible; functional REQs unchanged). **Manifest record-shape divergence — resolved 2026-07-20: tolerate, do not normalize.** The three benchmark manifests carry three different record shapes while all declaring `schema_version: 1.5.8` (chi: `text`, no `title`; express: `title`/`tier`/`conditions_of_satisfaction`/`specificity`; virtio: `title`/`tier_label`/`source`/`formal_doc_refs`, no CoS). `nfr_class` and the mandatory NFR fields must be **additive and shape-tolerant** — read defensively, never assume a sibling field exists, never rewrite an existing record's shape. A normalization pass is out of scope for v1.6.0; derivation of core classes (security, reliability, performance) with evidence tracing; the grounding rule (advisory/CVE with no derived-NFR violation → `KNOWN-ISSUE`); categorization-tier state confirmed in code before extending (incl. the B-13 reconcile note); gate FAILs aspirational NFRs (mutation-bitten). NFR sections render into the Feature C architecture (or the pre-C render if Track 2 lands first — the render slot degrades gracefully in both directions).
- **Feature B:** the fresh-context FP-audit pass post-triage / pre-finalization; core rubric (reachability, applicability incl. CVE version-range, source-of-truth, requirements-traceability); security highest-scrutiny; verdicts CONFIRMED / DEMOTED / RECLASSIFIED-KNOWN-ISSUE / UNCERTAIN with preserved transcript; independence sealed and verified; the `confirmed-open (integration-harness-required)` disposition admissible only on FP-audit CONFIRM; new dispositions narrated via the 090v verdict-explanation framework.

Tests: gate tests for NFR fields; derivation fixture (OpenFGA contextual-tuple restriction → derived REQ-SEC with acceptance criterion); FP-audit fixtures (BUG-003 → DEMOTED, BUG-006 → DEMOTED/RECLASSIFIED, BUG-009 → RECLASSIFIED-KNOWN-ISSUE, BUG-001/002/004 → CONFIRMED); one non-security demotion fixture (generality).

Gate to Phase 6: fixtures green; independence verified (auditor demonstrably lacks skill/writeup context).

## Phase 6 — Slice 3 acceptance: the OpenFGA re-run

- Re-run Mode-A against the preserved OpenFGA fixture tree with NFR discovery + FP-audit active. **⚠ Resolve OD-5 (the HIGH-precision bar) before this gate.**
- Acceptance: BUG-003/006/009 cannot stand as confirmed HIGH; BUG-001/002/004 still surface; precision ≥ bar; no genuine finding suppressed. Run output + audit transcripts preserved as acceptance evidence.

## Phase 7 — Slice 4 breadth + precision Council

- Remaining NFR classes (usability, portability, maintainability, interop); full FP-audit rubric (design-intent, compensation, severity-justification); per-run precision metrics.
- **Nested 3×3 Council** (per `QPB_v1.6.0_Design.md` §13 item 4; this release's Council plan is `QPB_v1.6.2_Design.md` §7): NFR derivation testability, FP-audit independence (the fabrication-tell check), grounding rule, OpenFGA regression. Standard acceptance checks on responses (real source reads, three inner verdicts per outer file, convergence flags).

Gate: Council Ship within 3 cycles or HALT + recalibrate. **Track 2 complete.**

---

---

## Phase 8 — Release (both slices complete)

- Version stamps from the single version source (SKILL.md frontmatter per the v1.5.10 consolidation); channel package versions.
- README + CHANGELOG: framed as the precision release — NFR grounding and FP-audit precision, with the OpenFGA re-run as the headline. Restore 090j's framing to "mechanical backstop beneath Feature B," which is what OD-8 actually resolved (v1.6.0's notes describe it as that release's only precision guard, per the split).
- Whole-surface umbrella Council; then the standard close-out sequence per `DEVELOPMENT_PROCESS.md` (Andrew tags; scripted publish gates; verify-before-claiming on every remote ref).

---

## Risks and mitigations

Carried from the v1.6.0 plan, Track 2 items only:

- **FP-audit too aggressive / not actually fresh-context / cost** — carried unchanged from the 2026-05-24 plan (acceptance oracle protects recall; independence is a phase-gate item; scope starts at HIGH/MED if cost bites).
- **The render slot has been sitting unused since v1.6.0.** Feature C shipped `references/phase2_generation_guide.md`'s non-functional-sections slot as "absent until NFR derivation ships." Verify the slot still behaves as specified before building into it, rather than assuming a slot written months earlier still matches.

---

## Carried from v1.6.1, not built there

- **`submit-pr` (v1.6.1 Phase R2).** v1.6.1 shipped the in-skill path (R3), which generates `submit.sh`, `dup-search.sh` and `verify.sh` per bug. The standalone `submit-pr` (one bug per invocation, draft-only, `--dry-run` against an existing evidence folder) was not built. Decide whether it is still needed; the spec is `QPB_v1.6.1_Design.md` §2b.

## Backlog moved from v1.6.1 (2026-10-20)

Moved verbatim from the v1.6.1 plan's backlog. Two other items there are closed: the `AGENTS.md` circular gate dependency was fixed in v1.6.1 (a missing `AGENTS.md` is a WARN), and publish-on-tag is closed by `.github/workflows/publish.yml`, which publishes to PyPI and npm through OIDC when a GitHub Release is published (without the `bin/publish_*.py` scripts' TestPyPI phase and tag-is-ancestor pre-flight; the manual scripts remain for high-stakes releases).

- **End-of-Phase-2 must ALWAYS disclose the agent (Feature H) review in full AND present the opt-in human-interview offer.** *(Flagged 2026-07-26 from a sonnet chi run.)* Observed: the Phase 2 end-of-phase message surfaced *some* of the persona-pass disclosure but did **not** present the requirements-validation interview offer, even though `phase_prompts/phase2.md` designates it "its primary offer" and the interview is opt-in / never-auto-starts — so an operator who is never shown the offer cannot take it, and the human-in-the-loop pass silently never happens. This is a **compliance/robustness gap** (the model omitted a mandated end-of-phase element), not a defect in the interview itself. Fix candidates: strengthen the mandate in `phase2.md` / `references/phase2_generation_guide.md` / the State-P2 template in `references/what_just_happened.md` so the end-of-phase block MUST carry (a) the full `persona_review_disclosure(...)` result — every persona that ran, every change applied, where to read it — and (b) the interview offer text, together; and evaluate whether `validate_phase_artifacts`/the gate can assert their presence (hard to mechanically check a chat-output element, so at minimum a hardened prompt-level requirement, ideally a witness the operator can see). Root cause is the same class as the Phase-6 "operator chat carries the truth" guardrail — a mandated disclosure that a weak or hurried model can skip.

- **Observable auditor sessions: when Phase 4 spawns a `claude` CLI auditor, stream its output so the orchestrator can monitor it live.** *(Flagged 2026-07-26 from a sonnet chi Phase 4 run.)* Observed: the Phase 4 Council spawned `claude --print` and `gh copilot` as background subprocesses; `gh copilot` streamed a live transcript (254 lines, "currently reading requirements_manifest.json") while the `claude` CLI auditor showed **0 lines for 15+ minutes** because the `claude` CLI **buffers by default** — leaving the orchestrator unable to tell "working slowly on a large read-heavy prompt" from "hung / waiting on a login." Intent: use a streaming output mode so a spawned `claude` auditor is observable live. **CAVEAT — do not naively add `--output-format stream-json --verbose`:** the workspace Council notes document that `claude --output-format stream-json --verbose -p "$(cat large_prompt.md)"` **silently exits after the init event** on large prompts (bit instructions 182/183/186); the standing workaround was to *drop* stream-json and use default text output — which is exactly what produces the buffered/invisible behavior seen here. So this item is a real tension to resolve, not a one-liner: (1) first re-test whether the stream-json silent-exit-on-large-prompt bug still reproduces on the current `claude` CLI (it may be fixed since v1.5.7); (2) if fixed, adopt stream-json for auditor spawns; (3) if not, use an alternative that is still observable — smaller/chunked prompts (the bug is large-prompt-triggered), a heartbeat/progress witness the auditor writes, or preferring the **worker self-Council subagent protocol** (Protocol 1), which is natively observable and was introduced precisely to avoid the CLI's buffering/silent-exit failure modes.

- **Push the model to write the correct NOT_RUN disposition marker the first time, not a bare NOT_RUN the gate has to reject.** *(Flagged 2026-07-26 from the sonnet chi Phase 5/6 run.)* Observed: two genuinely-untestable bugs (BUG-010 doc-only, BUG-011 an unreachable defensive branch) were given bare `NOT_RUN` TDD receipts, and the Phase 6 gate correctly **FAILED** them: `NOT_RUN is only honest when the test-runner probe itself failed OR the green receipt documents a no-in-tree fix` — but `phase5_env.log` showed the runner was available, so a bare `NOT_RUN` is an improper disposition. The *analysis* was right (the bugs really are untestable), the *receipt* was wrong, and the executor's chat summary then softened the gate FAIL into "honest NOT_RUN" rather than reporting the gate's actual instruction. Fix candidate: strengthen the Phase 5 TDD / receipt-writing guidance so a genuinely-untestable-or-no-in-tree-fix bug gets the explicit marker (`no in-tree fix` / documented-unreachable, with the white-box evidence) in the green receipt at write time — turning a guaranteed gate FAIL into a clean pass. Root cause is the same "operator chat carries the truth" class again: an executor narrating a gate FAIL as benign.

## Found in the 2026-10-29 Javalin run (QPB 1.6.1, Fable 5.1, phases 1 and 2)

Reported by the run itself at the end of Phase 2 and worked around there, not patched.

- **Language detection rejects Kotlin tests in a Java-detected project.** The gate detected javalin/javalin as Java and rejected `.kt`, so the functional tests had to be written in Java although Javalin's own suite is Kotlin. A JVM project should accept either JVM language for generated tests, ideally the one the project's own tests use.
- **The persona merge expects `conditions_of_satisfaction` as a string.** The persona brief leaves the type open, and all four personas returned lists; the run normalised them in its own driver. Either the brief should specify the type or the merge should accept a list.
- **Persona "add" moves keep only title, conditions and citation.** The 14 requirements the personas added lost their other fields and had to be completed afterwards. The merge should carry every field of an added record.
- **The cardinality gate segments requirement blocks only on `### REQ-` headings.** Per-site use-case IDs in the trailing Use cases section were attributed to the last requirement, so the run rendered the variants without dotted IDs. The gate should stop a requirement's block at the next heading of the same or higher level.

## Found in the haiku-reqdoc study (2026-11-10)

- **Requirements must state required behavior on their own terms, never the state of the current code.** The haiku-reqdoc study hands QPB's REQUIREMENTS.md to independent code reviewers, and its screening found requirement text that tells a reader where the code is wrong without saying anything the code must do. Three kinds: (1) pointers to a sibling that already behaves correctly ("uses kfree_sensitive(), as nvmf_free_options() does"; "guard the shift against overflow, as nvme_mps_to_sectors() does"), which imply the other paths don't; (2) status words ("the lock that already serializes the parsed-key swap", a condition marked "(already true)"), which say what the code does or doesn't do today; (3) `Implementation note:` lines that name the faulty function or lines. None of these is a requirement: if the sibling function changed, the requirement would be the same. A requirements document that points at the defects can't be used to check the code independently, and it reads as an audit report rather than a specification. Fix candidates: in `phase_prompts/phase2.md` and `references/phase2_generation_guide.md`, require each requirement and condition to say what the code must do, with no reference to whether the current code does it, no "as X does" comparisons, and no "already"; move code-state observations (what currently meets or misses a requirement) to the review and bug artifacts, where they belong; keep `Implementation note:` out of REQUIREMENTS.md or confine it to a separate file; and consider a Phase 2 gate check that flags "already", "as .* does", "(already true)", "currently" and bug ids in REQUIREMENTS.md. Source: `Research/haiku-reqdoc-2026-11/add-nvme-host/screen/SCREENING-NOTES.md` and that study's DEVELOPMENT_CONTEXT.md.

## Found in the haiku-reqdoc study's D8 runs (2026-12-11 and 12, QPB 1.6.1, Codex CLI 0.171.0, gpt-6-sol)

- **`--council-roster` doesn't reach Phase 4.** The flag's help text says it overrides the Council roster, but in 1.6.1 it only changes the Phase 4 log banner (`run_playbook.py`, the `phase == "4"` block that calls `_active_council_roster(args)`). The Phase 4 prompt (`phase_prompts/phase4.md`) hard-codes the default roster ("bin/council_config.py: claude-opus-4.7, gpt-5.5, claude-sonnet-4.6") and the matching `semantic-check assemble --member` lines, and `semantic-check plan` builds its member list from `council_config.council_members()`, which reads `$XDG_CONFIG_HOME/qpb/config.json` or `~/.qpb/config.json` (both outside a sandboxed session's workspace), never the flag. So a run with `--codex --council-roster gpt-6-sol,gpt-6-sol,gpt-6-sol` is told to consult models it can't reach. Three gpt-6-sol runs on tomlkit handled that three different ways: one session wrote all three seats' audits and votes itself; one used Codex's `spawn_agent` to put the seats on gpt-6.2-sol, gpt-6.2-astra and gpt-6.1-terra; one reported the Council models unavailable, left Phase 4 unchecked in PROGRESS.md, and the Phase 5 entry gate aborted the run. Fix: pass the resolved roster into the Phase 4 prompt (both the roster sentence and the `--member` lines) and into `semantic-check plan` (an argument or environment variable the runner sets), so the roster the operator chose is the one the session is told to use. A roster that repeats one model needs distinct member names for the per-member prompt and response files (for example `gpt-6-sol-1`, `gpt-6-sol-2`, `gpt-6-sol-3`), and the prompt should say how to run seats when no other model is reachable (each seat in turn, in the same session, independently). Source: `Research/haiku-reqdoc-2026-11/matched-compute-2026-12/runs/_failed/tomlkit-qpb-1-subagents-20261212/` and `runs/tomlkit-qpb-1/` (session prompts and transcripts), RUN-CATALOGUE.md D8. **Status 2026-12-12: fix drafted in the working tree (not committed):** `run_playbook.py` writes the resolved roster to `quality/council_roster.json` and renders it into the Phase 4 prompt; `council_config.council_members(repo_dir)` and both `semantic-check` steps read that file first; `seat_ids()` numbers repeated models; `phase4.md` takes `{council_roster_text}`, `{council_assemble_members}` and `{council_seat_note}`; new tests in `bin/tests/test_council_roster_run.py`; the phase4 byte hash in `test_phase_prompts_externalized.py` updated.
- **The reference-doc ingest skips `cite/README.md`.** `reference_docs_ingest` skips every file named README.md (`test_readme_files_are_skipped` asserts it for `cite/README.md` too), which suits an adopter's notes file at the root of reference_docs/ but drops an upstream project README gathered into `cite/`. On cron-parser the Phase 1 model stopped to report it as a QPB defect. Consider skipping README.md only at the reference_docs root, or documenting that gathered READMEs need another name. The study renames them to `project-README.md`.

