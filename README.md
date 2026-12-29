# Application Vault

Reconstruct what you actually sent before an interview. The local Python module saves a reviewed answer set, evidence, gaps, the job description and the exact PDF in a separate directory for every attempt.

## Why it exists

A reusable resume can change after an application. A job link can disappear. Freezing both at submission keeps interview preparation tied to the right version. A checksum catches a changed PDF between review and archiving. Each retry gets a new folder.

## Run locally

Python 3.11+ with no external dependencies.

```sh
python3 -m unittest
python3 vault.py sample private/review.json private/resume.pdf
```

Create the two private input files before running the second command. Example review structure with fictional data follows. Replace the checksum with the SHA-256 of the exact attachment. Only set reviewed to true after checking the application.

```json
{
  "job": {"company":"Example","title":"Growth Engineer","url":"https://example.org/job","body":"Improve activation measurement"},
  "resume_sha256":"replace-with-your-checksum",
  "reviewed":true,
  "answers":{"Which project?":"I instrumented the demo onboarding flow."},
  "evidence":{"Onboarding measurement":"Demo event log and tests"},
  "changes":"Moved instrumentation work to the first bullet.",
  "gaps":"No production retention experiment.",
  "practice":"Define a seven-day return metric and handle duplicate events."
}
```

Use the returned folder path with vault.verify to check a saved copy. The historical import API requires a limitations note for missing material. An archive records preparation. Confirmation requires a separate employer receipt.

## Privacy

Keep all inputs under private/. Files are stored locally in plaintext. Use a protected device and verify access controls before making backups. The software contains no credentials, employer data, automatic submission or cloud connection. Checksums detect changes to the PDF against the saved metadata. They do not establish whether an answer is true.
