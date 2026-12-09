import json
import requests

CORRELATION_FILE = "storage/correlated_incidents.jsonl"
INCIDENT_FILE = "storage/incidents.jsonl"
RCA_EVIDENCE_FILE = "storage/rca_evidence.jsonl"
LLM_RCA_FILE = "storage/llm_rca_results.jsonl"

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2:3b"


def load_jsonl(file_path):

    records = []

    with open(file_path, "r") as input_file:

        for line in input_file:

            try:
                record = json.loads(line)
                records.append(record)

            except Exception as error:
                print("Error reading record:", error)

    return records


def find_incident_evidence(incidents, metric_name):

    evidence = []

    for incident in incidents:

        if incident.get("metric_name") == metric_name:

            evidence.append({
                "incident_id": incident.get("incident_id"),
                "timestamp": incident.get("timestamp"),
                "current_value": incident.get("current_value"),
                "baseline_mean": incident.get("baseline_mean"),
                "baseline_std_dev": incident.get("baseline_std_dev"),
                "anomaly_score": incident.get("anomaly_score"),
                "severity": incident.get("severity")
            })

    return evidence


def create_rca_evidence(correlated_incident, evidence):

    metric_name = correlated_incident.get("metric_name")

    highest_severity = correlated_incident.get(
        "highest_severity"
    )

    evidence_package = {
        "correlation_id": correlated_incident.get(
            "correlation_id"
        ),
        "metric_name": metric_name,
        "incident_count": correlated_incident.get(
            "incident_count"
        ),
        "highest_severity": highest_severity,
        "historical_evidence": evidence
    }

    return evidence_package


def generate_llm_rca(evidence_package):

    prompt = f"""
You are an AIOps Root Cause Analysis assistant.

Analyze ONLY the incident evidence provided below.

Your goal is to identify the most likely explanation for the
observed anomaly.

STRICT RULES:

1. Use only information contained in the evidence.
2. Do not invent system conditions that are not provided.
3. Do not assume malicious activity, overheating, memory leaks,
   network congestion, configuration problems, software bugs,
   or any other specific cause unless the evidence directly
   supports that conclusion.
4. A high anomaly score proves that the metric is abnormal.
   It does NOT by itself prove the underlying root cause.
5. If the available evidence is insufficient to identify a
   specific root cause, explicitly say:
   "Insufficient evidence to determine the exact root cause."
6. Separate observed facts from your interpretation.
7. Do not present a probable cause as a confirmed root cause.
8. Confidence must reflect the amount and quality of evidence.
9. Recommended remediation must be directly related to the
   observed metric anomaly and must be presented as a
   recommendation, not as a guaranteed fix.

Return exactly these sections:

Probable Root Cause:
Supporting Evidence:
Confidence:
Recommended Remediation:

Incident evidence:

{json.dumps(evidence_package, indent=2)}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=300
    )

    response.raise_for_status()

    result = response.json()

    return result.get("response", "").strip()


if __name__ == "__main__":

    correlated_incidents = load_jsonl(
        CORRELATION_FILE
    )

    incidents = load_jsonl(
        INCIDENT_FILE
    )

    print("\n========== RCA EVIDENCE GENERATION ==========")

    print(
        "Correlated incident groups:",
        len(correlated_incidents)
    )

    print(
        "Incident evidence records:",
        len(incidents)
    )

    evidence_packages = []

    with open(RCA_EVIDENCE_FILE, "w") as output_file:

        for correlated in correlated_incidents:

            metric_name = correlated.get(
                "metric_name"
            )

            evidence = find_incident_evidence(
                incidents,
                metric_name
            )

            rca_evidence = create_rca_evidence(
                correlated,
                evidence
            )

            output_file.write(
                json.dumps(rca_evidence) + "\n"
            )

            evidence_packages.append(
                rca_evidence
            )

    print(
        "\nRCA evidence packages created:",
        len(evidence_packages)
    )

    print(
        "RCA evidence file:",
        RCA_EVIDENCE_FILE
    )

    print("\n========== LOCAL LLM RCA ==========")

    print("LLM model:", OLLAMA_MODEL)
    print("LLM server:", OLLAMA_URL)

    llm_results = []

    with open(LLM_RCA_FILE, "w") as output_file:

        for index, evidence_package in enumerate(
            evidence_packages,
            start=1
        ):

            print(
                f"\nAnalyzing incident group {index} "
                f"of {len(evidence_packages)}..."
            )

            try:

                rca_response = generate_llm_rca(
                    evidence_package
                )

                result = {
                    "correlation_id":
                        evidence_package.get(
                            "correlation_id"
                        ),
                    "metric_name":
                        evidence_package.get(
                            "metric_name"
                        ),
                    "highest_severity":
                        evidence_package.get(
                            "highest_severity"
                        ),
                    "llm_model": OLLAMA_MODEL,
                    "rca_analysis": rca_response
                }

                output_file.write(
                    json.dumps(result) + "\n"
                )

                llm_results.append(result)

                print("RCA generated successfully.")

            except Exception as error:

                print(
                    "Error generating RCA:",
                    error
                )

    print("\n========== LLM RCA COMPLETED ==========")

    print(
        "RCA results generated:",
        len(llm_results)
    )

    print(
        "Results saved to:",
        LLM_RCA_FILE
    )

    print("\n----- SAMPLE LLM RCA -----")

    if llm_results:

        print(
            json.dumps(
                llm_results[0],
                indent=2
            )
        )