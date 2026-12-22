"""The `claude` wrappers of install.sh --shell and install.ps1 -Shell: what the real claude gets.

A fake `claude` on PATH records its arguments. Claude Code's channel option takes a list, so
the wrapper must join its value with "=": after a space, a prompt that follows is swallowed
(seen with Claude Code 2.1.355).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from helpers import LINUX, ROOT, WINDOWS

INSTALL = os.path.join(ROOT, "install")
CHANNEL = "--dangerously-load-development-channels=server:agent-bridge"
SUBCOMMANDS = ("accept-program agents attach auth auto-mode daemon doctor gateway import install kill logs mcp plugin "
               "plugins project purge rc remote remote-control respawn rm sandbox setup-token stop ultrareview update "
               "upgrade").split()
WITH_CHANNEL = [[], ["fix the bug"], ["fix the bug", "--model", "opus"], ["--resume", "a b"], ["-c"], ["killer whales"]]
UNCHANGED = [["mcp", "list"], ["-p", "hello"], ["hello", "--print"], ["--version"], ["--help"],
             ["--channels", "server:other"], ["--channels=server:other"],
             ["--dangerously-load-development-channels", "server:other"]] + [[s] for s in SUBCOMMANDS]


def _read(name):
    with open(os.path.join(INSTALL, name), encoding="utf-8") as f:
        return f.read()


class WrapperTest(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="diaulos-wrapper-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.bin = os.path.join(self.tmp, "bin")
        os.makedirs(self.bin)
        self.log = os.path.join(self.tmp, "calls.jsonl")
        record = os.path.join(self.tmp, "record.py")
        with open(record, "w", encoding="utf-8") as f:
            f.write("import json, sys\nwith open(sys.argv[1], 'a', encoding='utf-8') as f:\n"
                    "    f.write(json.dumps(sys.argv[2:]) + '\\n')\n")
        if WINDOWS:
            with open(os.path.join(self.bin, "claude.cmd"), "w", encoding="oem") as f:
                f.write(f'@"{sys.executable}" "{record}" "{self.log}" %*\n')
        else:
            fake = os.path.join(self.bin, "claude")
            with open(fake, "w", encoding="utf-8") as f:
                f.write(f'#!/bin/sh\nexec "{sys.executable}" "{record}" "{self.log}" "$@"\n')
            os.chmod(fake, 0o755)
        self.env = dict(os.environ, PATH=self.bin + os.pathsep + os.environ["PATH"])
        self.env.pop("AGENT_BRIDGE_CHANNEL", None)

    def calls(self):
        with open(self.log, encoding="utf-8") as f:
            return [json.loads(line) for line in f]

    def check(self, run_all):
        """run_all(cases) runs the wrapper once per case, in order."""
        cases = WITH_CHANNEL + UNCHANGED
        run_all(cases)
        self.assertEqual(self.calls(), [[CHANNEL] + c for c in WITH_CHANNEL] + UNCHANGED)

    @unittest.skipUnless(LINUX, "bash wrapper")
    def test_bash(self):
        import shlex

        def run_all(cases):
            script = '. "$1"\n' + "\n".join("claude " + " ".join(map(shlex.quote, c)) for c in cases)
            subprocess.run(["/bin/bash", "-c", script, "x", os.path.join(INSTALL, "claude-channel.sh")],
                           env=self.env, timeout=60, check=True)
        self.check(run_all)

    @unittest.skipUnless(WINDOWS, "PowerShell wrapper")
    def test_powershell(self):
        def run_all(cases):
            quoted = [" ".join("'" + a.replace("'", "''") + "'" for a in c) for c in cases]
            script = f". '{os.path.join(INSTALL, 'claude-channel.ps1')}'\n" + "\n".join("claude " + q for q in quoted)
            path = os.path.join(self.tmp, "run.ps1")
            with open(path, "w", encoding="utf-8-sig") as f:
                f.write(script)
            subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", path],
                           env=self.env, timeout=120, check=True)
        self.check(run_all)

    @unittest.skipUnless(WINDOWS, "cmd wrapper")
    def test_cmd(self):
        def run_all(cases):
            path = os.path.join(self.tmp, "run.cmd")
            with open(path, "w", encoding="oem") as f:
                f.write("@echo off\n")
                for c in cases:
                    args = " ".join(f'"{a}"' if " " in a else a for a in c)
                    f.write(f'call "{os.path.join(INSTALL, "claude-channel.cmd")}" {args}\n')
            subprocess.run(["cmd.exe", "/d", "/c", path], env=self.env, timeout=120, check=True)
        self.check(run_all)

    def test_the_three_lists_are_the_same(self):
        cmd = re.search(r"for %%s in \(([^)]*)\)", _read("claude-channel.cmd")).group(1).split()
        sh = re.search(r"^ +(accept-program\|[^)]*)\)$", _read("claude-channel.sh"), re.M).group(1).split("|")
        ps1 = re.findall(r"'([^']+)'", re.search(r"\$subcommands = (.*?)\n    if", _read("claude-channel.ps1"), re.S).group(1))
        self.assertEqual(cmd, SUBCOMMANDS)
        self.assertEqual(sh, SUBCOMMANDS)
        self.assertEqual(ps1, SUBCOMMANDS)


if __name__ == "__main__":
    unittest.main()
