# VoiceGuard AI — Yubi Engineering Campus Challenge

**Student Name:** Aakriti Tiwari  
**Registration Number:** 23BCT0168  
**Institution:** Vellore Institute of Technology, Vellore  
**Problem ID:** 4  
**Problem Title:** AI Voice Agent Safety & Invariant Verification

## 1. Problem Definition

Autonomous voice agents handle thousands of customer interactions daily. Unsafe behaviour, including OTP requests, threats, unauthorized payments and consent violations, can cause financial losses and privacy breaches.

VoiceGuard AI provides an automated safety auditing framework designed to evaluate voice-agent conversations at a target scale of 100,000 calls per day.

## 2. Solution Approach and Trade-offs

The system combines deterministic policy verification with optional semantic AI and speech recognition.

- Rule-based detection evaluates ten safety policies.
- Text normalization handles Unicode, spacing and punctuation variations.
- Conversation-state tracking identifies consent and opt-out violations.
- Faster-Whisper supports audio transcription.
- Sentence Transformers provide semantic alerts for potentially unsafe statements.
- Uncertain semantic results are marked for human review.

Deterministic rules provide speed and explainability but may miss unfamiliar expressions. Semantic analysis improves potential coverage at additional computational cost.

## 3. User Interface

A browser-based dashboard provides:

- Safety statistics and violation monitoring.
- Interactive conversation auditing.
- Audio upload and microphone recording.
- Timestamp-based audio violation reporting.
- Semantic AI analysis.
- Persistent audit history and benchmark visualization.

The dashboard runs locally using Python's HTTP server.

## 4. Architecture and Mathematical Logic

The processing pipeline consists of input validation, text normalization, policy evaluation, risk classification and database storage.

Risk scores are calculated using severity weights:

- LOW: 10
- MEDIUM: 25
- HIGH: 50
- CRITICAL: 100

The cumulative score is capped at 100. Critical violations override lower-risk classifications.

The optional semantic engine uses cosine similarity between sentence embeddings and policy examples. Semantic alerts require review rather than automatically overriding confirmed rule-based decisions.

## 5. Invariants, Concurrency and Edge Conditions

The framework verifies:

- Risk scores remain between 0 and 100.
- Detected critical violations cannot be classified as safe.
- Customer statements are distinguished from agent statements.
- Identical inputs produce deterministic rule-based results.
- Duplicate violations and advanced audit records are prevented.
- Conversation state remains isolated between calls.
- Sensitive transcripts are excluded from advanced audit storage.
- Empty and invalid inputs are rejected.

SQLite WAL mode supports concurrent database operations. Concurrent-write tests verify 20 records using five workers.

All 67 automated tests passed, including adversarial, invariant, database, audio integration and semantic integration tests.

## 6. Empirical Benchmarks

**Environment**

- OS: Windows 11 Home Single Language, build 10.0.26200
- Python: 3.13.17
- Processor: 12th Gen Intel Core i5-12450H
- RAM: 7.68 GB
- Automated tests: 67/67 passed

| Metric | 1,000 calls | 100,000 calls |
|---|---:|---:|
| Execution time | 0.1035 s | 13.606 s |
| Throughput (calls/s) | 9,658.06 | 7,349.71 |
| Accuracy | 96.70% | 96.631% |
| Precision | 100% | 100% |
| Recall | 89.4231% | 88.7976% |
| F1-score | 94.4162% | 94.0665% |
| False positives | 0 | 0 |
| False negatives | 33 | 3,369 |
| P99 latency | 0.1655 ms | 0.378 ms |

The latest one-command evaluation completed in 2.163 seconds internally and 2.354 seconds externally, satisfying the three-minute requirement.

These benchmarks use synthetic transcripts and exclude speech-recognition and semantic-model inference costs. Audio and semantic automated tests use mocked model outputs.

## 7. Scalability and Limitations

Processing 100,000 calls daily requires an average throughput of approximately 1.16 calls per second. A tenfold increase requires approximately 11.57 calls per second.

The measured transcript-processing throughput exceeds both average requirements. Production deployment would require distributed workers, message queues, centralized storage and separate model-inference services.

The framework still misses some OTP, password and threatening-language violations. The challenge dataset achieved 80% accuracy with three false negatives. Real-world multilingual accuracy, peak-load performance and automatic speaker diarization remain unverified.

## 8. AI Assistance Audit

ChatGPT assisted with architecture, implementation, testing, debugging and documentation.

An initial detection approach incorrectly suppressed unsafe requests appearing alongside protective statements. Clause-level processing and adversarial regression tests addressed the observed cases.

AI-generated SQLite test code also left a database connection open, causing Windows file-locking errors. Explicit connection cleanup using `contextlib.closing()` resolved the error.

The corrected implementation passed all 67 automated tests and completed the one-command evaluation successfully.

Detailed AI assistance records are available in `AI_AUDIT_LOG.md`.