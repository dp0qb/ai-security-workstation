import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import runner


class TestRunner(unittest.TestCase):
    source = Path(__file__).with_name("source")

    def test_hash_mismatch_before_any_execution(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(runner, "resolve_tool") as tool, mock.patch.object(runner, "isolated") as isolation:
            root=Path(tmp)/"files"
            shutil.copytree(self.source,root)
            p=root/runner.CSV_SOURCE
            p.write_bytes(p.read_bytes()+b"\n")
            with self.assertRaisesRegex(runner.Reject,"source hash mismatch"):
                runner.run(root,"native")
            tool.assert_not_called()
            isolation.assert_not_called()

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            path=root/runner.CSV_SOURCE
            path.parent.mkdir(parents=True)
            path.symlink_to(self.source/runner.CSV_SOURCE)
            with self.assertRaisesRegex(runner.Reject,"symlinked"):
                runner.verify_sources(root)

    def test_missing_php_is_never_pass(self):
        with mock.patch.object(runner,"resolve_tool",return_value=None), mock.patch.object(runner,"isolated") as isolation:
            data,code=runner.run(self.source,"native")
            self.assertEqual(code,69)
            self.assertFalse(data["execution"])
            isolation.assert_not_called()

    def test_child_denies_before_php_when_boundary_unverified(self):
        with mock.patch.object(runner,"route_gate",side_effect=runner.Reject("scope")), mock.patch.object(runner,"resolve_tool") as tool:
            with self.assertRaisesRegex(runner.Reject,"scope"):
                runner.child("_exec",Path("/tmp/ignored"),"1000","net","pid")
            tool.assert_not_called()

    def test_clean_fixed_child_command_and_fixture(self):
        # Simulated PHP success solely to inspect command construction, not a PHP result.
        assets=runner.verify_sources(self.source)
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp).resolve()
            (stage/"CSV.php").write_bytes(assets[runner.CSV_SOURCE])
            (stage/"smoke.php").write_bytes(runner.SMOKE)
            (stage/"fixture.csv").write_bytes(runner.FIXTURE)
            ok=subprocess.CompletedProcess([],0,stdout=runner.FIXED_SUCCESS,stderr=b"")
            with mock.patch.object(runner,"route_gate",return_value={"isolated":True}),                  mock.patch.object(runner,"resolve_tool",return_value="/usr/bin/php"),                  mock.patch.object(runner.resource,"setrlimit") as limits,                  mock.patch.object(runner.subprocess,"run",return_value=ok) as invoke,                  mock.patch.dict(os.environ,{"HTTP_PROXY":"http://example.invalid","TOKEN":"synthetic"},clear=False):
                verdict=runner.child("_exec",stage,str(os.geteuid()),"net","pid")
                self.assertEqual(verdict["php_exit"],0)
                args,kwargs=invoke.call_args
                self.assertEqual(args[0],runner.php_argv("/usr/bin/php",stage))
                self.assertNotIn("HTTP_PROXY",kwargs["env"])
                self.assertNotIn("TOKEN",kwargs["env"])
                self.assertEqual(kwargs["cwd"],stage)
                self.assertEqual(kwargs["stdin"],subprocess.DEVNULL)
                self.assertEqual(kwargs["timeout"],4)
                self.assertIn("-n",args[0])
                self.assertIn("allow_url_fopen=0",args[0])
                self.assertIn("allow_url_include=0",args[0])
                self.assertIn("open_basedir="+str(stage),args[0])
                self.assertEqual(limits.call_count,3)
                (stage/"other.php").write_text("not allowlisted")
                with self.assertRaisesRegex(runner.Reject,"nonallowlisted"):
                    runner.child("_exec",stage,str(os.geteuid()),"net","pid")
                invoke.assert_called_once()


if __name__=="__main__":
    unittest.main()
