import json
import unittest

from audit import email_domain_auditor as auditor

GOOD = {
    "domain": "mail.example.com",
    "sender": "noreply@mail.example.com",
    "dkim": {"selector": "bombay-202612-1"},
    "dns": {"spf_include": "v=spf1 include:spf.oraclecloud.com ~all"},
}


def good():
    return json.loads(json.dumps(GOOD))


class TestHandle(unittest.TestCase):
    def test_invalid_json(self):
        self.assertEqual(auditor.handle("{nope")["error"], "invalid JSON")

    def test_non_object(self):
        self.assertEqual(auditor.handle("[1]")["error"], "config must be a JSON object")

    def test_good_passes(self):
        out = auditor.handle(json.dumps(GOOD))
        self.assertTrue(out["ok"])
        self.assertEqual(out["verdict"], "pass")
        self.assertEqual(out["findings"], [])


class TestDomainAndSender(unittest.TestCase):
    def test_bad_domain(self):
        c = good()
        c["domain"] = "not a domain"
        self.assertTrue(any("DNS name" in f for f in auditor.audit_config(c)))

    def test_free_mail_domain(self):
        c = good()
        c["domain"] = "gmail.com"
        c["sender"] = "noreply@gmail.com"
        self.assertTrue(any("free-mail" in f for f in auditor.audit_config(c)))

    def test_sender_domain_mismatch(self):
        c = good()
        c["sender"] = "noreply@other.example.com"
        self.assertTrue(any("must match" in f for f in auditor.audit_config(c)))

    def test_bad_sender(self):
        c = good()
        c["sender"] = "not-an-email"
        self.assertTrue(any("valid email" in f for f in auditor.audit_config(c)))


class TestDkimAndDns(unittest.TestCase):
    def test_bad_selector(self):
        c = good()
        c["dkim"]["selector"] = "Bad Selector!"
        self.assertTrue(any("selector" in f for f in auditor.audit_config(c)))

    def test_private_key_in_config(self):
        c = good()
        c["dkim"]["private_key"] = "-----BEGIN RSA PRIVATE KEY-----\nMIIB..."
        self.assertTrue(any("private key" in f for f in auditor.audit_config(c)))

    def test_missing_spf(self):
        c = good()
        c["dns"]["spf_include"] = "v=spf1 -all"
        self.assertTrue(any("SPF" in f for f in auditor.audit_config(c)))


if __name__ == "__main__":
    unittest.main()
