"""D1, on every OS: a Claude session is judged by its heartbeat, and a stopped or dead
session is never served by a sibling that only shares its address prefix.

Forms covered: a live session (listed), a killed session (pid gone), a session whose pid
now belongs to an unrelated live process or whose server froze (no beat for 3 periods),
a session closed by the program that started it (real process killed), entries written
before D1 (no `beat`), invalid `beat` values, `send` to a dead session, the prefix rule,
upper and lower case, the heartbeat itself and `_adopt_stale` after a long pause.

ReusedPidTest covers agy entries, which have no heartbeat: a pid that went to another process.
"""
import json
import os
import subprocess
import sys
import time
import unittest
import unittest.mock

from helpers import BRIDGE, WINDOWS, BridgeTest, wait_for

DEAD = 2 ** 22 + 12345  # above the default pid_max: no such process
ME = os.getpid()  # the only live pid these entries carry, besides a child this file starts itself
NOT_ONLINE = "n'est pas en ligne (session arrêtée ou morte) : le message n'a pas été livré."


class PeerFiles(BridgeTest):
    """Peer entries written by hand, so `last_seen` can be set in the past.

    helpers.BridgeTest kills, at cleanup, every pid found in peers/ except the test and its
    ancestors. These entries carry made-up pids, so they are removed first (cleanups run last
    in, first out): a pid written here is never signalled, whatever process holds it by then.
    """

    def setUp(self):
        super().setUp()
        self.addCleanup(self._forget_peers)

    def _forget_peers(self):
        folder = os.path.join(self.bridge_home, "peers")
        for name in os.listdir(folder) if os.path.isdir(folder) else []:
            os.remove(os.path.join(folder, name))

    def write_peer(self, address, age=0.0, **fields):
        folder = os.path.join(self.bridge_home, "peers")
        os.makedirs(folder, exist_ok=True)
        entry = {"address": address, "last_seen": time.time() - age, **fields}
        with open(os.path.join(folder, address.replace(":", "-") + ".json"), "w", encoding="utf-8") as f:
            json.dump(entry, f)

    def listed(self, address):
        return address in [p["address"] for p in self.b.peers("claude")]

    def channel(self, code, address="claude:channel-test"):
        """Run `code` with mcp_channel imported as `m`, in this test's homes; returns stdout.

        On Windows, mcp_channel takes as CLAUDE_PID the nearest claude.exe ancestor: the real
        Claude session that runs the tests. The child sets it to this test's pid before any
        code runs, so no entry ever names a process outside the test.
        """
        prelude = ("import sys; sys.path.insert(0, sys.argv[1]); import mcp_channel as m\n"
                   "m.CLAUDE_PID = int(sys.argv[2])\n")
        out = subprocess.run([sys.executable, "-c", prelude + code, os.path.dirname(BRIDGE), str(ME)], capture_output=True,
                             text=True, encoding="utf-8", env=dict(self.env, AGENT_BRIDGE_ADDRESS=address), timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout


class HeartbeatTest(PeerFiles):

    def setUp(self):
        super().setUp()
        self.b = self.load_bridge()

    def test_live_session_is_listed(self):
        self.write_peer("claude:alive", age=5, pid=os.getpid(), beat=60)
        self.write_peer("claude:late", age=170, pid=os.getpid(), beat=60)  # two beats late: still alive
        self.assertTrue(self.listed("claude:alive"))
        self.assertTrue(self.listed("claude:late"))
        self.assertIn("claude:alive", self.listing())

    def test_reused_pid_is_dropped_after_three_missed_beats(self):
        # The pid now belongs to an unrelated live process (this test): the beat says it is dead.
        self.write_peer("claude:ghost", age=600, pid=os.getpid(), beat=60)
        self.assertFalse(self.listed("claude:ghost"))
        self.assertNotIn("claude:ghost", self.listing())

    def test_frozen_server_is_dropped_past_180_seconds(self):
        # Claude still runs, its MCP server froze or crashed: no beat any more.
        self.write_peer("claude:frozen", age=181, pid=os.getpid(), beat=60)
        self.write_peer("claude:edge", age=179, pid=os.getpid(), beat=60)
        self.assertFalse(self.listed("claude:frozen"))
        self.assertTrue(self.listed("claude:edge"))

    def test_killed_session_with_a_dead_pid_is_dropped(self):
        self.write_peer("claude:killed", age=5, pid=DEAD, beat=60)  # the rule from before D1
        self.assertFalse(self.listed("claude:killed"))

    def test_session_closed_by_its_program_is_dropped(self):
        # zygos-app closes the terminal: the Claude process is killed, its entry stays on disk.
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        self.addCleanup(proc.kill)
        self.write_peer("claude:closed", age=0, pid=proc.pid, beat=60)
        self.assertTrue(self.listed("claude:closed"))
        proc.kill()
        proc.wait(10)
        self.assertTrue(wait_for(lambda: not self.listed("claude:closed"), 10), "closed session still listed")
        self.assertNotIn("claude:closed", self.listing())

    def test_entry_without_beat_is_held_to_60_seconds(self):
        # A server from before D1 refreshed its entry every 60 s too, without saying so. A live pid
        # is no proof: on 22 Dec. 2026, the pid of a session closed on 31 Oct. belonged to Firefox.
        self.write_peer("claude:old-server", age=170, pid=os.getpid())
        self.write_peer("claude:old-ghost", age=52 * 86400, pid=os.getpid())
        self.assertTrue(self.listed("claude:old-server"))
        self.assertFalse(self.listed("claude:old-ghost"))
        proc = self.send("claude:old-ghost", "hello", "ext:tester", check=False)
        self.assertNotEqual(proc.returncode, 0, "a message to a ghost would be lost")

    def test_invalid_beat_counts_as_60_seconds(self):
        for i, beat in enumerate(("x", 0, -60, True, None, [60])):
            with self.subTest(beat=beat):
                self.write_peer(f"claude:odd{i}", age=170, pid=os.getpid(), beat=beat)
                self.assertTrue(self.listed(f"claude:odd{i}"))
                self.write_peer(f"claude:odd{i}", age=600, pid=os.getpid(), beat=beat)
                self.assertFalse(self.listed(f"claude:odd{i}"))

    def test_other_kinds_without_beat_keep_the_pid_rule(self):
        # `watch ext:<name>` writes its entry once, when it starts.
        self.write_peer("ext:bot", age=600, pid=os.getpid())
        self.assertIn("ext:bot", [p["address"] for p in self.b.peers("ext")])

    def test_send_to_a_session_past_its_beats_is_refused(self):
        self.write_peer("claude:silent", age=600, pid=os.getpid(), beat=60)
        proc = self.send("claude:silent", "hello", "ext:tester", check=False)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("matches 0 live claude peers", proc.stderr)
        self.assertFalse(os.path.isdir(os.path.join(self.bridge_home, "inbox", "claude-silent")),
                         "a refused message must not be written")

    def test_heartbeat_writes_beat(self):
        out = self.channel("m.heartbeat('claude:hb'); print(m.CLAUDE_PID, m.BEAT_SECONDS)\n"
                           "import inspect; print('heartbeat(me)' in inspect.getsource(m.watch_inbox))")
        pid, period, wired = out.split()
        entry = self.peer("claude:hb")
        self.assertEqual(entry["beat"], 60)
        self.assertEqual(int(period), 60)
        self.assertEqual(entry["pid"], int(pid))
        self.assertEqual(entry["pid"], ME, "the entry must name this test, never the Claude session above it")
        self.assertEqual(wired, "True", "watch_inbox does not beat through heartbeat()")
        self.assertLess(time.time() - entry["last_seen"], 30)


class OldCodeTest(PeerFiles):

    def described(self, **fields):
        b = self.load_bridge()
        self.write_peer("claude:api", pid=ME, beat=60, **fields)
        return b.describe(b.peers("claude")[0])

    def test_an_entry_without_code_comes_from_an_older_version(self):
        self.assertIn("old bridge code", self.described())
        self.assertIn("old bridge code", self.described(code="0.4.0"))

    def test_an_unreadable_folder_is_not_called_old(self):
        self.assertNotIn("old bridge code", self.described(code={"folder": os.path.join(self.tmp, "gone"), "mark": "x"}))
        self.assertNotIn("old bridge code", self.described(code={"folder": os.path.dirname(BRIDGE), "mark": None}))

    def test_only_claude_sessions_are_marked(self):
        b = self.load_bridge()
        self.write_peer("ext:bot", pid=ME)
        self.assertNotIn("old bridge code", b.describe(b.peers("ext")[0]))


class ReusedPidTest(PeerFiles):
    """An agy entry names a relay or an agy that stopped, and another process now has its pid."""

    CID = "44444444-4444-4444-4444-444444444444"
    AGY = "agy:" + CID

    def setUp(self):
        super().setUp()
        self.b = self.load_bridge()
        # Just started, so it plays both parts: any program holding a reused pid, or a real relay.
        self.other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        self.addCleanup(self.other.wait)
        self.addCleanup(self.other.kill)

    def entry(self, age=0.0, **fields):
        self.write_peer(self.AGY, age=age, conversation=self.CID, workspace="/w", **fields)

    def found(self):
        return next((p for p in self.b.peers("agy") if p["address"] == self.AGY), None)

    def hook(self):
        out = self.bridge("agy-hook", "SessionStart", stdin=json.dumps({"conversationId": self.CID})).stdout
        return "ensure-relay" in out  # it asks for a relay, so it saw none

    def test_an_old_entry_does_not_come_back_under_a_reused_pid(self):
        for field in ("relay_pid", "agy_pid"):
            with self.subTest(field=field):
                self.entry(age=3600, **{"agy_pid": DEAD, field: self.other.pid})
                self.assertIsNone(self.found())
                self.assertNotEqual(self.send(self.AGY[:12], "x", check=False).returncode, 0)

    def test_a_hook_does_not_revive_it(self):
        """The hook refreshes last_seen, but it proves nothing about the relay."""
        self.entry(age=3600, relay_pid=self.other.pid)
        for _ in range(2):
            self.assertTrue(self.hook(), "the hook must ask for a relay")
            self.assertFalse(self.b._running(self.peer(self.AGY), "relay_pid"))

    def test_a_relay_started_before_the_update_stays_alive(self):
        self.entry(relay_pid=self.other.pid)  # as the older version writes it: no `recorded`
        self.assertTrue(self.found()["relay_alive"])
        self.assertFalse(self.hook(), "the hook must not ask for a second relay")
        self.assertTrue(self.found()["relay_alive"])

    def test_a_relay_of_the_older_version_may_replace_a_recorded_one(self):
        self.entry(relay_pid=self.other.pid, recorded={"relay_pid": [DEAD, time.time() - 3600, "x"]})
        self.assertTrue(self.found()["relay_alive"])

    def test_the_start_is_recorded_with_each_pid(self):
        self.b._update_peer(self.AGY, conversation=self.CID, relay_pid=self.other.pid)
        pid, _, start = self.peer(self.AGY)["recorded"]["relay_pid"]
        self.assertEqual((pid, start), (self.other.pid, self.b._started(self.other.pid)[0]))
        self.assertTrue(start)
        self.assertTrue(self.found()["relay_alive"])
        # Same pid, written a moment ago, but another start: another process.
        self.entry(relay_pid=self.other.pid, recorded={"relay_pid": [self.other.pid, time.time(), start + "0"]})
        self.assertFalse(self.found()["relay_alive"])
        self.b._update_peer(self.AGY, relay_pid=None)
        self.assertEqual(self.peer(self.AGY)["recorded"], {})

    def test_a_known_start_is_not_judged_by_the_clock(self):
        """A paused virtual machine, or a clock set forward, moves every deduced start time."""
        start = self.b._started(self.other.pid)[0]
        self.entry(age=3600, relay_pid=self.other.pid,
                   recorded={"relay_pid": [self.other.pid, time.time() - 3600, start]})
        self.assertTrue(self.found()["relay_alive"])

    def test_a_closed_cli_conversation_is_woken(self):
        started = []
        self.b._agy_bin = lambda: "agy"
        self.b._pending = lambda address: 1
        self.b._spawn_detached = lambda argv, log, env=None: started.append(argv[-2:])
        self.addCleanup(self.load_bridge)
        for field in ("relay_pid", "agy_pid"):
            self.entry(age=3600, cli=True, **{field: self.other.pid})
            self.b._wake_cli(self.AGY)
        self.assertEqual(started, [["cli-run", self.CID]] * 2)
        self.entry(cli=True, agy_pid=self.other.pid)  # really open: left to its own agy
        self.b._wake_cli(self.AGY)
        self.assertEqual(len(started), 2)

    @unittest.skipUnless(WINDOWS, "Windows only")
    def test_a_process_that_denies_access_is_not_ours(self):
        self.entry(relay_pid=self.other.pid)
        self.assertTrue(self.found()["relay_alive"], "precondition: the same entry, with access")
        # Simulated: an administrator, as on GitHub's machines, may open even the System process.
        denied = PermissionError(13, "Access is denied", None, 5)
        with unittest.mock.patch.object(self.b._winapi, "OpenProcess", side_effect=denied):
            self.assertTrue(self.b._alive(self.other.pid))
            self.assertFalse(self.found()["relay_alive"])

    def test_the_relay_never_loads_ctypes(self):
        """On Windows, agy can close the desktop of its relay: see _process_table."""
        code = ("import os, sys; sys.path.insert(0, sys.argv[1]); import bridge\n"
                "bridge._relay_loop = lambda me, agy_pid: (bridge._served(me, agy_pid), ('test', False))[1]\n"
                "bridge.agy_relay(['--agy-pid', sys.argv[2]])\n"
                "print('ctypes' in sys.modules, bridge._read_peer(sys.argv[3])['recorded'])")
        self.write_peer("agy:55555555-5555-5555-5555-555555555555", conversation="55555555-5555-5555-5555-555555555555",
                        agy_pid=self.other.pid, relay_pid=ME)
        env = dict(self.env, ANTIGRAVITY_LS_ADDRESS="x", ANTIGRAVITY_CSRF_TOKEN="x", ANTIGRAVITY_CONVERSATION_ID=self.CID)
        out = subprocess.run([sys.executable, "-c", code, os.path.dirname(BRIDGE), str(self.other.pid), self.AGY],
                             env=env, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("relay down: test", out.stdout)
        if WINDOWS:
            self.assertIn("False {", out.stdout)


class AdoptStaleTest(PeerFiles):
    """`_adopt_stale` reads every entry on disk: a /mcp reconnect after more than 180 s still
    retires the old name of this same Claude process (voie 1 of S18-LOT.md, D1)."""

    def setUp(self):
        super().setUp()
        self.b = self.load_bridge()

    def test_old_entry_past_its_beats_is_still_adopted(self):
        self.write_peer("claude:before", age=0, pid=os.getpid(), beat=60)
        self.send("claude:before", "waiting since before the reconnect", "ext:tester")
        self.write_peer("claude:before", age=600, pid=ME, beat=60, aliases=["claude:oldest"])
        self.assertFalse(self.listed("claude:before"), "precondition: peers() no longer lists it")
        out = self.channel("m._adopt_stale('claude:after'); print(sorted(m._aliases))",
                           address="claude:after")
        self.assertEqual(out.strip(), "['claude:before', 'claude:oldest']")
        self.assertFalse(os.path.exists(os.path.join(self.bridge_home, "peers", "claude-before.json")),
                         "the old entry must be removed")
        self.assertEqual([m["body"] for m in self.inbox("claude:after")], ["waiting since before the reconnect"])

    def test_dead_session_of_the_same_name_passes_no_alias(self):
        self.write_peer("claude:same", age=600, pid=DEAD, beat=60, aliases=["claude:someone-else"])
        out = self.channel("m._adopt_stale('claude:same'); print(sorted(m._aliases))",
                           address="claude:same")
        self.assertEqual(out.strip(), "[]")

    def test_reconnect_of_the_same_name_keeps_its_aliases(self):
        self.write_peer("claude:same", age=600, pid=ME, beat=60, aliases=["claude:earlier"])
        out = self.channel("m._adopt_stale('claude:same'); print(sorted(m._aliases))",
                           address="claude:same")
        self.assertEqual(out.strip(), "['claude:earlier']")


class PrefixFallbackTest(PeerFiles):
    """S18-D1-PREFIX.md: the prefix serves only a claude: address that is not known yet."""

    def setUp(self):
        super().setUp()
        self.b = self.load_bridge()
        self.write_peer("claude:gk-programmer-2", age=0, pid=os.getpid(), beat=60)

    def known(self, address):
        os.makedirs(os.path.join(self.bridge_home, "inbox", address.replace(":", "-")), exist_ok=True)

    def assert_refused(self, to):
        proc = self.send(to, "for the stopped role", "ext:tester", check=False)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(f"{to} {NOT_ONLINE}", proc.stderr)
        self.assertEqual(self.inbox("claude:gk-programmer-2"), [], "delivered to the sibling")

    def test_known_address_without_entry_is_refused(self):
        self.known("claude:gk-programmer")  # its inbox stays after stop-team removed its entry
        self.assert_refused("claude:gk-programmer")

    def test_known_address_with_a_dead_entry_is_refused(self):
        self.known("claude:gk-programmer")
        self.write_peer("claude:gk-programmer", age=5, pid=DEAD, beat=60)
        self.assert_refused("claude:gk-programmer")

    def test_known_address_past_its_beats_is_refused(self):
        self.known("claude:gk-programmer")
        self.write_peer("claude:gk-programmer", age=600, pid=os.getpid(), beat=60)
        self.assert_refused("claude:gk-programmer")

    def test_unknown_prefix_still_reaches_the_only_match(self):
        self.send("claude:gk-prog", "by prefix", "ext:tester")
        self.assertEqual([m["body"] for m in self.inbox("claude:gk-programmer-2")], ["by prefix"])

    def test_live_exact_address_wins_over_its_sibling(self):
        self.known("claude:gk-programmer")
        self.write_peer("claude:gk-programmer", age=0, pid=os.getpid(), beat=60)
        self.send("claude:gk-programmer", "exact", "ext:tester")
        self.assertEqual([m["body"] for m in self.inbox("claude:gk-programmer")], ["exact"])
        self.assertEqual(self.inbox("claude:gk-programmer-2"), [])

    def test_alias_of_a_live_session_still_reaches_it(self):
        self.known("claude:gk-before-rename")
        self.write_peer("claude:gk-renamed", age=0, pid=os.getpid(), beat=60, aliases=["claude:gk-before-rename"])
        self.send("claude:gk-before-rename", "old name", "ext:tester")
        self.assertEqual([m["body"] for m in self.inbox("claude:gk-renamed")], ["old name"])

    def test_other_kinds_are_unchanged(self):
        # ext: keeps its own refusal; the rule is for claude: only.
        self.known("ext:gk-bot")
        proc = self.send("ext:gk-bot", "hi", "claude", check=False)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("has no reader", proc.stderr)
        self.assertNotIn(NOT_ONLINE, proc.stderr)


class CaseTest(PeerFiles):
    """`claude:diaulos-test` reaches the session named `Diaulos-test`."""

    def setUp(self):
        super().setUp()
        self.b = self.load_bridge()
        self.write_peer("claude:Diaulos-test", age=0, pid=os.getpid(), beat=60, aliases=["claude:Before-1"])

    def bodies(self, address):
        return [m["body"] for m in self.inbox(address)]

    def test_another_case_reaches_the_session(self):
        for to in ("claude:diaulos-test", "claude:DIAULOS-TEST", "claude:before-1"):
            with self.subTest(to=to):
                self.assertIn("to claude:Diaulos-test (in its inbox; MCP channel: wakes on message)",
                              self.send(to, to, "ext:tester").stdout)
                self.assertEqual(self.bodies("claude:Diaulos-test"), [to])

    def test_another_case_reaches_a_session_that_already_has_an_inbox(self):
        # On Windows, claude-Diaulos-test and claude-diaulos-test are the same folder: the rule
        # for a known, stopped address must not refuse the live session.
        self.send("claude:Diaulos-test", "first", "ext:tester")
        self.send("claude:diaulos-test", "second", "ext:tester")
        self.assertEqual(self.bodies("claude:Diaulos-test"), ["first", "second"])

    @unittest.skipIf(WINDOWS, "both spellings are the same files on Windows")
    def test_the_exact_spelling_wins(self):
        self.write_peer("claude:diaulos-test", age=0, pid=os.getpid(), beat=60)
        self.send("claude:diaulos-test", "exact", "ext:tester")
        self.assertEqual(self.bodies("claude:diaulos-test"), ["exact"])
        self.assertEqual(self.bodies("claude:Diaulos-test"), [])
        proc = self.send("claude:DIAULOS-test", "which one?", "ext:tester", check=False)
        self.assertIn("matches 2 live claude peers", proc.stderr)

    @unittest.skipIf(WINDOWS, "both spellings are the same files on Windows")
    def test_a_stopped_session_is_not_served_by_another_case(self):
        os.makedirs(os.path.join(self.bridge_home, "inbox", "claude-diaulos-test"))
        proc = self.send("claude:diaulos-test", "for the stopped one", "ext:tester", check=False)
        self.assertIn(NOT_ONLINE, proc.stderr)
        self.assertEqual(self.bodies("claude:Diaulos-test"), [])

    def test_a_stopped_session_is_refused_in_any_case(self):
        self.send("claude:Diaulos-test", "before it stopped", "ext:tester")
        self.write_peer("claude:Diaulos-test", age=600, pid=os.getpid(), beat=60)
        for to in ("claude:Diaulos-test", "claude:diaulos-test"):
            with self.subTest(to=to):
                self.assertNotEqual(self.send(to, "too late", "ext:tester", check=False).returncode, 0)


class CleanupSafetyTest(PeerFiles):
    """helpers._kill_processes_of never signals the test or a process above it (séance 21: the
    Claude session that ran these tests was ended by its own cleanup)."""

    def setUp(self):
        super().setUp()
        self.b = self.load_bridge()

    def test_ancestors_are_spared_and_a_child_is_killed(self):
        import helpers
        spared = helpers._ancestors()
        # Checked before any signal is sent: if the parent were missing, the test stops here.
        self.assertIn(os.getpid(), spared)
        self.assertIn(os.getppid(), spared)
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        self.addCleanup(child.kill)
        self.write_peer("claude:parent", pid=os.getppid(), beat=60)
        self.write_peer("claude:child", pid=child.pid, beat=60)
        helpers._kill_processes_of(self.bridge_home)
        child.wait(10)
        self.assertIsNotNone(child.returncode, "the child named in peers/ must be killed")
        self.assertTrue(self.b._alive(os.getppid()), "the parent named in peers/ must be spared")
