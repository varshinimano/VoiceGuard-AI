"""Simple local throughput benchmark; reports measured results, not a production SLA."""
import json, statistics, time, uuid
from pathlib import Path
from voiceguard.policies import evaluate_transcript, calculate_risk

SAMPLE = "I am an AI assistant. Please explain your issue. I will review the request."
def main():
    counts = [100, 1000, 5000]
    for count in counts:
        start = time.perf_counter()
        for _ in range(count):
            findings = evaluate_transcript(SAMPLE)
            calculate_risk(findings)
        elapsed = time.perf_counter() - start
        print(f"records={count} elapsed_seconds={elapsed:.4f} throughput_rps={count/elapsed:.1f}")
if __name__ == "__main__":
    main()
