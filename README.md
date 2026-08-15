# PolicyMind - LLM-Driven Intent-Based Networking Prototype

Traditional network management is often complex and requires manual
configuration of devices, which is difficult to scale in dynamic environments. Intent-Based
Networking (IBN) offers a solution by allowing network operators to specify high-level
objectives or "intents" instead of detailed configurations. These intents represent the
desired state or outcomes for the network. IBN has been primarily applied within the context
of Software Defined Networking (SDN), which separates the network's control and data
planes, enabling quicker and more automated network reprogramming.

User intents for network management can be expressed in various ways, including natural
language. Large Language Models (LLMs) and Natural Language Understanding (NLU)
are highly effective at processing, interpreting, and understanding natural language
instructions, making them ideal candidates for translating human-readable intents into a
format the network can act upon. This translation process often involves converting intents into
structured network policies or configurations. Policy-as-Code (PAC) platforms, like those
using Open Policy Agent (OPA) and its policy language REGO, are designed for defining and
managing system and network policies in a programmable format. While OPA itself provides
policy decision-making rather than direct enforcement, it is compatible with various tools that
can enforce these policies.

This project aims to build a prototype that demonstrates the feasibility of using an LLM and
NLU to interpret natural language network intents, translate them into policies using
OPA/Rego, and simulate their application within an environment reflecting SDN principles.
This approach leverages the strengths of LLMs for flexible human interaction, OPA for
structured policy management, and SDN for automated control.

![system design](https://github.com/Harmanjyot/PolicyMind/blob/main/diagrams/System%20Design.png)
