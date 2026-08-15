import json
import requests
import time
  # Replace with your actual function

def normalize(s):
    return "".join(s.split())

with open("test.json") as f:
    test_cases = json.load(f)
    
N = len(test_cases)
correct = 0

for i, case in enumerate(test_cases, 1):
    url = "http://localhost:5000/test"
    data = {
        "query": case['input']
    }
    result = requests.post(url, data=data)
    time.sleep(3)
    expected = case["expected_rego"].strip()

    print(f"Test Case {i}: {case['input']}")
    # print(result.json()['ans'])
    # print(expected)
    if normalize(result.json()['ans']) == normalize(expected):
        print("✅ PASS")
        correct += 1
    else:
        print("❌ FAIL")
        print("Expected:\n", expected)
        print("Got:\n", result.json()['ans'])
    print("-" * 40)
print(f"accuracy = {(correct*100)/N}")



