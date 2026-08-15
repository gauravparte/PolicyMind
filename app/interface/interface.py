from flask import Flask, render_template, request
from nlu.nlu import process_intent
from policy.policy_generator import generate_rego_policy, build_rego_policy_block_test
import requests
import os

app = Flask(__name__, template_folder='templates')
app.secret_key = "supersecret"  

SIMULATOR_URL = "http://ibn_simulator:5001/evaluate"
OPA_POLICY_URL = "http://opa_server:8181/v1/policies/generated"


flow_history = []

@app.route('/', methods=['GET', 'POST'])
def index():
    query = None
    parsed_intent = None
    error_message = None
    simulator_result = None
    opa_response = None

    if request.method == 'POST':
        query = request.form.get('query')

        try:
            if query:
                parsed_intent = process_intent(query)

                if parsed_intent:
                    policy_file = "/policies/generated_policy.rego"
                    generate_rego_policy(parsed_intent, policy_file)

                    # upload Rego policy to OPA
                    try:
                        with open(policy_file, 'r') as f:
                            policy_code = f.read()
                        headers = {'Content-Type': 'text/plain'}
                        response = requests.put(OPA_POLICY_URL, data=policy_code.strip(), headers=headers, timeout=5)
                        response.raise_for_status()
                        opa_response = response.json()
                        if opa_response == "" or opa_response is None:
                            opa_response = "Successfully Uploaded Rule to Engine!"
                    except Exception as e:
                        error_message = f"Error uploading policy to OPA: {e}"

                    # calling simulator
                    try:
                        response = requests.post(SIMULATOR_URL, json=parsed_intent, timeout=5)
                        response.raise_for_status()
                        sim_response = response.json()
                        simulator_result = sim_response.get("result", "No result from simulator")
                    except Exception as e:
                        error_message = f"Error sending flow to simulator: {e}"

                    # store in memory
                    flow_history.append({
                        "source_ip": parsed_intent.get("source_ip"),
                        "destination_ip": parsed_intent.get("destination_ip"),
                        "protocol": parsed_intent.get("protocol"),
                        "port": parsed_intent.get("port"),
                        "action": parsed_intent.get("action"),
                        "decision": simulator_result
                    })

        except ValueError as e:
            error_message = str(e)
            parsed_intent = None

    return render_template(
        'form.html',
        query=query,
        parsed_intent=parsed_intent,
        simulator_result=simulator_result,
        error_message=error_message,
        opa_response=opa_response,
        flow_history=flow_history
    )

@app.route("/policies", methods=["GET"])
def show_policies():
    policy_file = "/policies/generated_policy.rego"
    if os.path.exists(policy_file):
        with open(policy_file, "r") as f:
            content = f.read()
    else:
        content = "No policies defined yet."
    return render_template("policies.html", content=content)

@app.route('/login', methods=['GET'])
def login():
    return render_template('login.html')

@app.route('/signup', methods=['GET'])
def signup():
    return render_template('signup.html')


# use the following ONLY for testing. Use above for PROD
@app.route('/test', methods=['GET', 'POST'])
def test_prompts():
    query = None
    parsed_intent = None
    error_message = None
    simulator_result = None
    opa_response = None

    if request.method == 'POST':
        query = request.form.get('query')
        try:
            parsed_intent = process_intent(query)
            ans = build_rego_policy_block_test(parsed_intent)
            return {'ans': ans}
        except ValueError as e:
            error_message = str(e)
            parsed_intent = None
            return {'ans': ""}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
