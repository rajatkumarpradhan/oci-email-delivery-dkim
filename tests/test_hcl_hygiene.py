import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = ("email",)
TF_DIRS = [os.path.join(ROOT, "terraform", "modules", m) for m in MODULES] + [
    os.path.join(ROOT, "terraform", "environments", "dev")
]

OCID_RE = re.compile(r"ocid1\.[a-z0-9]+\.oc1\.[a-z0-9-]+\.[a-z0-9]{20,}", re.I)
KEY_RE = re.compile(r"BEGIN (RSA |EC )?PRIVATE KEY-----\n[A-Za-z0-9+/=]{40,}")


def tf_files():
    for d in TF_DIRS:
        for dirpath, _dirs, files in os.walk(d):
            for f in files:
                if f.endswith(".tf"):
                    yield os.path.join(dirpath, f)


class TestNoSecrets(unittest.TestCase):
    def test_no_real_ocids_committed(self):
        for path in tf_files():
            with open(path) as fh:
                body = fh.read()
            hits = [m for m in OCID_RE.findall(body) if "tftest" not in m]
            self.assertEqual(hits, [], "%s contains a real-looking OCID" % path)

    def test_no_private_keys_committed(self):
        for path in tf_files():
            with open(path) as fh:
                body = fh.read()
            self.assertIsNone(KEY_RE.search(body), "%s contains key material" % path)

    def test_tfvars_not_committed(self):
        dev = os.path.join(ROOT, "terraform", "environments", "dev")
        self.assertFalse(os.path.exists(os.path.join(dev, "terraform.tfvars")))


class TestStructure(unittest.TestCase):
    def test_module_has_versions_and_outputs(self):
        for f in ("versions.tf", "outputs.tf", "main.tf", "variables.tf"):
            self.assertTrue(
                os.path.exists(os.path.join(TF_DIRS[0], f)),
                "email module missing %s" % f,
            )

    def test_environment_wires_module(self):
        with open(os.path.join(TF_DIRS[1], "main.tf")) as fh:
            body = fh.read()
        self.assertRegex(body, r'source\s*=\s*"../../modules/email"')

    def test_dkim_imports_no_key(self):
        with open(os.path.join(ROOT, "terraform", "modules", "email", "main.tf")) as fh:
            body = fh.read()
        self.assertNotIn("private_key", body)
        self.assertIn("oci_email_dkim", body)
        self.assertIn("oci_email_sender", body)

    def test_workflow_exists(self):
        self.assertTrue(
            os.path.exists(os.path.join(ROOT, ".github", "workflows", "ci.yml"))
        )


if __name__ == "__main__":
    unittest.main()
