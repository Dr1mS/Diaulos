"""agy CLI conversations without a process, against tests/fakes/agy: listing from agy's
index, delivery with agy -p through cli-run, and agy:new-cli. Not on Windows (the fake agy
is a Python script found through PATH)."""
import json
import os
import subprocess
import time
import unittest

from helpers import BRIDGE, FAKES, WINDOWS, BridgeTest, wait_for, write_index


def cid(n):
    return f"{n:08x}-1111-4000-8000-{n:012x}"


OLD, ANCIENT, SUB = cid(1), cid(2), cid(3)


@unittest.skipIf(WINDOWS, "the fake agy is a script run through PATH")
class CliTest(BridgeTest):

    def setUp(self):
        super().setUp()
        self.agy_log = os.path.join(self.tmp, "agy.jsonl")
        self.env.update(PATH=FAKES + os.pathsep + self.env.get("PATH", ""), FAKE_AGY_LOG=self.agy_log,
                        BRIDGE=BRIDGE)
        self.spaced = os.path.join(self.tmp, "with space")
        self.other = os.path.join(self.tmp, "other")
        for folder in (self.spaced, self.other):
            os.makedirs(folder)
        write_index(os.path.join(self.home, ".gemini", "antigravity-cli", "conversation_summaries.db"), [
            {"id": OLD, "title": "Old CLI", "days": 2, "workspace": self.spaced},
            {"id": ANCIENT, "title": "Ancient CLI", "days": 100, "workspace": self.other},
            {"id": SUB, "title": "Sub", "days": 1, "workspace": self.other, "depth": 1},
        ])

    def agy_runs(self):
        try:
            with open(self.agy_log, encoding="utf-8") as f:
                return [json.loads(line) for line in f]
        except OSError:
            return []

    def test_sleeping_conversations_are_listed_by_age(self):
        listed = self.listing()
        self.assertIn('"Old CLI"', listed)
        self.assertIn("agy CLI, no process: wakes with agy -p", listed)
        self.assertNotIn("Ancient CLI", listed)
        everything = self.listing("--all")
        self.assertIn("Ancient CLI", everything)
        self.assertNotIn('"Sub"', everything, "a subagent is listed")

    def test_messages_wake_a_sleeping_conversation_in_one_turn(self):
        # Said as it was before the send: cli-run, started by it, takes the relay's place at once.
        self.assertIn(f"to agy:{OLD} (in its inbox; agy CLI, no process: wakes with agy -p)",
                      self.send("agy:Old CLI", "first").stdout)
        self.send(f"agy:{OLD[:8]}", "second")
        pong = self.wait_inbox("claude")
        self.assertTrue(pong and pong[0]["from"] == f"agy:{OLD}", pong)
        runs = self.agy_runs()
        self.assertEqual(len(runs), 1, "two messages sent together must go in one turn")
        self.assertEqual(runs[0], {"cwd": self.spaced, "conversation": OLD, "resume": True, "messages": 2})
        # The answer comes during the agy run; cli-run logs "delivered" once agy has exited.
        self.assertTrue(wait_for(lambda: "delivered" in (self.state(f"cli-{OLD}.log") or ""), 10),
                        self.state(f"cli-{OLD}.log"))
        self.assertTrue(wait_for(lambda: self.peer(f"agy:{OLD}").get("relay_pid") is None, 10),
                        "cli-run must step aside when done")

    def test_a_reused_pid_does_not_block_the_wake(self):
        self.listing()  # registers the conversation
        other = subprocess.Popen(["sleep", "120"])
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        path = os.path.join(self.bridge_home, "peers", f"agy-{OLD}.json")
        with open(path, encoding="utf-8") as f:
            entry = json.load(f)
        entry.pop("recorded", None)  # as the older version left it, before the reboot
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dict(entry, relay_pid=other.pid, agy_pid=other.pid, last_seen=time.time() - 3600), f)
        self.send(f"agy:{OLD}", "wake up")
        self.assertTrue(self.wait_inbox("claude"), self.state(f"cli-{OLD}.log"))
        self.assertEqual(len(self.agy_runs()), 1)

    def test_an_exact_title_reaches_an_old_conversation(self):
        self.send("agy:Ancient CLI", "still there?")
        self.assertTrue(self.wait_inbox("claude"), "no answer")
        self.assertEqual(self.agy_runs()[0]["conversation"], ANCIENT)
        self.assertEqual(self.agy_runs()[0]["cwd"], self.other)

    def test_new_cli_session_with_a_name(self):
        self.send("agy:new-cli@builder", "build it", "claude", "--workspace", self.other)
        replies = self.wait_inbox("claude", count=2)
        self.assertEqual(len(replies), 2, replies)
        note = next(m for m in replies if m["body"].startswith("[bridge"))
        new = note["from"].split(":", 1)[1]
        self.assertIn("agy:builder", note["body"])
        self.assertEqual(self.agy_runs()[0], {"cwd": self.other, "conversation": new, "resume": False, "messages": 1})
        self.assertIn("builder", self.listing())

        self.send("agy:builder", "again")
        self.assertTrue(self.wait_inbox("claude"), "no answer through the alias")
        self.assertTrue(wait_for(lambda: len(self.agy_runs()) == 2, 10))
        self.assertEqual(self.agy_runs()[1]["conversation"], new)
        self.assertTrue(self.agy_runs()[1]["resume"])

    def test_new_cli_defaults_to_the_sender_directory(self):
        proc = self.bridge("send", "agy:new-cli", "here", "--from", "claude", env={}, check=True)
        self.assertIn("to agy:new-cli (queued; starts a new conversation)", proc.stdout)
        self.assertTrue(self.wait_inbox("claude", count=2))
        self.assertEqual(self.agy_runs()[0]["cwd"], os.getcwd())

    def test_invalid_requests_are_refused(self):
        bad_name = self.send("agy:new-cli@bad name", "x", check=False)
        self.assertIn("letters, digits", bad_name.stderr)
        missing = self.send("agy:new-cli", "x", "claude", "--workspace", os.path.join(self.tmp, "nope"), check=False)
        self.assertIn("no such directory", missing.stderr)
        misplaced = self.send("agy:Old CLI", "x", "claude", "--workspace", self.other, check=False)
        self.assertIn("--workspace only applies", misplaced.stderr)
        self.assertEqual(self.agy_runs(), [])


if __name__ == "__main__":
    unittest.main()
