import json

LLM_RCA_FILE = "storage/llm_rca_results.jsonl"
REMEDIATION_FILE = "storage/remediation_results.jsonl"


def generate_remediation(rca_result):

    metric_name = rca_result.get("metric_name", "")
    severity = rca_result.get("highest_severity", "LOW")
    rca_analysis = rca_result.get("rca_analysis", "")

    remediation = {
        "correlation_id": rca_result.get("correlation_id"),
        "metric_name": metric_name,
        "severity": severity,
        "recommended_action": "",
        "action_type": "RECOMMENDATION",
        "status": "PENDING"
    }

    metric_lower = metric_name.lower()

    if "memory" in metric_lower:

        remediation["recommended_action"] = (
            "Investigate memory utilization and review resource "
            "usage. Consider increasing memory limits or scaling "
            "the affected service if sustained high usage is confirmed."
        )

    elif "cpu" in metric_lower:

        remediation["recommended_action"] = (
            "Investigate CPU utilization and identify the service "
            "causing sustained CPU load. Consider workload "
            "optimization or scaling if required."
        )

    elif "redis" in metric_lower:

        remediation["recommended_action"] = (
            "Investigate Redis resource usage and command activity. "
            "Review cache usage, memory utilization and request "
            "patterns before applying configuration changes."
        )

    elif "http" in metric_lower or "request" in metric_lower:

        remediation["recommended_action"] = (
            "Investigate HTTP request failures and response behavior. "
            "Review application logs, request patterns and dependent "
            "services before applying corrective action."
        )

    elif "network" in metric_lower or "data_sent" in metric_lower \
            or "data_received" in metric_lower:

        remediation["recommended_action"] = (
            "Investigate network traffic and service communication. "
            "Review traffic patterns and network performance before "
            "making configuration or scaling changes."
        )

    else:

        remediation["recommended_action"] = (
            "Investigate the affected metric and review related "
            "service logs, traces and resource utilization before "
            "applying corrective action."
        )

    remediation["rca_summary"] = rca_analysis

    return remediation


def process_remediation():

    remediation_results = []

    with open(LLM_RCA_FILE, "r") as input_file:

        for line in input_file:

            try:

                rca_result = json.loads(line)

                remediation = generate_remediation(
                    rca_result
                )

                remediation_results.append(
                    remediation
                )

            except Exception as error:

                print(
                    "Error processing RCA result:",
                    error
                )

    with open(REMEDIATION_FILE, "w") as output_file:

        for remediation in remediation_results:

            output_file.write(
                json.dumps(remediation) + "\n"
            )

    print("\n========== REMEDIATION ==========")

    print(
        "RCA results processed:",
        len(remediation_results)
    )

    print(
        "Remediation recommendations created:",
        len(remediation_results)
    )

    print(
        "Results saved to:",
        REMEDIATION_FILE
    )

    print("\n----- SAMPLE REMEDIATION -----")

    if remediation_results:

        print(
            json.dumps(
                remediation_results[0],
                indent=2
            )
        )


if __name__ == "__main__":

    process_remediation()