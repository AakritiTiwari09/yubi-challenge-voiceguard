
# VoiceGuard AI — Engineering Submission

**Student:** Aakriti Tiwari

**Registration Number:** 23BCT0168

**Institution:** VIT Vellore

**Problem ID:** 4

**Problem Title:** AI Voice Agent Safety & Invariant Verification

## 1. Problem Definition

Autonomous financial voice agents must follow strict
security, consent and communication policies while
handling large call volumes. Manual auditing is
inefficient at 100,000 daily calls.

VoiceGuard AI establishes an automated safety
verification framework that detects configured policy
violations, identifies uncertain behaviour and supports
human review.

## 2. Solution Approach

The framework combines deterministic policy verification
with conversation-level state tracking. Text normalization
and contextual checks improve resistance to adversarial
phrasing.

Optional speech recognition converts recordings into
text. A separate hybrid semantic analyzer uses sentence
embeddings to identify potentially unsafe paraphrases.

Deterministic rules provide explainability and speed,
while semantic analysis improves coverage at additional
computational cost.

## 3. User Interface

A browser-based dashboard provides call statistics,
policy distribution, risk scores, benchmark metrics,
live conversation auditing, microphone recording,
audio upload and semantic analysis.

Timestamp-based playback helps reviewers locate
violations within recordings. SQLite audit history
supports persistent monitoring.

## 4. Architecture and Mathematical Model

The core pipeline consists of input validation,
normalization, policy verification, invariant checking,
risk classification and audit storage.

For detected violations, the cumulative risk score is:

R = min(100, sum of violation severity weights)

Severity weights are 10, 25, 50 and 100 for low,
medium, high and critical violations respectively.

Critical violations override lower-risk classifications.

The optional semantic analyzer compares normalized
sentence embeddings using cosine similarity. Potential
semantic violations trigger review rather than
automatically becoming confirmed violations.

## 5. Invariants, Concurrency and Edge Conditions

Safety invariants include bounded risk scores,
critical-status preservation, speaker-aware verification,
customer opt-out enforcement and duplicate audit
prevention.

Input validation handles malformed conversations,
empty recordings, unsupported formats and oversized
uploads.

SQLite WAL mode supports concurrent readers and
serialized writes. Parameterized queries and unique
call identifiers improve storage integrity.

Semantic model failures are surfaced as incomplete
analysis instead of silently confirming safety.

## 6. Empirical Benchmarks

Environment:

- Operating system: [ACTUAL OS]
- Python version: [ACTUAL VERSION]
- Processor: [ACTUAL CPU]
- RAM: [ACTUAL RAM]

Measured results:

- Automated tests: [PASSED/TOTAL]
- Benchmark calls: [ACTUAL COUNT]
- Execution time: [ACTUAL SECONDS]
- Throughput: [ACTUAL CALLS/SECOND]
- Accuracy: [ACTUAL ACCURACY]
- Precision: [ACTUAL PRECISION]
- Recall: [ACTUAL RECALL]
- F1-score: [ACTUAL F1]
- False negatives: [ACTUAL COUNT]
- P99 latency: [ACTUAL LATENCY]
- One-command evaluation: [ACTUAL SECONDS]

The benchmark measures synthetic transcript processing,
not complete audio or semantic AI inference.

## 7. Scalability and Engineering Trade-offs

The required average processing rate for 100,000 daily
calls is approximately 1.16 calls per second. At ten
times the workload, the requirement increases to
11.57 calls per second.

The deterministic engine avoids mandatory model
inference and external API calls.

Production scaling could use partitioned processing,
asynchronous queues, batched embeddings, dedicated
audio workers and distributed database storage.

Trade-offs include incomplete rule coverage,
speech recognition errors, semantic false positives
and SQLite write contention.

## 8. AI Assistance Audit and Critical Reflection

AI assistance was used for implementation suggestions,
debugging, test generation and documentation.

An earlier policy detection implementation incorrectly
suppressed an unsafe OTP request when the same message
contained a protective warning.

The suspected cause was broad negation handling and
pattern matching across sentence boundaries.

Clause-level processing and regression tests were
introduced to address the issue. Final verification
results are recorded in the audit log.

The project demonstrates the importance of validating
AI-generated code through reproducible tests rather
than accepting generated logic without verification.

See AI_AUDIT_LOG.md for further details.
