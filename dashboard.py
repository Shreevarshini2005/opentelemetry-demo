from flask import Flask, render_template_string
import json
import os

app = Flask(__name__)

STORAGE_DIR = "storage"


def load_jsonl(filename):

    filepath = os.path.join(STORAGE_DIR, filename)

    records = []

    if not os.path.exists(filepath):
        return records

    with open(filepath, "r") as file:

        for line in file:

            try:
                records.append(json.loads(line))

            except Exception:
                pass

    return records


HTML = """
<!DOCTYPE html>

<html>

<head>

    <title>AIOps Incident Dashboard</title>

    <meta charset="UTF-8">

    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">

    <style>

        body {
            font-family: Arial, sans-serif;
            margin: 0;
            background: #f4f6f8;
            color: #222;
        }

        .header {
            background: #1f2937;
            color: white;
            padding: 25px;
        }

        .header h1 {
            margin: 0;
        }

        .header p {
            margin-top: 8px;
            color: #d1d5db;
        }

        .container {
            padding: 25px;
        }

        .cards {
            display: grid;
            grid-template-columns:
                repeat(auto-fit, minmax(180px, 1fr));

            gap: 18px;
            margin-bottom: 25px;
        }

        .card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow:
                0 2px 8px rgba(0,0,0,0.08);
        }

        .card h3 {
            margin: 0;
            color: #6b7280;
            font-size: 14px;
        }

        .number {
            font-size: 32px;
            font-weight: bold;
            margin-top: 10px;
        }

        .section {
            background: white;
            padding: 20px;
            margin-bottom: 25px;
            border-radius: 10px;
            box-shadow:
                0 2px 8px rgba(0,0,0,0.08);
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        th,
        td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e5e7eb;
        }

        th {
            background: #f9fafb;
        }

        .critical {
            font-weight: bold;
        }

        .high {
            font-weight: bold;
        }

        .medium {
            font-weight: bold;
        }

        .low {
            font-weight: bold;
        }

        .rca {
            white-space: pre-wrap;
            line-height: 1.5;
        }

    </style>

</head>


<body>


<div class="header">

    <h1>Automated AIOps Incident Dashboard</h1>

    <p>
        Anomaly Detection, Incident Correlation
        and AI-Based Root Cause Analysis
    </p>

</div>


<div class="container">


    <div class="cards">


        <div class="card">

            <h3>Total Anomalies</h3>

            <div class="number">
                {{ anomalies }}
            </div>

        </div>


        <div class="card">

            <h3>Total Incidents</h3>

            <div class="number">
                {{ total_incidents }}
            </div>

        </div>


        <div class="card">

            <h3>Correlated Groups</h3>

            <div class="number">
                {{ correlated_groups }}
            </div>

        </div>


        <div class="card">

            <h3>Critical Incidents</h3>

            <div class="number">
                {{ critical }}
            </div>

        </div>


    </div>


    <div class="section">

        <h2>Correlated Incidents</h2>


        <table>

            <tr>

                <th>Correlation ID</th>

                <th>Metric</th>

                <th>Incident Count</th>

                <th>Severity</th>

                <th>Status</th>

            </tr>


            {% for incident in correlated %}

            <tr>

                <td>
                    {{ incident.correlation_id }}
                </td>

                <td>
                    {{ incident.metric_name }}
                </td>

                <td>
                    {{ incident.incident_count }}
                </td>

                <td class="{{ incident.highest_severity|lower }}">
                    {{ incident.highest_severity }}
                </td>

                <td>
                    {{ incident.status }}
                </td>

            </tr>

            {% endfor %}

        </table>

    </div>


    <div class="section">

        <h2>AI-Based Root Cause Analysis</h2>


        {% for rca in rca_results %}


        <div style="
            border: 1px solid #e5e7eb;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 8px;
        ">


            <h3>
                {{ rca.correlation_id }}
                —
                {{ rca.metric_name }}
            </h3>


            <p>

                <strong>Severity:</strong>

                {{ rca.highest_severity }}

            </p>


            <div class="rca">

                {{ rca.rca_analysis }}

            </div>


        </div>


        {% endfor %}

    </div>


    <div class="section">

        <h2>Recommended Remediation</h2>


        <table>

            <tr>

                <th>Correlation ID</th>

                <th>Metric</th>

                <th>Severity</th>

                <th>Recommended Action</th>

                <th>Status</th>

            </tr>


            {% for remediation in remediation_results %}

            <tr>

                <td>
                    {{ remediation.correlation_id }}
                </td>

                <td>
                    {{ remediation.metric_name }}
                </td>

                <td>
                    {{ remediation.severity }}
                </td>

                <td>
                    {{ remediation.recommended_action }}
                </td>

                <td>
                    {{ remediation.status }}
                </td>

            </tr>

            {% endfor %}

        </table>

    </div>


</div>


</body>

</html>
"""


@app.route("/")
def dashboard():

    anomalies = load_jsonl(
        "anomalies.jsonl"
    )

    incidents = load_jsonl(
        "incidents.jsonl"
    )

    correlated = load_jsonl(
        "correlated_incidents.jsonl"
    )

    rca_results = load_jsonl(
        "llm_rca_results.jsonl"
    )

    remediation_results = load_jsonl(
        "remediation_results.jsonl"
    )


    # Count only records explicitly marked as anomalies.
    anomaly_count = sum(
        1
        for record in anomalies
        if record.get("anomaly") is True
    )


    critical_count = sum(
        1
        for incident in incidents
        if incident.get("severity") == "CRITICAL"
    )


    return render_template_string(

        HTML,

        anomalies=anomaly_count,

        total_incidents=len(incidents),

        correlated_groups=len(correlated),

        critical=critical_count,

        correlated=correlated,

        rca_results=rca_results,

        remediation_results=remediation_results

    )


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5050,
        debug=False
    )