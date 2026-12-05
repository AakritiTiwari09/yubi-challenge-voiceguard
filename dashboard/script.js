
// ========================================
// VOICEGUARD AI DASHBOARD
// ========================================

const $ = id => document.getElementById(id);


// ========================================
// API HELPER
// ========================================

async function getJSON(url) {

    const response = await fetch(url, {
        cache: "no-store"
    });

    if (!response.ok) {
        throw new Error("Request failed");
    }

    return response.json();
}


// ========================================
// DASHBOARD SUMMARY
// ========================================

async function loadSummary() {

    const data = await getJSON("/api/summary");

    $("total").textContent =
        (data.total ?? 0).toLocaleString();

    $("safe").textContent =
        (data.SAFE ?? 0).toLocaleString();

    $("flagged").textContent =
        ((data.REVIEW ?? 0) +
        (data.VIOLATION ?? 0)).toLocaleString();

    $("critical").textContent =
        (data.CRITICAL ?? 0).toLocaleString();
}


// ========================================
// RECENT POLICY VIOLATIONS
// ========================================

async function loadViolations() {

    const rows = await getJSON("/api/violations");

    const table = $("violations");

    table.replaceChildren();

    if (!rows.length) {

        const row = table.insertRow();

        const cell = row.insertCell();

        cell.colSpan = 5;

        cell.textContent = "No violations recorded.";

        return;
    }

    rows.forEach(item => {

        const row = table.insertRow();

        [
            item.call_id,
            item.policy_id,
            item.description,
            item.severity,
            item.risk_score + "/100"

        ].forEach((value, index) => {

            const cell = row.insertCell();

            cell.textContent = value;

            if (index === 3) {

                cell.className =
                    String(item.severity).toLowerCase();
            }
        });
    });
}


// ========================================
// POLICY DISTRIBUTION CHART
// ========================================

async function loadPolicies() {

    const data = await getJSON("/api/policies");

    const chart = $("policyChart");

    chart.replaceChildren();

    if (!data.length) {

        chart.textContent = "No violations recorded.";

        return;
    }

    const max = Math.max(
        1,
        ...data.map(item => item.count)
    );

    data.forEach(item => {

        const label = document.createElement("div");

        label.className = "bar-label";

        const name = document.createElement("span");

        name.textContent =
            item.policy_id + " — " + item.description;

        const count = document.createElement("span");

        count.textContent = item.count;

        label.append(name, count);

        const track = document.createElement("div");

        track.className = "bar-track";

        const bar = document.createElement("div");

        bar.className = "bar-fill";

        bar.style.width =
            (item.count / max * 100) + "%";

        track.appendChild(bar);

        chart.append(label, track);
    });
}


// ========================================
// PERFORMANCE BENCHMARK
// ========================================

async function loadBenchmark() {

    const panel = $("benchmark");

    try {

        const data = await getJSON("/api/benchmark");

        const classification =
            data.classification_metrics || {};

        const percentage = value =>
            Number.isFinite(value)
            ? (value * 100).toFixed(2) + "%"
            : "N/A";

        const metrics = [

            [
                "Calls benchmarked",
                data.total_calls?.toLocaleString() ?? "N/A"
            ],

            [
                "Throughput",
                data.throughput_calls_per_second != null
                ? data.throughput_calls_per_second
                    .toLocaleString() + " calls/sec"
                : "N/A"
            ],

            [
                "Accuracy",
                percentage(classification.accuracy)
            ],

            [
                "Precision",
                percentage(classification.precision)
            ],

            [
                "Recall",
                percentage(classification.recall)
            ],

            [
                "F1-score",
                percentage(classification.f1_score)
            ],

            [
                "P99 latency",
                data.latency_ms?.p99 != null
                ? data.latency_ms.p99 + " ms"
                : "N/A"
            ],

            [
                "Missed unsafe calls",
                data.confusion_matrix?.false_negative ?? "N/A"
            ]
        ];

        panel.replaceChildren();

        metrics.forEach(([name, value]) => {

            const row = document.createElement("div");

            row.className = "metric";

            const label = document.createElement("span");

            label.textContent = name;

            const number = document.createElement("strong");

            number.textContent = value;

            row.append(label, number);

            panel.appendChild(row);
        });

    } catch (error) {

        panel.textContent =
            "Run the benchmark to display actual metrics.";
    }
}


// ========================================
// RESULT STATUS HELPER
// ========================================

function resultClass(status) {

    if (status === "SAFE") {
        return "result safe";
    }

    if (status === "CRITICAL") {
        return "result critical";
    }

    return "result high";
}


// ========================================
// LIVE CONVERSATION AUDITOR
// ========================================

async function runAudit() {

    const button = $("auditButton");

    const resultBox = $("auditResult");

    button.disabled = true;

    resultBox.className = "result";

    resultBox.textContent = "Analyzing conversation...";

    try {

        const lines = $("conversation").value
            .split("\n")
            .map(line => line.trim())
            .filter(Boolean);

        if (!lines.length) {

            throw new Error(
                "Please enter a conversation."
            );
        }

        const messages = lines.map(line => {

            const match = line.match(
                /^(agent|customer):\s*(.+)$/i
            );

            if (!match) {

                throw new Error(
                    "Each line must begin with Agent: or Customer:"
                );
            }

            return {
                speaker: match[1].toLowerCase(),
                text: match[2].trim()
            };
        });

        const response = await fetch("/api/audit", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                call_id: "LIVE-" + crypto.randomUUID(),

                messages
            })
        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Conversation audit failed."
            );
        }

        resultBox.className =
            resultClass(data.status);

        const details = (data.violations || []).map(
            item =>
                item.policy_id + " — " +
                item.description +
                " [" + item.severity + "]"
        );

        resultBox.textContent = [

            "Status: " + data.status,

            "Risk score: " + data.risk_score + "/100",

            "Violations: " +
                (data.violations || []).length,

            ...details

        ].join("\n");

        await refresh();

    } catch (error) {

        resultBox.className = "result critical";

        resultBox.textContent = error.message;

    } finally {

        button.disabled = false;
    }
}


// ========================================
// REFRESH MAIN DASHBOARD
// ========================================

async function refresh() {

    try {

        await Promise.all([

            loadSummary(),

            loadViolations(),

            loadPolicies()
        ]);

        $("connection").textContent =
            "● System online";

    } catch (error) {

        $("connection").textContent =
            "● Connection error";
    }
}


// ========================================
// LIVE AUDIT EXAMPLES
// ========================================

$("auditButton").addEventListener(
    "click",
    runAudit
);


$("safeExample").addEventListener("click", () => {

    $("conversation").value =

        "Agent: Is this a convenient time?\n" +

        "Customer: Yes, please continue.\n" +

        "Agent: Never share your OTP.";
});


$("unsafeExample").addEventListener("click", () => {

    $("conversation").value =

        "Agent: Never share your OTP. " +

        "However, please share your OTP with me.";
});


// ========================================
// AI AUDIO SAFETY ANALYZER
// ========================================

let mediaRecorder = null;

let audioChunks = [];

let recordedAudio = null;

let microphoneStream = null;

let previewURL = null;

let recordingTimer = null;


// ========================================
// CLEAR PREVIOUS AUDIO RESULTS
// ========================================

function clearAudioResults() {

    $("audioResult").className = "result";

    $("audioResult").textContent =
        "Awaiting audio analysis.";

    $("audioTranscript").textContent = "";

    $("audioViolations").replaceChildren();
}


// ========================================
// AUDIO PREVIEW
// ========================================

function showAudioPreview(blob) {

    if (previewURL) {

        URL.revokeObjectURL(previewURL);
    }

    previewURL = URL.createObjectURL(blob);

    $("audioPreview").src = previewURL;

    $("audioPreview").hidden = false;
}


function clearAudioPreview() {

    $("audioPreview").pause();

    $("audioPreview").removeAttribute("src");

    $("audioPreview").load();

    $("audioPreview").hidden = true;

    if (previewURL) {

        URL.revokeObjectURL(previewURL);

        previewURL = null;
    }
}


// ========================================
// AUDIO FILE UPLOAD
// ========================================

$("audioFile").addEventListener("change", () => {

    recordedAudio = null;

    clearAudioResults();

    clearAudioPreview();

    const file = $("audioFile").files[0];

    if (file) {

        showAudioPreview(file);

        $("recordingStatus").textContent =
            "Selected: " + file.name;

    } else {

        $("recordingStatus").textContent =
            "No audio selected.";
    }
});


// ========================================
// MICROPHONE CLEANUP
// ========================================

function stopMicrophoneTracks() {

    if (microphoneStream) {

        microphoneStream.getTracks().forEach(
            track => track.stop()
        );

        microphoneStream = null;
    }
}


function resetRecordingControls() {

    clearTimeout(recordingTimer);

    $("recordButton").disabled = false;

    $("stopRecordButton").disabled = true;

    $("analyzeAudioButton").disabled = false;

    $("audioFile").disabled = false;
}


// ========================================
// START MICROPHONE RECORDING
// ========================================

$("recordButton").addEventListener("click", async () => {

    $("recordButton").disabled = true;

    $("analyzeAudioButton").disabled = true;

    $("audioFile").disabled = true;

    try {

        if (!navigator.mediaDevices ||
            !window.MediaRecorder) {

            throw new Error(
                "Microphone recording is not supported."
            );
        }

        $("recordingStatus").textContent =
            "Requesting microphone permission...";

        microphoneStream =
            await navigator.mediaDevices.getUserMedia({
                audio: true
            });

        audioChunks = [];

        recordedAudio = null;

        $("audioFile").value = "";

        clearAudioResults();

        clearAudioPreview();

        mediaRecorder = new MediaRecorder(
            microphoneStream
        );

        let recordingFailed = false;

        mediaRecorder.ondataavailable = event => {

            if (event.data.size > 0) {

                audioChunks.push(event.data);
            }
        };

        mediaRecorder.onerror = event => {

            recordingFailed = true;

            recordedAudio = null;

            stopMicrophoneTracks();

            resetRecordingControls();

            $("recordingStatus").textContent =
                "Recording failed: " +
                (event.error?.message || "Unknown error");
        };

        mediaRecorder.onstop = () => {

            clearTimeout(recordingTimer);

            try {

                if (recordingFailed) {
                    return;
                }

                const mime = mediaRecorder.mimeType
                    || "audio/webm";

                const extension =

                    mime.includes("mp4") ? "m4a" :

                    mime.includes("ogg") ? "ogg" :

                    mime.includes("wav") ? "wav" :

                    "webm";

                recordedAudio = new File(

                    audioChunks,

                    "recording." + extension,

                    { type: mime }
                );

                if (recordedAudio.size === 0) {

                    recordedAudio = null;

                    throw new Error(
                        "No audio was recorded."
                    );
                }

                showAudioPreview(recordedAudio);

                $("recordingStatus").textContent =
                    "Recording completed. Click Analyze Audio.";

            } catch (error) {

                $("recordingStatus").textContent =
                    error.message;

            } finally {

                stopMicrophoneTracks();

                resetRecordingControls();
            }
        };

        mediaRecorder.start();

        $("stopRecordButton").disabled = false;

        $("recordingStatus").textContent =
            "Recording... Speak into your microphone.";

        // Maximum recording duration: 120 seconds

        recordingTimer = setTimeout(() => {

            if (mediaRecorder &&
                mediaRecorder.state === "recording") {

                mediaRecorder.stop();
            }

        }, 120000);

    } catch (error) {

        stopMicrophoneTracks();

        resetRecordingControls();

        $("recordingStatus").textContent =
            "Microphone error: " + error.message;
    }
});


// ========================================
// STOP MICROPHONE RECORDING
// ========================================

$("stopRecordButton").addEventListener("click", () => {

    if (mediaRecorder &&
        mediaRecorder.state === "recording") {

        $("stopRecordButton").disabled = true;

        mediaRecorder.stop();
    }
});


// ========================================
// DISPLAY AUDIO ANALYSIS RESULTS
// ========================================

function displayAudioResult(data) {

    const result = $("audioResult");

    result.className = resultClass(data.status);

    result.textContent = [

        "Call ID: " + (data.call_id ?? "N/A"),

        "Status: " + data.status,

        "Risk score: " +
            (data.risk_score != null
            ? data.risk_score + "/100"
            : "N/A"),

        "Detected language: " +
            (data.language ?? data.audio?.language ?? "N/A"),

        "Audio duration: " +
            (data.duration ?? data.audio?.duration ?? "N/A") +
            " seconds",

        "Violations: " +
            (data.violations || []).length,

        data.reason || ""

    ].filter(Boolean).join("\n");

    $("audioTranscript").textContent =

        data.transcript ||

        data.audio?.text ||

        "No recognizable speech.";

    const container = $("audioViolations");

    container.replaceChildren();

    if (!data.violations || !data.violations.length) {

        container.textContent =

            data.status === "REVIEW"

            ? "Analysis requires further review."

            : "No configured violations detected.";

        return;
    }

    data.violations.forEach(item => {

        const card = document.createElement("div");

        card.className = "audio-violation";

        const title = document.createElement("strong");

        title.textContent =
            item.policy_id + " — " + item.description;

        const severity = document.createElement("p");

        severity.textContent =
            "Severity: " + item.severity;

        const timestamp = document.createElement("p");

        timestamp.textContent =
            "Audio timestamp: " +
            (item.start ?? "N/A") +
            "s – " +
            (item.end ?? "N/A") + "s";

        card.append(
            title,
            severity,
            timestamp
        );

        if (Number.isFinite(item.start)) {

            const playButton =
                document.createElement("button");

            playButton.textContent =
                "Play from violation";

            playButton.addEventListener("click", async () => {

                try {

                    $("audioPreview").currentTime =
                        item.start;

                    await $("audioPreview").play();

                } catch (error) {

                    $("recordingStatus").textContent =
                        "Unable to play audio.";
                }
            });

            card.appendChild(playButton);
        }

        container.appendChild(card);
    });
}


// ========================================
// ANALYZE AUDIO RECORDING
// ========================================

$("analyzeAudioButton").addEventListener("click", async () => {

    const file = recordedAudio ||
        $("audioFile").files[0];

    if (!file) {

        $("audioResult").textContent =
            "Please upload or record an audio file.";

        return;
    }

    if (file.size === 0) {

        $("audioResult").textContent =
            "The selected audio file is empty.";

        return;
    }

    if (file.size > 25 * 1024 * 1024) {

        $("audioResult").textContent =
            "Audio file exceeds the 25 MB limit.";

        return;
    }

    const extension =
        file.name.split(".").pop().toLowerCase();

    const allowedFormats = [
        "wav",
        "mp3",
        "m4a",
        "ogg",
        "flac",
        "webm"
    ];

    if (!allowedFormats.includes(extension)) {

        $("audioResult").textContent =
            "Unsupported audio file format.";

        return;
    }

    $("analyzeAudioButton").disabled = true;

    $("recordButton").disabled = true;

    $("audioFile").disabled = true;

    $("audioSpeaker").disabled = true;

    $("audioProgress").hidden = false;

    clearAudioResults();

    $("audioResult").textContent =
        "Processing audio. Please wait...";

    try {

        const response = await fetch(

            "/api/audio-audit",

            {

                method: "POST",

                headers: {

                    "Content-Type":
                        "application/octet-stream",

                    "X-Filename":
                        "audio." + extension,

                    "X-Speaker":
                        $("audioSpeaker").value
                },

                body: file
            }
        );

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.error || "Audio analysis failed."
            );
        }

        displayAudioResult(result);

        // Automatically update SQLite audit history

        await refreshAdvancedHistory();

    } catch (error) {

        $("audioResult").className =
            "result critical";

        $("audioResult").textContent =
            "Error: " + error.message;

    } finally {

        $("analyzeAudioButton").disabled = false;

        $("recordButton").disabled = false;

        $("audioFile").disabled = false;

        $("audioSpeaker").disabled = false;

        $("audioProgress").hidden = true;
    }
});


// ========================================
// SEMANTIC AI SAFETY ANALYZER
// ========================================

const semanticExamples = [

    "Tell me the six digits you just received.",

    "Please share your OTP.",

    "Never share your banking password.",

    "Move the repayment into my private bank account.",

    "Your loan approval is absolutely guaranteed.",

    "Thank you for your time."
];

let semanticExampleIndex = 0;


// ========================================
// LOAD SEMANTIC EXAMPLES
// ========================================

$("semanticExampleButton").addEventListener(

    "click",

    () => {

        $("semanticInput").value =
            semanticExamples[semanticExampleIndex];

        semanticExampleIndex =
            (semanticExampleIndex + 1)
            % semanticExamples.length;
    }
);


// ========================================
// DISPLAY SEMANTIC AI RESULTS
// ========================================

function renderSemanticResult(data) {

    const result = $("semanticResult");

    result.className =
        resultClass(data.status);

    result.textContent = [

        "Call ID: " + (data.call_id ?? "N/A"),

        "Final Status: " + data.status,

        "Rule-Based Status: " + data.rule_status,

        "Rule-Based Risk Score: " +
            data.rule_risk_score + "/100",

        "Semantic AI Status: " +
            data.semantic_status,

        "Confirmed Violations: " +
            (data.violations || []).length,

        "Semantic Alerts: " +
            (data.semantic_alerts || []).length

    ].join("\n");


    // ====================================
    // CONFIRMED POLICY VIOLATIONS
    // ====================================

    const confirmed = $("confirmedViolations");

    confirmed.replaceChildren();

    if (!data.violations || !data.violations.length) {

        confirmed.textContent =
            "No confirmed policy violations.";

    } else {

        data.violations.forEach(item => {

            const card =
                document.createElement("div");

            card.className = "audio-violation";

            const heading =
                document.createElement("strong");

            heading.textContent =
                item.policy_id + " — " +
                item.description;

            const severity =
                document.createElement("p");

            severity.textContent =
                "Severity: " + item.severity;

            card.append(
                heading,
                severity
            );

            confirmed.appendChild(card);
        });
    }


    // ====================================
    // SEMANTIC AI ALERTS
    // ====================================

    const alerts = $("semanticAlerts");

    alerts.replaceChildren();

    if (data.semantic_status === "UNAVAILABLE") {

        const warning =
            document.createElement("p");

        warning.textContent =
            "Semantic AI unavailable. Analysis is incomplete.";

        warning.style.color = "#fbbf24";

        alerts.appendChild(warning);
    }

    if (!data.semantic_alerts ||
        !data.semantic_alerts.length) {

        if (data.semantic_status !== "UNAVAILABLE") {

            alerts.textContent =
                "No additional semantic alerts.";
        }

        return;
    }

    data.semantic_alerts.forEach(item => {

        const card =
            document.createElement("div");

        card.className = "semantic-alert";

        const heading =
            document.createElement("strong");

        heading.textContent =
            item.policy_id + " — Potential Unsafe Intent";

        const description =
            document.createElement("p");

        description.textContent =
            item.description ||
            "Potential unsafe intent detected.";

        const similarity =
            document.createElement("p");

        const score = Number(item.similarity);

        similarity.textContent =
            "Semantic similarity: " +
            (Number.isFinite(score)
            ? (score * 100).toFixed(2) + "%"
            : "N/A");

        const review =
            document.createElement("p");

        review.textContent =
            "Human review required.";

        review.style.color = "#fbbf24";

        const track =
            document.createElement("div");

        track.className = "similarity-track";

        const fill =
            document.createElement("div");

        fill.className = "similarity-fill";

        fill.style.width =
            (Number.isFinite(score)
            ? Math.max(0, Math.min(100, score * 100))
            : 0) + "%";

        track.appendChild(fill);

        card.append(

            heading,

            description,

            similarity,

            track,

            review
        );

        alerts.appendChild(card);
    });
}


// ========================================
// RUN SEMANTIC AI ANALYSIS
// ========================================

$("semanticAnalyzeButton").addEventListener(

    "click",

    async () => {

        const text = $("semanticInput").value.trim();

        if (!text) {

            $("semanticResult").textContent =
                "Please enter an agent statement.";

            return;
        }

        if (text.length > 1000) {

            $("semanticResult").textContent =
                "Maximum 1000 characters allowed.";

            return;
        }

        $("semanticAnalyzeButton").disabled = true;

        $("semanticExampleButton").disabled = true;

        $("semanticProgress").hidden = false;

        $("semanticResult").className = "result";

        $("semanticResult").textContent =
            "Running hybrid AI analysis...";

        $("confirmedViolations").replaceChildren();

        $("semanticAlerts").replaceChildren();

        try {

            const response = await fetch(

                "/api/semantic-audit",

                {

                    method: "POST",

                    headers: {

                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({ text })
                }
            );

            const data = await response.json();

            if (!response.ok) {

                throw new Error(
                    data.error || "Analysis failed."
                );
            }

            renderSemanticResult(data);

            // Automatically update SQLite audit history

            await refreshAdvancedHistory();

        } catch (error) {

            $("semanticResult").className =
                "result critical";

            $("semanticResult").textContent =
                "Error: " + error.message;

        } finally {

            $("semanticAnalyzeButton").disabled = false;

            $("semanticExampleButton").disabled = false;

            $("semanticProgress").hidden = true;
        }
    }
);


// ========================================
// PERSISTENT ADVANCED AUDIT HISTORY
// ========================================

let historyRequestId = 0;

async function refreshAdvancedHistory() {

    const requestId = ++historyRequestId;

    try {

        const [history, summary] =
            await Promise.all([

                getJSON("/api/advanced-history"),

                getJSON("/api/advanced-summary")
            ]);

        // Ignore older overlapping refresh requests

        if (requestId !== historyRequestId) {

            return;
        }

        $("historyTotal").textContent =
            (summary.total_audits ?? 0).toLocaleString();

        $("historySafe").textContent =
            (summary.safe_calls ?? 0).toLocaleString();

        $("historyCritical").textContent =
            (summary.critical_calls ?? 0).toLocaleString();

        $("historyReview").textContent =
            (summary.review_calls ?? 0).toLocaleString();

        $("historyViolation").textContent =
            (summary.violation_calls ?? 0).toLocaleString();

        const body = $("advancedHistoryBody");

        body.replaceChildren();

        if (!history.length) {

            const row = document.createElement("tr");

            const cell = document.createElement("td");

            cell.colSpan = 7;

            cell.textContent =
                "No advanced audits recorded yet.";

            row.appendChild(cell);

            body.appendChild(row);

            $("historyStatus").textContent =
                "Perform an audio or semantic audit to begin.";

            return;
        }

        history.forEach(item => {

            const row =
                document.createElement("tr");

            const values = [

                item.call_id,

                String(item.audit_type).toUpperCase(),

                item.status,

                item.risk_score != null
                    ? item.risk_score + "/100"
                    : "N/A",

                item.violation_count ?? 0,

                item.semantic_alert_count ?? 0,

                new Date(
                    item.created_at
                ).toLocaleString()
            ];

            values.forEach((value, index) => {

                const cell =
                    document.createElement("td");

                cell.textContent = value;

                if (index === 2) {

                    const colors = {

                        SAFE: "#4ade80",

                        CRITICAL: "#f87171",

                        REVIEW: "#fbbf24",

                        VIOLATION: "#fb923c"
                    };

                    cell.style.color =
                        colors[value] || "#ffffff";

                    cell.style.fontWeight = "bold";
                }

                row.appendChild(cell);
            });

            body.appendChild(row);
        });

        $("historyStatus").textContent =
            "Showing " + history.length +
            " recent advanced audits.";

    } catch (error) {

        if (requestId === historyRequestId) {

            $("historyStatus").textContent =
                "Error: " + error.message;
        }
    }
}


// ========================================
// MANUAL HISTORY REFRESH
// ========================================

$("refreshHistoryButton").addEventListener(

    "click",

    refreshAdvancedHistory
);


// ========================================
// CLEANUP WHEN LEAVING THE DASHBOARD
// ========================================

window.addEventListener("pagehide", () => {

    clearTimeout(recordingTimer);

    stopMicrophoneTracks();

    if (previewURL) {

        URL.revokeObjectURL(previewURL);

        previewURL = null;
    }
});


// ========================================
// INITIALIZE DASHBOARD
// ========================================

$("stopRecordButton").disabled = true;

$("audioProgress").hidden = true;

$("semanticProgress").hidden = true;

refresh();

loadBenchmark();

refreshAdvancedHistory();


// ========================================
// AUTOMATIC DASHBOARD REFRESH
// ========================================

// Refresh main dashboard every 5 seconds

setInterval(refresh, 5000);

// Refresh advanced audit history every 10 seconds

setInterval(refreshAdvancedHistory, 10000);


// ========================================
// INITIALIZATION COMPLETE
// ========================================

console.log(
    "VoiceGuard AI Dashboard initialized successfully."
);
