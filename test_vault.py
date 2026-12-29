import unittest
import tempfile
from vault import freeze, verify, digest


class TestVault(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.pdf = b"%PDF-test stub"
        self.record = dict(
            job=dict(
                company="Sample",
                title="Growth Engineer",
                url="https://example.org/job",
                body="Build tracking",
            ),
            resume_sha256=digest(self.pdf),
            answers={"Example question": "Example response"},
            evidence={"Tracking": "Test log"},
            changes="Moved audit up",
            gaps="No CRM ownership",
            practice="Design a replay test",
            reviewed=True,
        )

    def test_immutable_attempts(self):
        first = freeze(self.temp.name, "sample", self.record, self.pdf)
        other = freeze(
            self.temp.name, "sample", dict(self.record, practice="New task"), self.pdf
        )
        self.assertNotEqual(first, other)
        self.assertEqual(verify(first)["practice"], "Design a replay test")
        (other / "resume.pdf").write_bytes(b"%PDF-edit")
        with self.assertRaises(ValueError):
            verify(other)

    def test_rejections(self):
        for update in [
            dict(answers={}),
            dict(evidence={}),
            dict(reviewed=False),
            dict(gaps=""),
            dict(resume_sha256="changed"),
            dict(answers={"example": "TODO"}),
        ]:
            with self.subTest(update=update), self.assertRaises(ValueError):
                freeze(self.temp.name, "sample", dict(self.record, **update), self.pdf)
        with self.assertRaises(ValueError):
            freeze(self.temp.name, "../x", self.record, self.pdf)

    def test_legacy(self):
        record = dict(self.record, answers={}, limitations="No transcript")
        self.assertTrue(
            verify(freeze(self.temp.name, "example", record, self.pdf, True))[
                "historical"
            ]
        )
