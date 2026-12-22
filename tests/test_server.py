"""Tests that run no tool: each command is only read. python3 -m unittest discover tests"""

import html
import importlib.util
import os
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

SERVER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "kalimcp_server.py")


def load():
    """The server makes its results folder when it is read, so it is read from an empty one."""
    before = os.getcwd()
    with tempfile.TemporaryDirectory() as folder:
        os.chdir(folder)
        try:
            spec = importlib.util.spec_from_file_location("kalimcp_server", SERVER)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        finally:
            os.chdir(before)
    return module


server = load()


def call(name, **arguments):
    with patch.object(server, "run_cmd", side_effect=lambda cmd, timeout=120: {"command": cmd}):
        return server.KaliMCPHandler.execute_tool(None, name, arguments)


class Hydra(unittest.TestCase):
    def test_a_name_is_read_as_a_name(self):
        command = call("hydra_attack", target="192.168.56.10", service="ssh", user="admin", passlist="short.txt")["command"]
        self.assertEqual(command, "hydra -t 4 -w 5 -l admin -P short.txt 192.168.56.10 ssh")

    def test_a_file_of_names_has_its_own_argument(self):
        command = call("hydra_attack", target="192.168.56.10", service="ssh", userlist="names.txt", passlist="short.txt")["command"]
        self.assertEqual(command, "hydra -t 4 -w 5 -L names.txt -P short.txt 192.168.56.10 ssh")

    def test_the_list_of_tools_names_both(self):
        self.assertLessEqual({"user", "userlist", "passlist"}, set(server.TOOLS["hydra_attack"]["parameters"]))


class Ssh(unittest.TestCase):
    def test_a_password_is_not_promised_to_work(self):
        answer = call("ssh_connect", host="192.168.56.10", user="lab", password="lab")
        self.assertIn("cannot type a password", answer["note"])
        self.assertNotIn("sshpass", call("ssh_exec", session_id=answer["session_id"], command="id")["command"])

    def test_a_key_is_used(self):
        answer = call("ssh_connect", host="192.168.56.11", user="lab", key="lab.key")
        self.assertNotIn("password", answer["note"])
        self.assertEqual(call("ssh_exec", session_id=answer["session_id"], command="id -u")["command"],
                         "ssh -o StrictHostKeyChecking=no -p 22 -i lab.key lab@192.168.56.11 'id -u'")


class Page(unittest.TestCase):
    WORDS = {"target": "TARGET", "domain": "DOMAIN", "url": "URL", "query": "QUERY", "hash_value": "HASH", "hashfile": "FILE",
             "output": "FILE", "user": "NAME", "passlist": "PASSWORDS", "service": "SERVICE"}

    def test_the_commands_on_the_page_are_those_the_server_builds(self):
        with open(os.path.join(os.path.dirname(os.path.dirname(SERVER)), "docs", "index.html"), encoding="utf-8") as f:
            page = f.read()
        shown = re.findall(r"<dt>(\w+)</dt><dd>[^\n]*?<code>(.*?)</code></dd>", page)
        self.assertGreater(len(shown), 15)
        for name, code in shown:
            built = call(name, **{k: v for k, v in self.WORDS.items() if k in server.TOOLS[name]["parameters"]})["command"]
            built = re.sub(r"/usr/share/wordlists/(dirb/)?", "", built).split(" && ")[0].replace("'", '"')
            self.assertEqual(html.unescape(re.sub(r"<[^>]+>", "", code)), built, name)


class Report(unittest.TestCase):
    def test_one_finding_is_one_finding(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(server, "RESULTS_DIR", folder):
            for findings, words in (([], "0 findings"), ([{"severity": "HIGH"}], "1 finding:"), ([{"severity": "LOW"}] * 2, "2 findings")):
                self.assertIn(words, server.generate_report("10.10.10.5", findings)["executive_summary"])

    def test_the_whole_is_rated_by_the_worst_finding(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(server, "RESULTS_DIR", folder):
            for levels, rating in (([], "NONE"), (["INFO"], "INFO"), (["LOW", "MEDIUM"], "MEDIUM"), (["HIGH", "LOW"], "HIGH"), (["high"], "HIGH"), (["MEDIUM", "CRITICAL"], "CRITICAL")):
                report = server.generate_report("10.10.10.5", [{"severity": level} for level in levels])
                self.assertEqual(report["risk_rating"], rating, levels)
                self.assertEqual(sum(report["statistics"][k] for k in ("critical", "high", "medium", "low", "info")), len(levels))


class Registry(unittest.TestCase):
    def test_every_tool_in_the_list_can_be_called(self):
        with patch.object(server, "run_cmd", side_effect=lambda cmd, timeout=120: {"command": cmd}), \
                patch.object(server, "generate_report", return_value={}):
            for name in server.TOOLS:
                self.assertNotIn("Unknown tool", str(server.KaliMCPHandler.execute_tool(None, name, {})), name)


if __name__ == "__main__":
    sys.exit(unittest.main())
