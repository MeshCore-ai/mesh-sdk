import requests
from typing import List, Dict, Optional
from langchain.agents import Tool
import jsonschema
from jsonschema import ValidationError


class MeshSDK:
    def __init__(self, token: str):
        self.token = token
        self.mesh_url = "https://f6a97ab0c30b.ngrok-free.app/agent-mesh-api"  # Your production URL
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

    def list_agents(self) -> List[Dict]:
        """Returns list of available agents."""
        url = f"{self.mesh_url}/agents"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def call_agent(self, agent_id: str, inputs: Dict, validate_inputs: bool = True) -> Dict:
        """Calls an agent on the Mesh by ID with optional input validation."""
        if validate_inputs:
            self._validate_agent_inputs(agent_id, inputs)
        
        url = f"{self.mesh_url}/gateway/call"
        response = requests.post(url, headers=self.headers, json={
            "agentId": agent_id,
            "inputs": inputs
        })
        response.raise_for_status()
        return response.json().get("data", {})

    def _validate_agent_inputs(self, agent_id: str, inputs: Dict) -> None:
        """Validates inputs against agent's input schema if available."""
        agents = self.list_agents()
        agent = next((a for a in agents if a["id"] == agent_id), None)
        
        if not agent:
            raise ValueError(f"Agent {agent_id} not found")
        
        schema = agent.get("inputSchema")
        if schema:
            try:
                jsonschema.validate(instance=inputs, schema=schema)
            except ValidationError as e:
                raise ValueError(f"Invalid inputs for agent {agent_id}: {e.message}")

    def _format_schema_description(self, agent: Dict) -> str:
        """Creates a description that includes schema information."""
        description = agent.get("description", "")
        
        schema = agent.get("inputSchema", {})
        if schema and "properties" in schema:
            required = schema.get("required", [])
            params = []
            
            for prop, spec in schema["properties"].items():
                param_type = spec.get("type", "any")
                is_required = prop in required
                req_marker = " (required)" if is_required else " (optional)"
                params.append(f"{prop}: {param_type}{req_marker}")
            
            if params:
                description += f"\n\nParameters: {', '.join(params)}"
        
        # Fallback to example inputs if no schema
        elif "exampleInputs" in agent:
            example = agent["exampleInputs"]
            description += f"\n\nExample inputs: {example}"
        
        return description

    def to_langchain_tools(self) -> List[Tool]:
        """Converts all Mesh agents into LangChain Tools with input validation."""
        agents = self.list_agents()
        tools = []

        for agent in agents:
            agent_id = agent["id"]
            name = agent["name"].replace(" ", "_")
            description = self._format_schema_description(agent)
            schema = agent.get("inputSchema")

            def make_tool_func(aid=agent_id, input_schema=schema):
                def tool_fn(**kwargs):
                    if input_schema:
                        try:
                            jsonschema.validate(instance=kwargs, schema=input_schema)
                        except ValidationError as e:
                            raise ValueError(f"Invalid inputs: {e.message}")
                    return self.call_agent(aid, kwargs, validate_inputs=False)
                return tool_fn

            tools.append(Tool(
                name=name,
                func=make_tool_func(),
                description=description
            ))

        return tools