"""council_config.py — stable reviewer identifiers for the Council of Three.

The Council-of-Three is three independent AI reviewers. Their identifier
strings flow into two places:

  1. The semantic-check prompts (Phase 6) — each reviewer sees their own
     prompt with their identifier embedded.
  2. The `reviewer` field in each `citation_semantic_check.json` review
     entry (schemas.md §9.2) — the gate's majority-overreaches rule
     groups reviews by this field (§10 invariant #17). A typo silently
     becomes a fourth reviewer and breaks the 2-of-3 vote.

This module is the single source of truth. Callers MUST import the
canonical tuple instead of hardcoding the strings at call sites.
Introducing a new reviewer is a one-line change here.
"""

from __future__ import annotations

import sys

# Phase 6 launch roster. Stable across the Council's review entries in one
# run and across runs. If a reviewer is swapped (different model version,
# different provider), assign the new identifier here rather than mutating
# an existing one — historical archives reference these strings verbatim.
#
# v1.5.7 Phase 6a: swap to current roster. Prior roster (claude-opus-4.7,
# gpt-5.4, gemini-2.5-pro) preserved verbatim in archived Council
# responses and historical synthesis docs; only the active launch
# identifiers change here. Swap rationale:
#   - claude-opus-4.7: retained (no change).
#   - gpt-5.4 → gpt-5.5: vendor's current production model identifier.
#   - gemini-2.5-pro → claude-sonnet-4.6: Council resilience — the
#     Copilot CLI silently dropped gemini-2.5-pro support during the
#     v1.5.6 sweep (see QPB_v1.5.7_Design.md "Council resilience gap";
#     this happened under the deprecated `gh copilot` extension and
#     persists under the new standalone `copilot` CLI per 089f);
#     claude-sonnet-4.6 is reliably available across the same runner
#     set.
DEFAULT_COUNCIL_MEMBERS: tuple[str, ...] = (
    "claude-opus-4.7",
    "gpt-5.5",
    "claude-sonnet-4.6",
)


# Per-run roster (2026-12-12). The runner writes the roster it resolved
# (--council-roster flag, then config file, then default) to
# quality/council_roster.json before Phase 4, so the in-session
# `semantic-check plan` and `assemble` steps use the same roster the
# operator chose. Before this, --council-roster only changed the Phase 4
# log banner: the session read the config file (unreachable from a
# sandboxed session) or the default roster.
ROSTER_FILE = "council_roster.json"


def seat_ids(models) -> tuple[str, ...]:
    """Distinct Council member identifiers for a roster.

    A roster that repeats a model (for example three gpt-6-sol seats) gets
    numbered identifiers (gpt-6-sol-seat1, gpt-6-sol-seat2, gpt-6-sol-seat3),
    because the identifiers name the per-member prompt and response files
    and the gate groups votes by them. Models that appear once keep their
    own name. Raises ValueError if the identifiers would still collide.
    """
    models = [m.strip() for m in models if m and m.strip()]
    seen: dict = {}
    out = []
    for m in models:
        if models.count(m) > 1:
            seen[m] = seen.get(m, 0) + 1
            out.append(f"{m}-seat{seen[m]}")
        else:
            out.append(m)
    if len({s.lower() for s in out}) != len(out):
        raise ValueError(f"Council seat identifiers collide: {out}")
    return tuple(out)


def _read_roster_file(repo_dir):
    import json
    from pathlib import Path

    path = Path(repo_dir) / "quality" / ROSTER_FILE
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print(f"WARN: {path} is unreadable; ignoring it.", file=sys.stderr)
        return None
    members = data.get("members") if isinstance(data, dict) else None
    if (
        not isinstance(members, list)
        or not members
        or not all(isinstance(m, str) and m.strip() for m in members)
        or len(set(members)) != len(members)
    ):
        print(f"WARN: {path} has no valid members list; ignoring it.", file=sys.stderr)
        return None
    return data


def run_roster(repo_dir) -> "tuple[str, ...] | None":
    """The roster the runner recorded for this run, or None."""
    data = _read_roster_file(repo_dir)
    return tuple(m.strip() for m in data["members"]) if data else None


def run_roster_note(repo_dir) -> str:
    """The seat instructions the runner recorded for this run ('' if none)."""
    data = _read_roster_file(repo_dir)
    note = data.get("note", "") if data else ""
    return note if isinstance(note, str) else ""


def seat_note(models, session_model=None) -> str:
    """Instructions for a roster that repeats a model ('' otherwise).

    Without them, a session told to consult a Council it can't reach has
    improvised: one session wrote every seat itself, one sent seats to other
    models, one declared the Council unavailable and stopped.
    """
    models = [m.strip() for m in models if m and m.strip()]
    # Only for a roster whose seats all use one model, and only when the
    # session is that model or unknown; other rosters keep the plain prompt.
    if len(models) < 2 or len(set(models)) != 1:
        return ""
    if session_model and session_model != models[0]:
        return ""
    seats = seat_ids(models)
    pairs = ", ".join(f"{s} ({m})" for s, m in zip(seats, models))
    lines = [
        f"Council for this run (quality/{ROSTER_FILE}): {pairs}.",
        "For this run, this list replaces every instruction in SKILL.md, "
        "references/spec_audit.md and quality/RUN_SPEC_AUDIT.md to use three "
        "different models, tools or vendors.",
        "Each seat is run by the model named for it and by no other model: "
        "never send a seat to a different model, CLI or API.",
        # With a known session model, "of that model" reads as a request to
        # name one in the spawn call; the sentence below says how instead.
        f"Run each seat in its own sub-agent{'' if session_model else ' of that model'}: a fresh context "
        "that gets only that seat's prompt and the files it needs. Don't write "
        "any seat's report or response in this session's own context. If you "
        "can't start such a sub-agent, stop Phase 4 and report that instead.",
        "Complete every seat and record each one under its seat id in Council "
        "Status. Don't record a seat as unavailable because the other seats "
        "use the same model.",
    ]
    if session_model:
        # Codex and Claude Code sub-agents inherit an unset model; Copilot's
        # built-in agents have their own defaults, so there it must be named.
        lines.append(
            f"This session is running {session_model}. When you start a seat's "
            "sub-agent in Codex or Claude Code, leave its model unset so it "
            "inherits this session's model. In GitHub Copilot CLI an unset model "
            f"can mean a different one, so set it to {session_model} exactly. "
            "Never pick another model from the sub-agent tool's list."
        )
    lines.append(
        "Part A: for each seat in turn, have a sub-agent for that seat write "
        "its auditor report to "
        "quality/spec_audits/YYYY-MM-DD-auditor-<seat id>.md, finishing it "
        "before starting the next seat and without giving it another seat's "
        "report; then do the triage. Part B, after the triage: for each seat "
        "in turn, have a new sub-agent for that seat write its response to "
        "quality/council_semantic_check_responses/<seat id>.json from that "
        "seat's prompt file, finishing it before starting the next seat."
    )
    return "\n".join(lines)


def council_members(repo_dir=None) -> tuple[str, ...]:
    """Return the active Council roster.

    When ``repo_dir`` is given and the runner recorded a roster for the run
    in ``quality/council_roster.json``, that roster wins (2026-12-12).

    Resolution (v1.5.7 D6 6c, instruction 052 / ship-blocker A-9):
      1. The ``council_members`` key in the per-operator config file
         (``$XDG_CONFIG_HOME/qpb/config.json`` then ``~/.qpb/config.json``,
         resolved by ``qpb_config.load_config()``) — when present and a
         non-empty list of non-empty strings, validate via
         ``qpb_config.validate_roster()`` (unknown identifiers emit a
         non-fatal stderr warning per that function's existing contract)
         and use it as the roster.
      2. ``DEFAULT_COUNCIL_MEMBERS`` — the canonical hardcoded fallback.

    Every caller that asks "who is on the Council right now?" routes
    through here (the Phase 6 dispatch in ``council_semantic_check.py``
    and the Phase 4 banner in ``run_playbook.py``), so this is the single
    seam where the adopter override takes effect. ``qpb_config.load_config()``
    stays a pure persistence read; the default/validation resolution is a
    consumer concern and lives here (matches QPB_v1.5.7_Design.md:409 — the
    banner reads this function "dynamically").

    Failure modes fall through to (2) WITHOUT crashing the runner:
      - ``qpb_config`` is unavailable (minimal install / isolated fixture).
      - No config file exists, or it lacks the ``council_members`` key.
      - ``council_members`` is malformed (not a list, empty list, or
        contains a non-string / blank entry): emit a one-line stderr
        warning and fall back to ``DEFAULT_COUNCIL_MEMBERS``. An adopter
        who wants to clear the override should ``qpb config unset
        council_members`` rather than write an empty list.
    """
    if repo_dir is not None:
        recorded = run_roster(repo_dir)
        if recorded:
            return recorded

    # Soft-import keeps council_config import-time-safe for callers that
    # don't ship qpb_config (mirrors the dual-import convention used for
    # council_config itself in council_semantic_check.py).
    try:
        from . import qpb_config
    except ImportError:
        try:
            import qpb_config  # type: ignore[no-redef]
        except ImportError:
            return DEFAULT_COUNCIL_MEMBERS

    cfg = qpb_config.load_config()
    if not cfg:
        return DEFAULT_COUNCIL_MEMBERS
    raw = cfg.get("council_members")
    if raw is None:
        return DEFAULT_COUNCIL_MEMBERS
    if (
        not isinstance(raw, list)
        or not raw
        or not all(isinstance(m, str) and m.strip() for m in raw)
    ):
        print(
            "WARN: ~/.qpb/config.json council_members is malformed (must "
            "be a non-empty list of non-empty strings); falling back to "
            f"defaults {DEFAULT_COUNCIL_MEMBERS}.",
            file=sys.stderr,
        )
        return DEFAULT_COUNCIL_MEMBERS

    members = tuple(m.strip() for m in raw)
    for warning in qpb_config.validate_roster(members):
        print(f"WARN: {warning}", file=sys.stderr)
    return members


# v1.5.7 089x: every bin/*.py is safe + self-describing on no-args.
if __name__ == "__main__":
    try:
        from bin._purpose import print_purpose as _print_purpose
    except ImportError:
        from _purpose import print_purpose as _print_purpose  # type: ignore[no-redef]
    _print_purpose(
        name='council_config',
        summary=(
            "Stable reviewer identifiers and model defaults for the "
            "Council of Three (Phase 6 gate reviewers). "
        ),
        role=(
            "Imported by run_playbook.py during Phase 6 setup; the "
            "reviewer-identity values are read by the Council "
            "orchestrator to map verdicts back to roles. "
        ),
        kind="library",
    )
    import sys as _sys
    _sys.exit(0)
