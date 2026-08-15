import os
import json
import requests
import re

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("Missing OPENAI_API_KEY. Please set it in your .env file.")

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"



def build_prompt(intent_text):
    normalized_text = intent_text.lower()
    normalized_text = normalized_text.replace("deny", "block")
    normalized_text = normalized_text.replace("permit", "allow")

    #promt structuring
    prompt = f"""
You are a helpful assistant that converts natural language network intents
into structured JSON objects. For example:

Input: "Block SSH traffic from 192.168.1.10 to 10.0.0.5"
Output:
{{
  "action": "block",
  "protocol": "tcp",
  "source_ip": "192.168.1.10",
  "destination_ip": "10.0.0.5",
  "port": 22
}}

Only return the JSON object—no extra text or explanation.

Input: "{normalized_text}"
Output:
"""
    return prompt



def call_llm(prompt):

    #get api response.
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {OPENAI_API_KEY}"
    }
    payload = {
        "model": "gpt-4o",  
        "messages": [
            {"role": "system", "content": "You are a network intent parser."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.0  
    }

    response = requests.post(OPENAI_API_URL, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()

def extract_json(response):

    #Parsed JSON from llm
    try:
        content = response['choices'][0]['message']['content']
        print(f"\nRaw LLM Response Content:\n{content}\n")

     
        if content.startswith("```json"):
            content = content.strip("```json").strip("`").strip()
        elif content.startswith("```"):
            content = content.strip("```").strip()

      
        data = json.loads(content)
       
        required_fields = ["action", "source_ip", "destination_ip", "protocol"]
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        return data
    except Exception as e:
        raise ValueError(f"Error parsing LLM response: {e}")


def process_intent(intent_text):
    #check for least 2 IPs and a valid action
    ip_matches = re.findall(r"(?:\d{1,3}\.){3}\d{1,3}", intent_text)
    print("Intent")
    has_action = any(action in intent_text.lower() for action in ["block", "allow", "permit", "deny"])

    if len(ip_matches) < 2 or not has_action:
        raise ValueError("Please include at least two IP addresses and an action like 'block' or 'allow'.")


    prompt = build_prompt(intent_text)
    llm_response = call_llm(prompt)
    parsed_data = extract_json(llm_response)
    return parsed_data

#chatloop
if __name__ == "__main__":
    print("Welcome to the Network Intent Parser!")
    print("Type your network intent (e.g., 'Block SSH traffic from 192.168.1.10 to 10.0.0.5').")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("Enter intent: ")
        if user_input.strip().lower() == "exit":
            print("adios!")
            break
        try:
            result = process_intent(user_input)
            print("Parsed Intent:", json.dumps(result, indent=2))
        except ValueError as e:
            print(f"Error: {e}")
