"""The run's Council roster reaches the sessions that run the Council (2026-12-12).

Before this, --council-roster only changed the Phase 4 log banner: phase4.md
named the default roster and the in-session semantic-check steps read the
config file or the default. Found in the haiku-reqdoc study's D8 runs
(Codex, gpt-6-sol, sandboxed): see docs/design/QPB_v1.6.2_Implementation_Plan.md.
"""
import argparse
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from bin import council_config
from bin import council_semantic_check as csc
from bin import run_playbook


def _args(roster, model=None):
    return argparse.Namespace(council_roster=roster, model=model)


class SeatIdTests(unittest.TestCase):
    def test_mixed_roster(self):
        self.assertEqual(council_config.seat_ids(["a", "b", "a"]), ("a-seat1", "b", "a-seat2"))

    def test_collision_is_an_error(self):
        with self.assertRaises(ValueError):
            council_config.seat_ids(["m", "m", "m-seat1"])


class RunRosterTests(unittest.TestCase):
    def test_recorded_roster_and_note(self):
        with tempfile.TemporaryDirectory() as d:
            with contextlib.redirect_stderr(io.StringIO()):
                models = run_playbook._write_council_roster(Path(d), _args("gpt-x,gpt-x,gpt-x", "gpt-x"))
            self.assertEqual(models, ("gpt-x",) * 3)
            seats = ("gpt-x-seat1", "gpt-x-seat2", "gpt-x-seat3")
            self.assertEqual(council_config.council_members(Path(d)), seats)
            note = council_config.run_roster_note(Path(d))
            self.assertIn("gpt-x-seat2 (gpt-x)", note)
            self.assertIn("This session is running gpt-x.", note)

    def test_distinct_roster_has_no_note(self):
        with tempfile.TemporaryDirectory() as d:
            with contextlib.redirect_stderr(io.StringIO()):
                run_playbook._write_council_roster(Path(d), _args("a,b,c"))
            self.assertEqual(council_config.council_members(Path(d)), ("a", "b", "c"))
            self.assertEqual(council_config.run_roster_note(Path(d)), "")

    def test_note_only_for_one_model_matching_the_session(self):
        self.assertEqual(council_config.seat_note(["a", "a", "b"]), "")
        self.assertEqual(council_config.seat_note(["a", "a", "a"], "b"), "")
        note = council_config.seat_note(["a", "a", "a"], "a")
        self.assertIn("own sub-agent", note)
        self.assertIn("Complete every seat", note)

    def test_note_says_how_each_harness_starts_a_seat(self):
        note = council_config.seat_note(["a", "a", "a"], "a")
        self.assertIn("Codex or Claude Code, leave its model unset", note)
        self.assertIn("In GitHub Copilot CLI an unset model can mean a different one, so set it to a exactly", note)
        self.assertIn("so it inherits this session's model", note)
        self.assertIn("Never pick another model", note)
        self.assertNotIn("of that model", note)
        grouped = run_playbook._build_group_prompt(["3", "4"], True, council_roster=["a"] * 3, session_model="a")
        self.assertIn("leave its model unset", grouped)
        # Without --model the session's model is unknown, so don't say to inherit it.
        self.assertNotIn("unset", council_config.seat_note(["a", "a", "a"]))

    def test_bare_next_iteration_keeps_a_recorded_seat_roster(self):
        with tempfile.TemporaryDirectory() as d:
            with contextlib.redirect_stderr(io.StringIO()):
                run_playbook._write_council_roster(Path(d), _args("gpt-x,gpt-x,gpt-x", "gpt-x"))
                note = run_playbook._iteration_council_note(Path(d), _args(None, "gpt-x"))
            self.assertIn("gpt-x-seat1", note)
            self.assertEqual(council_config.council_members(Path(d))[0], "gpt-x-seat1")

    def test_next_iteration_on_another_model_does_not_say_to_inherit(self):
        with tempfile.TemporaryDirectory() as d:
            with contextlib.redirect_stderr(io.StringIO()):
                run_playbook._write_council_roster(Path(d), _args("gpt-x,gpt-x,gpt-x", "gpt-x"))
                for model in (None, "other"):
                    note = run_playbook._iteration_council_note(Path(d), _args(None, model))
                    self.assertIn("gpt-x-seat1 (gpt-x)", note)
                    self.assertNotIn("unset", note)
                    self.assertNotIn("This session is running", note)
                    self.assertEqual(council_config.run_roster_note(Path(d)), note)
                self.assertIn("unset", run_playbook._iteration_council_note(Path(d), _args(None, "gpt-x")))

    def test_mismatched_run_gets_no_note_in_iterations(self):
        with tempfile.TemporaryDirectory() as d:
            with contextlib.redirect_stderr(io.StringIO()):
                run_playbook._write_council_roster(Path(d), _args("gpt-x,gpt-x,gpt-x", "other"))
                self.assertEqual(run_playbook._iteration_council_note(Path(d), _args(None, "other")), "")

    def test_colliding_roster_is_rejected_at_parse_time(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                run_playbook.parse_args(["--codex", "--council-roster", "m,m,m-seat1", "."])

    def test_no_recorded_roster_falls_back(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(council_config.council_members(Path(d)), council_config.council_members())


class WorkerCommandTests(unittest.TestCase):
    def test_worker_command_forwards_the_roster(self):
        args = run_playbook.parse_args(["--codex", "--model", "gpt-x", "--council-roster", "gpt-x,gpt-x,gpt-x", "--full-run", "."])
        cmd = run_playbook.build_worker_command(args, ".")
        i = cmd.index("--council-roster")
        self.assertEqual(cmd[i + 1], "gpt-x,gpt-x,gpt-x")


class PromptTests(unittest.TestCase):
    def test_default_phase4_is_the_literal_file(self):
        text = run_playbook.phase4_prompt()
        self.assertNotIn("{council", text)
        self.assertNotIn("Council for this run", text)
        self.assertIn("semantic-check assemble .", text)

    def test_repeated_model_gets_seat_note_before_part_a(self):
        text = run_playbook.phase4_prompt(["gpt-x"] * 3, "gpt-x")
        self.assertLess(text.index("Council for this run"), text.index("Part A — spec audit:"))

    def test_group_prompt_passes_the_roster(self):
        text = run_playbook._build_group_prompt(["3", "4"], True, council_roster=["gpt-x"] * 3)
        self.assertIn("gpt-x-seat3", text)

    def test_iteration_prompt_carries_the_note(self):
        text = run_playbook.iteration_prompt("gap", council_note="NOTE-XYZ")
        self.assertIn("NOTE-XYZ", text)
        self.assertNotIn("Council (spec audit", run_playbook.iteration_prompt("gap"))


class AssembleDefaultMembersTests(unittest.TestCase):
    def test_assemble_without_members_reads_roster_responses(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            with contextlib.redirect_stderr(io.StringIO()):
                run_playbook._write_council_roster(repo, _args("gpt-x,gpt-x,gpt-x"))
            resp = repo / "quality" / "council_semantic_check_responses"
            resp.mkdir(parents=True)
            for s in council_config.council_members(repo):
                (resp / f"{s}.json").write_text("[]")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                rc = csc._assemble_main([str(repo)])
            self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
