
import json
import tempfile

from pathlib import Path
from functools import partial
from uuid import uuid4
from dataclasses import asdict
from enum import Enum

from http.server import (
    SimpleHTTPRequestHandler,
    ThreadingHTTPServer
)

from src.audit_storage import AuditStorage
from src.hybrid_engine import HybridSafetyEngine
from src.audio_audit import AudioSafetyAuditor
from src.database import AuditDatabase
from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[1]


# ==========================================
# DATABASE AND ENGINE INITIALIZATION
# ==========================================

database = AuditDatabase(
    ROOT / "reports" / "voiceguard.db"
)

engine = SafetyEngine()

hybrid_engine = HybridSafetyEngine()

audio_auditor = AudioSafetyAuditor()

audit_storage = AuditStorage()


# ==========================================
# JSON SERIALIZATION
# ==========================================

def json_serializer(value):

    if isinstance(value, Enum):
        return value.value

    raise TypeError(
        f"Unsupported JSON type: {type(value).__name__}"
    )


# ==========================================
# HTTP SERVER HANDLER
# ==========================================

class VoiceGuardHandler(SimpleHTTPRequestHandler):

    # ======================================
    # SEND JSON RESPONSE
    # ======================================

    def send_json(self, data, status=200):

        body = json.dumps(
            data,
            default=json_serializer,
            ensure_ascii=False
        ).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(body))
        )

        self.send_header(
            "Cache-Control",
            "no-store"
        )

        self.end_headers()

        self.wfile.write(body)


    # ======================================
    # AUDIO SAFETY ANALYSIS
    # ======================================

    def handle_audio_audit(self):

        temp_path = None

        try:

            length = int(
                self.headers.get("Content-Length", "0")
            )

            if not 0 < length <= 25 * 1024 * 1024:

                self.send_json({
                    "error": (
                        "Audio must be between "
                        "1 byte and 25 MB."
                    )
                }, 400)

                return

            speaker = self.headers.get(
                "X-Speaker", ""
            ).lower()

            if speaker not in ("agent", "customer"):

                self.send_json({
                    "error": "Invalid speaker role."
                }, 400)

                return

            filename = self.headers.get(
                "X-Filename",
                "recording.webm"
            )

            suffix = Path(filename).suffix.lower()

            allowed = {
                ".wav",
                ".mp3",
                ".m4a",
                ".ogg",
                ".flac",
                ".webm"
            }

            if suffix not in allowed:

                self.send_json({
                    "error": "Unsupported audio format."
                }, 400)

                return

            audio_bytes = self.rfile.read(length)

            if len(audio_bytes) != length:

                self.send_json({
                    "error": "Incomplete audio upload."
                }, 400)

                return

            # Create temporary audio file

            with tempfile.NamedTemporaryFile(
                suffix=suffix,
                delete=False
            ) as temp_file:

                temp_path = Path(temp_file.name)

                temp_file.write(audio_bytes)

            # Perform AI audio analysis

            result = audio_auditor.audit_audio(
                temp_path,
                speaker
            )

            # Ensure every audit has a unique ID

            result.setdefault(
                "call_id",
                "AUDIO-" + uuid4().hex[:12]
            )

            # Customer-only audio cannot establish
            # whether an agent followed safety policies

            if speaker == "customer":

                if result.get("status") == "SAFE":

                    result["status"] = "REVIEW"

                    result["reason"] = (
                        "Customer-only recording. "
                        "Agent safety could not be verified."
                    )

            # Store sanitized audit metadata

            audit_storage.save(
                result,
                "audio"
            )

            # Return analysis to dashboard

            self.send_json(result)

        except ImportError:

            self.send_json({
                "error": (
                    "Audio AI dependencies are missing. "
                    "Install requirements-audio.txt."
                )
            }, 503)

        except (ValueError, TypeError):

            self.send_json({
                "error": "Invalid audio input."
            }, 400)

        except Exception as error:

            print(
                "Audio audit failed:",
                type(error).__name__
            )

            self.send_json({
                "error": (
                    "Audio processing failed. "
                    "Check the server terminal."
                )
            }, 500)

        finally:

            # Delete temporary recording

            if temp_path is not None:

                try:

                    temp_path.unlink(
                        missing_ok=True
                    )

                except OSError:

                    print(
                        "Warning: Temporary audio "
                        "file cleanup failed."
                    )


    # ======================================
    # SEMANTIC AI SAFETY ANALYSIS
    # ======================================

    def handle_semantic_audit(self):

        try:

            length = int(
                self.headers.get("Content-Length", "0")
            )

            if not 0 < length <= 65536:

                self.send_json({
                    "error": "Invalid request size."
                }, 400)

                return

            raw_data = self.rfile.read(length)

            if len(raw_data) != length:

                self.send_json({
                    "error": "Incomplete request."
                }, 400)

                return

            data = json.loads(raw_data)

            if not isinstance(data, dict):

                self.send_json({
                    "error": "Invalid JSON input."
                }, 400)

                return

            text = data.get("text", "")

            if not isinstance(text, str) or not text.strip():

                self.send_json({
                    "error": "Text is required."
                }, 400)

                return

            text = text.strip()

            if len(text) > 1000:

                self.send_json({
                    "error": "Maximum 1000 characters."
                }, 400)

                return

            # Create agent conversation

            call = Call(
                call_id="AI-" + uuid4().hex[:12],
                messages=[
                    Message(
                        speaker=Speaker.AGENT,
                        text=text
                    )
                ]
            )

            # Perform hybrid safety analysis

            result = hybrid_engine.audit(call)

            # Convert enums into JSON-compatible values

            result = json.loads(
                json.dumps(
                    result,
                    default=json_serializer
                )
            )

            # Store semantic audit metadata

            audit_storage.save(
                result,
                "semantic"
            )

            # Return result to dashboard

            self.send_json(result)

        except (
            ValueError,
            TypeError,
            AttributeError
        ):

            self.send_json({
                "error": "Invalid input."
            }, 400)

        except Exception as error:

            print(
                "Semantic audit error:",
                type(error).__name__
            )

            self.send_json({
                "error": "Semantic analysis failed."
            }, 500)


    # ======================================
    # GET API ENDPOINTS
    # ======================================

    def do_GET(self):

        try:

            # Advanced audit history

            if self.path == "/api/advanced-history":

                self.send_json(
                    audit_storage.history()
                )

            # Advanced audit statistics

            elif self.path == "/api/advanced-summary":

                self.send_json(
                    audit_storage.summary()
                )

            # Original transcript summary

            elif self.path == "/api/summary":

                self.send_json(
                    database.get_summary()
                )

            # Recent policy violations

            elif self.path == "/api/violations":

                self.send_json(
                    database.get_recent_violations()
                )

            # Policy distribution

            elif self.path == "/api/policies":

                self.send_json(
                    database.get_policy_distribution()
                )

            # Performance benchmark

            elif self.path == "/api/benchmark":

                report = (
                    ROOT / "reports"
                    / "benchmark_results.json"
                )

                # Fall back to the 100,000-call report

                if not report.exists():

                    report = (
                        ROOT / "reports"
                        / "benchmark_100k.json"
                    )

                if report.exists():

                    self.send_json(
                        json.loads(
                            report.read_text(
                                encoding="utf-8"
                            )
                        )
                    )

                else:

                    self.send_json({
                        "error": "Benchmark not available"
                    }, 404)

            # Unknown API endpoint

            elif self.path.startswith("/api/"):

                self.send_json({
                    "error": "Unknown endpoint"
                }, 404)

            # Serve dashboard files

            else:

                super().do_GET()

        except Exception as error:

            print(
                "GET request failed:",
                type(error).__name__
            )

            self.send_json({
                "error": "Unable to retrieve requested data."
            }, 500)


    # ======================================
    # POST API ENDPOINTS
    # ======================================

    def do_POST(self):

        # Semantic AI analysis

        if self.path == "/api/semantic-audit":

            self.handle_semantic_audit()

            return

        # Audio AI analysis

        if self.path == "/api/audio-audit":

            self.handle_audio_audit()

            return

        # Validate endpoint

        if self.path != "/api/audit":

            self.send_json({
                "error": "Unknown endpoint"
            }, 404)

            return

        # ==================================
        # ORIGINAL TRANSCRIPT AUDIT
        # ==================================

        try:

            length = int(
                self.headers.get("Content-Length", "0")
            )

            if not 0 < length <= 1000000:

                self.send_json({
                    "error": "Invalid request size"
                }, 400)

                return

            raw_data = self.rfile.read(length)

            if len(raw_data) != length:

                self.send_json({
                    "error": "Incomplete request."
                }, 400)

                return

            payload = json.loads(raw_data)

            if not isinstance(payload, dict):

                raise ValueError(
                    "Invalid conversation."
                )

            if not isinstance(
                payload.get("call_id"), str
            ) or not payload["call_id"].strip():

                raise ValueError(
                    "Invalid call ID."
                )

            if not isinstance(
                payload.get("messages"), list
            ) or not payload["messages"]:

                raise ValueError(
                    "Conversation messages required."
                )

            # Construct conversation object

            call = Call(
                call_id=payload["call_id"],
                messages=[
                    Message(
                        speaker=Speaker(
                            message["speaker"]
                        ),
                        text=message["text"]
                    )
                    for message in payload["messages"]
                ]
            )

            # Perform policy verification

            result = engine.audit(call)

            # Save original transcript audit

            database.save_result(result)

            # Return result

            self.send_json(
                asdict(result)
            )

        except (
            ValueError,
            KeyError,
            TypeError,
            AttributeError
        ):

            self.send_json({
                "error": "Invalid conversation input"
            }, 400)

        except Exception as error:

            print(
                "Transcript audit failed:",
                type(error).__name__
            )

            self.send_json({
                "error": "Internal audit error"
            }, 500)


# ==========================================
# START VOICEGUARD AI SERVER
# ==========================================

def main():

    handler = partial(
        VoiceGuardHandler,
        directory=str(ROOT / "dashboard")
    )

    server = ThreadingHTTPServer(
        ("127.0.0.1", 8000),
        handler
    )

    print("=" * 60)
    print("VOICEGUARD AI SERVER")
    print("=" * 60)

    print("Dashboard: http://127.0.0.1:8000")

    print("\nAvailable Features:")

    print("[+] Transcript Safety Verification")
    print("[+] Policy Invariant Verification")
    print("[+] AI Audio Recognition")
    print("[+] Semantic AI Analysis")
    print("[+] Hybrid Safety Engine")
    print("[+] SQLite Audit History")
    print("[+] Performance Benchmark API")

    print("\nAvailable API Endpoints:")

    print("GET  /api/summary")
    print("GET  /api/violations")
    print("GET  /api/policies")
    print("GET  /api/benchmark")
    print("GET  /api/advanced-history")
    print("GET  /api/advanced-summary")

    print("POST /api/audit")
    print("POST /api/audio-audit")
    print("POST /api/semantic-audit")

    print("\nPress Ctrl+C to stop the server.")

    print("=" * 60)

    try:

        server.serve_forever()

    except KeyboardInterrupt:

        print("\nStopping VoiceGuard AI server...")

    finally:

        server.server_close()

        print("Server stopped.")


if __name__ == "__main__":

    main()
