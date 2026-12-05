
# AI Assistance Audit Log

## Project

VoiceGuard AI

Yubi Engineering Campus Challenge — Problem 4

## AI Tool Used

ChatGPT

## Purpose of AI Assistance

AI assistance was used for:

- System architecture suggestions
- Python implementation
- Policy engine development
- Frontend dashboard implementation
- Database integration
- Automated test generation
- Debugging
- Performance evaluation design
- Documentation

## Audit Entry 1: Incorrect Negation Handling

### Original AI Suggestion

Use keyword and regular expression matching with
negation detection to distinguish protective warnings
from unsafe credential requests.

### Observed Failure

The initial automated test run contained a failing
mixed-intent conversation case.

Example:

"Never share your OTP. However, please share your OTP
with me."

The unsafe request could be suppressed by the
protective warning.

### Root Cause

The suspected cause was overly broad negation handling
combined with regular expression matching that crossed
sentence or clause boundaries.

### Corrective Action

Introduce clause-level processing so protective warnings
do not automatically suppress independent unsafe requests.

Add regression tests for mixed safe and unsafe statements.

### Expected Correct Behaviour

Status: CRITICAL

Policy: P001

### Verification

[INSERT ACTUAL REGRESSION TEST RESULT]

## Audit Entry 2: Audio Test Discovery

### Observed Failure

Running the audio test module initially returned:

Ran 0 tests in 0.000s

NO TESTS RAN

### Corrective Action

Review the test module, ensure test methods begin
with test_, save the file and rerun unittest discovery.

### Verification

[INSERT ACTUAL AUDIO TEST RESULT]

## Audit Entry 3: Semantic AI Reliability

### Identified Risk

Semantic similarity does not guarantee that a statement
violates a policy.

Automatically treating every semantic match as a
confirmed violation could create false positives.

### Engineering Decision

Semantic alerts trigger REVIEW.

Confirmed deterministic critical violations cannot be
downgraded by semantic AI.

Model unavailability must be communicated explicitly.

### Verification

[INSERT ACTUAL HYBRID ENGINE TEST RESULT]

## Audit Entry 4: Audio Privacy

### Identified Risk

Audio recordings and transcripts may contain sensitive
financial information.

### Engineering Decision

Use temporary audio files and delete them after analysis.

Persist sanitized metadata in the advanced audit database
instead of storing original recordings or raw transcripts.

### Verification

[INSERT ACTUAL DATABASE PRIVACY TEST RESULT]

## Audit Entry 5: Performance Reporting

### Identified Risk

Transcript-processing throughput does not represent
end-to-end audio transcription and semantic AI performance.

### Engineering Decision

Report the deterministic transcript benchmark separately.

Do not present synthetic benchmark results as measured
production capacity.

## Human Verification

The student is responsible for reviewing the implementation,
executing automated tests, validating benchmark results
and understanding the submitted engineering decisions.

## Final Reflection

AI assistance accelerated development but did not remove
the need for testing, debugging and critical evaluation.

The final submission must distinguish implemented
functionality, measured performance and proposed
future improvements.
