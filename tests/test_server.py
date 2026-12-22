"""Tests that run no tool: each command is only read. python3 -m unittest discover tests"""

import importlib.util
import os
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


class Registry(unittest.TestCase):
    def test_every_tool_in_the_list_can_be_called(self):
        with patch.object(server, "run_cmd", side_effect=lambda cmd, timeout=120: {"command": cmd}), \
                patch.object(server, "generate_report", return_value={}):
            for name in server.TOOLS:
                self.assertNotIn("Unknown tool", str(server.KaliMCPHandler.execute_tool(None, name, {})), name)


if __name__ == "__main__":
    sys.exit(unittest.main())
