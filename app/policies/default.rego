package core.access

import data.network.policy.some_allow_rule_applies
import data.network.policy.some_block_rule_applies

default allow := false
default deny := false

allow if {
    some_allow_rule_applies
}

deny if {
    some_block_rule_applies
    not allow
}

decision := "allow" if {
    allow
}

decision := "deny" if {
    deny
}

decision := "default" if {
    not allow
    not deny
}

blocked_flow[src][dst] if {
    deny
    src := input.source_ip
    dst := input.destination_ip
}