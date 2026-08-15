import os
import re

def generate_rego_policy(flow_json, output_file="./policies/generated_policy.rego"):
    action = flow_json.get("action", "").lower()
    if action not in ["allow", "block"]:
        print("Skipping policy generation: unrecognized action.")
        return

    prefix = "allow" if action == "allow" else "block"
    opposite_prefix = "block" if action == "allow" else "allow"

    #build a flow identifier
    flow_id = f"{flow_json['source_ip'].replace('.', '_')}_{flow_json['destination_ip'].replace('.', '_')}"
    if flow_json.get("port"):
        flow_id += f"_{flow_json['port']}"
    if flow_json.get("protocol") and flow_json["protocol"] != "all":
        flow_id += f"_{flow_json['protocol']}"

    rule_id = f"{prefix}_{flow_id}"
    opposite_rule_id = f"{opposite_prefix}_{flow_id}"

    #load content
    if os.path.exists(output_file):
        with open(output_file, "r") as f:
            content = f.read()
    else:
        content = "package network.policy\n\n"

    #purge any existing rule blocks for both allow & block for this flow
    for pfx in ["allow", "block"]:
        rid = f"{pfx}_{flow_id}"
        pattern = (
            rf"# Dynamically generated {pfx} rule\n{rid}.*?some_{pfx}_rule_applies if {rid}\n"
        )
        content = re.sub(pattern, "", content, flags=re.DOTALL)

    #build new block
    new_block = f"""
# Dynamically generated {action} rule
{rule_id} if {{
    input.source_ip == "{flow_json['source_ip']}"
    input.destination_ip == "{flow_json['destination_ip']}"
"""
    if flow_json.get("protocol") and flow_json["protocol"] != "all":
        new_block += f'    input.protocol == "{flow_json["protocol"]}"\n'
    if flow_json.get("port"):
        new_block += f'    input.port == {flow_json["port"]}\n'
    new_block += "}\n\n"
    new_block += f"# Aggregator rule to catch this dynamic {action}\nsome_{action}_rule_applies if {rule_id}\n"
    
    #write new content
    with open(output_file, "w") as f:
        f.write(content.strip() + "\n\n" + new_block.strip() + "\n")

    print(f"Updated policy: {rule_id} (removed opposite {opposite_rule_id} if existed)")
    

# use the following ONLY for testing. Use above for PROD
def build_rego_policy_block_test(flow_json):
    action = flow_json.get("action", "").lower()
    if action not in ["allow", "block"]:
        raise ValueError("Unrecognized action. Must be 'allow' or 'block'.")

    prefix = action
    flow_id = f"{flow_json['source_ip'].replace('.', '_')}_{flow_json['destination_ip'].replace('.', '_')}"
    
    if flow_json.get("port"):
        flow_id += f"_{flow_json['port']}"
    if flow_json.get("protocol") and flow_json["protocol"] != "all":
        flow_id += f"_{flow_json['protocol']}"

    rule_id = f"{prefix}_{flow_id}"

    block_lines = [
        # f"# Dynamically generated {action} rule",
        f"{rule_id} if {{",
        f'    input.source_ip == "{flow_json["source_ip"]}"',
        f'    input.destination_ip == "{flow_json["destination_ip"]}"'
    ]

    if flow_json.get("protocol") and flow_json["protocol"] != "all":
        block_lines.append(f'    input.protocol == "{flow_json["protocol"]}"')
    if flow_json.get("port"):
        block_lines.append(f'    input.port == {flow_json["port"]}')

    block_lines.append("}")
    block_lines.append("")
    # block_lines.append(f"# Aggregator rule to catch this dynamic {action}")
    block_lines.append(f"some_{action}_rule_applies if {rule_id}")

    return "\n".join(block_lines)

