import requests
from typing import List, Dict
from langchain.agents import Tool


class MeshSDK:
    def __init__(self, token: str):
        self.token = token
        self.mesh_url = "https://api.ai-mesh.com"  # Your production URL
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

    def call_agent(self, agent_id: str, inputs: Dict) -> Dict:
        """Calls an agent on the Mesh by ID."""
        url = f"{self.mesh_url}/gateway/call"
        response = requests.post(url, headers=self.headers, json={
            "agentId": agent_id,
            "inputs": inputs
        })
        response.raise_for_status()
        return response.json().get("data", {})

    def to_langchain_tools(self) -> List[Tool]:
        """Converts all Mesh agents into LangChain Tools."""
        agents = self.list_agents()
        tools = []

        for agent in agents:
            agent_id = agent["id"]
            name = agent["name"].replace(" ", "_")
            description = agent.get("description", "")

            def make_tool_func(aid=agent_id):
                return lambda **kwargs: self.call_agent(aid, kwargs)

            tools.append(Tool(
                name=name,
                func=make_tool_func(),
                description=description
            ))

        return tools