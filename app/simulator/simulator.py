import requests
from flask import Flask, request, jsonify

class Flow:
    """
    Represents a single network flow with source, destination, action, protocol, and optional port.
    """
    def __init__(self, source_ip, destination_ip, action="allow", protocol="tcp", port=None):
        self.source_ip = source_ip
        self.destination_ip = destination_ip
        self.action = action
        self.protocol = protocol
        self.port = port

    def to_json(self):
        """
        Converts the flow to a JSON-compatible dictionary.
        """
        data = {
            "source_ip": self.source_ip,
            "destination_ip": self.destination_ip,
            "action": self.action,
            "protocol": self.protocol
        }
        if self.port:
            data["port"] = self.port
        return data

class Simulator:
    """
    Simulates a set of flows, evaluates them via OPA, and logs decisions.
    """
    def __init__(self, opa_url="http://opa_server:8181/v1/data/network/policy/allow"):
        self.opa_url = opa_url
        self.results = []

    def evaluate_flow(self, flow):
        """
        Sends a single flow to OPA and logs the decision.
        """
        payload = flow.to_json()
        try:
            response = requests.post(self.opa_url, json=payload)
            response.raise_for_status()
            decision = response.json().get("result", False)
            status = "ALLOWED" if decision else "BLOCKED"
            print(f"Flow {flow.source_ip}:{flow.port} -> {flow.destination_ip}:{flow.port} "
                  f"({flow.protocol.upper()}): {'ALLOWED' if decision else 'BLOCKED'}")
            self.results.append((flow, decision))
            return decision
        except requests.RequestException as e:
            print(f"OPA Error: {e}")
            self.results.append((flow, "ERROR"))
            return "ERROR"

    def summary(self):
        """
        Returns a summary of all evaluated flows.
        """
        allowed = sum(1 for _, decision in self.results if decision is True)
        blocked = sum(1 for _, decision in self.results if decision is False)
        errors = sum(1 for _, decision in self.results if decision == "ERROR")
        return {
            "allowed": allowed,
            "blocked": blocked,
            "errors": errors
        }

    def reset(self):
        """
        Resets the results list.
        """
        self.results = []

# Flask API
app = Flask(__name__)
simulator = Simulator()

@app.route("/evaluate", methods=["POST"])
def evaluate():
    """
    Accepts a JSON payload with a flow and evaluates it via OPA.
    """
    try:
        payload = request.get_json(force=True)
        flow = Flow(
            source_ip=payload.get("source_ip"),
            destination_ip=payload.get("destination_ip"),
            action=payload.get("action", "allow"),
            protocol=payload.get("protocol", "tcp"),
            port=payload.get("port")
        )
        decision = simulator.evaluate_flow(flow)
        return jsonify({"result": decision}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/summary", methods=["GET"])
def get_summary():
    allowed = sum(1 for _, decision in simulator.results if decision is True)
    blocked = sum(1 for _, decision in simulator.results if decision is False)
    errors = sum(1 for _, decision in simulator.results if decision == "ERROR")
    return jsonify({"allowed": allowed, "blocked": blocked, "errors": errors})

@app.route("/reset", methods=["POST"])
def reset():
    """
    Resets the simulator's stored results.
    """
    simulator.reset()
    return jsonify({"message": "Simulator results reset."}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)