import json

INCIDENT_FILE = "storage/incidents.jsonl"


def load_incidents():

    incidents = []

    with open(INCIDENT_FILE, "r") as input_file:

        for line in input_file:

            try:
                incident = json.loads(line)
                incidents.append(incident)

            except Exception as error:
                print("Error reading incident:", error)

    return incidents


def search_similar_incidents(incidents, metric_name):

    matching_incidents = []

    for incident in incidents:

        if incident.get("metric_name") == metric_name:
            matching_incidents.append(incident)

    # Rank matching incidents by anomaly score
    matching_incidents.sort(
        key=lambda incident: float(
            incident.get("anomaly_score", 0)
        ),
        reverse=True
    )

    return matching_incidents


if __name__ == "__main__":

    incidents = load_incidents()

    print("\n========== RAG HISTORICAL INCIDENTS ==========")
    print("Historical incidents loaded:", len(incidents))

    if incidents:

        current_metric = incidents[0].get("metric_name")

        print("\nSearching for previous incidents related to:")
        print(current_metric)

        similar_incidents = search_similar_incidents(
            incidents,
            current_metric
        )

        print("\n----- RANKED HISTORICAL INCIDENTS -----")
        print("Similar incidents found:", len(similar_incidents))

        for incident in similar_incidents[:5]:

            print("Incident ID:", incident.get("incident_id"))
            print("Metric:", incident.get("metric_name"))
            print("Severity:", incident.get("severity"))
            print("Anomaly score:", incident.get("anomaly_score"))
            print("----------------------------------")

    else:

        print("No historical incidents found.")