import argparse
import json
import statistics
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import matplotlib
import requests

matplotlib.use("Agg")  # Non-interactive backend so chart generation works reliably everywhere
import matplotlib.pyplot as plt

OUTPUT_CHART = Path(__file__).parent / "student_scores_chart.png"

MOCK_API_PAYLOAD = {
    "assessment": "AI & Security Foundations Assessment",
    "students": [
        {"name": "Aarav", "score": 88},
        {"name": "Diya", "score": 94},
        {"name": "Rohan", "score": 76},
        {"name": "Sneha", "score": 91},
        {"name": "Kabir", "score": 68},
        {"name": "Meera", "score": 84},
        {"name": "Vikram", "score": 79},
        {"name": "Ananya", "score": 96},
        {"name": "Siddharth", "score": 72},
        {"name": "Priya", "score": 85},
    ],
}


class _MockScoresHandler(BaseHTTPRequestHandler):
    """Lightweight local REST endpoint returning student test scores as JSON."""

    def do_GET(self) -> None:
        if self.path == "/api/students/scores":
            body = json.dumps(MOCK_API_PAYLOAD).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress default HTTP access logs to keep terminal output clean
        return


def start_mock_api() -> tuple[HTTPServer, str]:
    """Start the local mock REST API on an available ephemeral port."""
    server = HTTPServer(("127.0.0.1", 0), _MockScoresHandler)
    port = server.server_port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}/api/students/scores"


def fetch_and_validate_scores(api_url: str) -> list[dict[str, Any]]:
    """Fetch student scores from a REST API and validate every record."""
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f"API request failed: {exc}") from exc

    raw_records = payload.get("students", []) if isinstance(payload, dict) else payload
    if not isinstance(raw_records, list):
        raise ValueError("Unexpected API payload format: expected a list of student records.")

    valid_records: list[dict[str, Any]] = []
    skipped = 0

    for item in raw_records:
        if not isinstance(item, dict):
            skipped += 1
            continue

        name = str(item.get("name", "")).strip()
        score = item.get("score")

        # Explicitly exclude booleans because bool is a subclass of int in Python
        is_valid_score = (
            not isinstance(score, bool)
            and isinstance(score, (int, float))
            and 0 <= score <= 100
        )

        if not name or not is_valid_score:
            skipped += 1
            continue

        valid_records.append({"name": name, "score": float(score)})

    if skipped:
        print(f"Warning: Skipped {skipped} malformed or out-of-range record(s).")

    if not valid_records:
        raise ValueError("No valid student score records returned by the API.")

    return valid_records


def create_bar_chart(
    records: list[dict[str, Any]], avg_score: float, output_path: Path
) -> None:
    """Generate a clean, color-coded bar chart comparing each student to the class average."""
    sorted_records = sorted(records, key=lambda r: r["score"], reverse=True)
    names = [r["name"] for r in sorted_records]
    scores = [r["score"] for r in sorted_records]
    colors = ["#1f77b4" if s >= avg_score else "#94a3b8" for s in scores]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(names, scores, color=colors, edgecolor="#1e293b", linewidth=0.7, width=0.62)

    # Average reference line
    ax.axhline(
        avg_score,
        color="#dc2626",
        linestyle="--",
        linewidth=1.8,
        label=f"Average Score ({avg_score:.2f})",
    )

    # Exact score labels above each bar
    for bar, score in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{score:.0f}",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
        )

    ax.set_title("Student Test Scores vs. Class Average", fontsize=14, fontweight="bold", pad=14)
    ax.set_xlabel("Student", fontsize=11, labelpad=8)
    ax.set_ylabel("Test Score (0–100)", fontsize=11)
    ax.set_ylim(0, 110)
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=25, ha="right")
    ax.legend(loc="upper right", frameon=True)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch student test scores from a REST API, compute average, and plot a bar chart."
    )
    parser.add_argument(
        "--api-url",
        type=str,
        default=None,
        help="Optional external REST API endpoint. Uses a built-in local mock REST API if omitted.",
    )
    args = parser.parse_args()

    mock_server: HTTPServer | None = None
    try:
        if args.api_url:
            api_url = args.api_url
        else:
            mock_server, api_url = start_mock_api()

        print(f"Fetching student scores from: {api_url}")
        records = fetch_and_validate_scores(api_url)
    finally:
        if mock_server is not None:
            mock_server.shutdown()
            mock_server.server_close()

    scores = [r["score"] for r in records]
    avg_score = statistics.mean(scores)
    top_student = max(records, key=lambda r: r["score"])
    lowest_student = min(records, key=lambda r: r["score"])

    print(f"Valid students processed : {len(records)}")
    print(f"Average test score       : {avg_score:.2f}")
    print(f"Highest score            : {top_student['name']} ({top_student['score']:.0f})")
    print(f"Lowest score             : {lowest_student['name']} ({lowest_student['score']:.0f})")

    create_bar_chart(records, avg_score, OUTPUT_CHART)
    print(f"Bar chart saved to       : {OUTPUT_CHART}")


if __name__ == "__main__":
    main()