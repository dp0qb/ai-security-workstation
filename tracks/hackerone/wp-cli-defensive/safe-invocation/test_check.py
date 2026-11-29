import copy
import json
from pathlib import Path
import tempfile
import unittest

import check
from fixture import create


class TestConfigReview(unittest.TestCase):
    def setUp(self):
        self.scratch=tempfile.TemporaryDirectory(prefix="wp_cfg_test_")
        self.addCleanup(self.scratch.cleanup)
        self.root=Path(self.scratch.name)/"sample"
        create(self.root)

    def test_exact_fixture(self):
        data=check.check(self.root)
        self.assertEqual(data,check.check(self.root))
        self.assertEqual(data["status"],"static_plan_matches_owned_offline_policy")
        self.assertFalse(data["wp_cli_executed"])
        self.assertFalse(data["network_isolation_verified"])

    def test_reject_valid_but_nonallowlisted_config(self):
        (self.root/"global.yml").write_text("color: false\n")
        with self.assertRaisesRegex(check.Rejected,"exact_empty"):
            check.check(self.root)

    def test_reject_discovered_parent_config(self):
        (self.root.parent/"wp-cli.yml").write_text("{}\n")
        with self.assertRaisesRegex(check.Rejected,"unexpected_ancestor"):
            check.check(self.root)

    def test_reject_wp_bootstrap_in_parent(self):
        (self.root.parent/"wp-load.php").write_text("synthetic inert marker\n")
        with self.assertRaisesRegex(check.Rejected,"unexpected_ancestor"):
            check.check(self.root)

    def test_reject_environment_variation(self):
        plan=copy.deepcopy(check.PROPOSED)
        plan["environment"]["WP_CLI_REQUIRE"]=""
        (self.root/"plan.json").write_text(json.dumps(plan))
        with self.assertRaisesRegex(check.Rejected,"fixed_readonly"):
            check.check(self.root)

    def test_reject_even_harmless_unallowlisted_argument(self):
        plan=copy.deepcopy(check.PROPOSED)
        plan["argv"].append("--quiet")
        (self.root/"plan.json").write_text(json.dumps(plan))
        with self.assertRaisesRegex(check.Rejected,"fixed_readonly"):
            check.check(self.root)

    def test_reject_unexpected_local_package_file(self):
        (self.root/"packages"/"readme.txt").write_text("synthetic inert marker\n")
        with self.assertRaisesRegex(check.Rejected,"must_be_empty"):
            check.check(self.root)

    def test_reject_symlink(self):
        dest=self.root.parent/"empty.yml"
        dest.write_bytes(check.CLEAN_CONFIG)
        (self.root/"global.yml").unlink()
        (self.root/"global.yml").symlink_to(dest)
        with self.assertRaisesRegex(check.Rejected,"symlink"):
            check.check(self.root)

    def test_reject_duplicate_json_key(self):
        source=self.root/"plan.json"
        good=source.read_text()
        source.write_text(good.replace("{",'{ "scope":"wrong", ',1))
        with self.assertRaisesRegex(check.Rejected,"duplicate_plan"):
            check.check(self.root)
