package network.policy


# Dynamically generated block rule
block_192_168_1_10_10_0_0_5_3389_tcp if {
    input.source_ip == "192.168.1.10"
    input.destination_ip == "10.0.0.5"
    input.protocol == "tcp"
    input.port == 3389
}

# Aggregator rule to catch this dynamic block
some_block_rule_applies if block_192_168_1_10_10_0_0_5_3389_tcp


# Dynamically generated allow rule
allow_10_0_1_20_10_0_0_20_icmp if {
    input.source_ip == "10.0.1.20"
    input.destination_ip == "10.0.0.20"
    input.protocol == "icmp"
}

# Aggregator rule to catch this dynamic allow
some_allow_rule_applies if allow_10_0_1_20_10_0_0_20_icmp

# Dynamically generated block rule
block_192_168_1_10_10_0_0_5_icmp if {
    input.source_ip == "192.168.1.10"
    input.destination_ip == "10.0.0.5"
    input.protocol == "icmp"
}

# Aggregator rule to catch this dynamic block
some_block_rule_applies if block_192_168_1_10_10_0_0_5_icmp

# Dynamically generated block rule
block_10_0_0_10_10_0_0_30_22_tcp if {
    input.source_ip == "10.0.0.10"
    input.destination_ip == "10.0.0.30"
    input.protocol == "tcp"
    input.port == 22
}

# Aggregator rule to catch this dynamic block
some_block_rule_applies if block_10_0_0_10_10_0_0_30_22_tcp
