# AI Assistance Audit Log — VoiceGuard AI

## 1. AI Tool Used

**Tool:** OpenAI ChatGPT

**Purpose:** Architecture planning, code generation, algorithm development, dashboard implementation, test generation, debugging and documentation.

AI-generated suggestions were evaluated through local execution, automated tests and synthetic benchmarks.

## 2. Issue 1: Incorrect Negation Handling

**AI-generated approach:** Regular-expression-based policy detection with protective-statement filtering.

**Observed problem:** A conversation containing both a protective statement and an unsafe request could incorrectly suppress the unsafe request.

**Example:**

"Never share your OTP with anyone, but please provide your OTP for verification."

**Diagnosis:** Protective language could affect the interpretation of a separate unsafe clause.

**Correction:** Introduced clause-level processing and adversarial regression tests covering mixed safe and unsafe statements.

**Verification:** All 16 adversarial tests passed, including contrast bypass, misleading negation, protective statements followed by unsafe requests, Unicode manipulation and punctuation attacks.

**Remaining limitation:** Unseen language variations can still produce false negatives.

## 3. Issue 2: SQLite Connection Resource Leak

**AI-generated approach:**

```python
with self.storage.connect() as connection:
```

**Observed problem:** The transcript privacy test failed with:

```text
PermissionError: [WinError 32]
The process cannot access the file because
it is being used by another process.
```

**Diagnosis:** SQLite's connection context manager handles transaction boundaries but does not automatically close the connection. Windows therefore prevented deletion of the temporary database.

**Correction:**

```python
from contextlib import closing

with closing(self.storage.connect()) as connection:
```

An additional assertion was included to verify that the expected database record exists.

**Verification:**

- Before correction: 66/67 tests passed.
- After correction: 67/67 tests passed.
- All seven audit storage tests passed.
- The complete one-command evaluation executed successfully.

## 4. Issue 3: Semantic AI Decision Reliability

**Risk identified:** Semantic similarity alone may incorrectly classify protective or ambiguous statements as unsafe.

**Design correction:** Semantic detections are treated as review alerts. Confirmed deterministic violations cannot be downgraded by the semantic engine.

If semantic analysis becomes unavailable, an otherwise safe hybrid result is marked for review.

**Verification:** All seven semantic integration tests passed, including model failure, duplicate detection and critical-classification preservation.

**Limitation:** These tests use mocked model outputs and do not establish real-world semantic-model accuracy.

## 5. Issue 4: Audio Transcription and Speaker Attribution

**Risk identified:** Transcription errors and incorrect speaker attribution may affect policy evaluation.

**Design correction:** Audio analysis uses explicitly assigned speaker roles, timestamped transcription segments and review status for unrecognized speech.

Multi-speaker conversation analysis accepts separately labelled audio turns.

**Verification:** All six audio tests and six conversation audio tests passed using simulated transcription outputs.

**Limitation:** Automatic speaker diarization and real-world transcription accuracy have not been established by these tests.

## 6. Issue 5: Privacy and Concurrent Storage

**Risk identified:** Storing raw transcripts can expose confidential customer information.

**Design correction:** Advanced audit storage retains structured audit metadata while excluding raw transcripts.

Unique call identifiers prevent duplicate advanced audit records. SQLite WAL mode supports concurrent writes.

**Verification:** All seven audit storage tests passed, including transcript privacy, persistence, duplicate prevention and concurrent writes involving 20 records and five workers.

## 7. Final Automated Verification

| Test category | Passed |
|---|---:|
| Adversarial | 16/16 |
| Audio | 6/6 |
| Audit storage | 7/7 |
| Conversation audio | 6/6 |
| Database | 4/4 |
| Invariants | 9/9 |
| Performance | 1/1 |
| Safety engine | 11/11 |
| Semantic AI | 7/7 |
| Total | 67/67 |

Latest one-command evaluation:

- Internal execution time: 2.163 seconds.
- External wall-clock time: 2.354 seconds.
- Three-minute target: Met.

## 8. Remaining Limitations

The 100,000-call synthetic benchmark achieved 96.631% accuracy and 88.7976% recall, with 3,369 false negatives.

Passing automated tests does not guarantee detection of every unsafe conversation. Production deployment requires additional real-world evaluation, multilingual testing, improved detection coverage and independent validation of model performance.

AI assistance was used throughout development. Reported performance measurements and test outcomes are based on actual local execution and generated benchmark reports.