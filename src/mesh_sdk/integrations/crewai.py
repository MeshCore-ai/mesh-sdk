"""CrewAI integration for the Mesh SDK."""

from typing import Any, Dict, List, TYPE_CHECKING, Optional
import asyncio

try:
    from crewai import Agent, Task, Crew
    from crewai.tools import BaseTool
    CREWAI_AVAILABLE = True
except ImportError:
    CREWAI_AVAILABLE = False

if TYPE_CHECKING:
    from ..client import MeshClient, AsyncMeshClient


class MeshCrewAITool(BaseTool):
    """CrewAI tool wrapper for Mesh agents."""
    
    def __init__(self, mesh_client, agent_id: str, agent_name: str, 
                 agent_description: str, input_schema: Dict = None):
        self.mesh_client = mesh_client
        self.agent_id = agent_id
        self.input_schema = input_schema
        
        # CrewAI tool properties
        self.name = agent_name.replace(" ", "_").replace("-", "_")
        self.description = self._format_description(agent_description, input_schema)
        
        super().__init__()
    
    def _format_description(self, description: str, input_schema: Dict = None) -> str:
        """Format tool description with schema information."""
        formatted_desc = description or f"Mesh platform tool: {self.name}"
        
        if input_schema and "properties" in input_schema:
            required = input_schema.get("required", [])
            properties = input_schema.get("properties", {})
            
            param_info = []
            for param, details in properties.items():
                param_type = details.get("type", "string")
                is_required = param in required
                status = "required" if is_required else "optional"
                param_info.append(f"{param} ({param_type}, {status})")
            
            if param_info:
                formatted_desc += f"\n\nParameters: {', '.join(param_info)}"
        
        return formatted_desc
    
    def _run(self, query: str = None, **kwargs) -> str:
        """Execute the Mesh agent."""
        try:
            # Handle different input formats
            if query is not None and not kwargs:
                inputs = query
            else:
                inputs = dict(kwargs)
                if query is not None:
                    inputs["query"] = query
            
            # Validate inputs if schema is available
            if isinstance(inputs, dict) and self.input_schema:
                self._validate_inputs(inputs)
            
            # Call Mesh agent
            response = self.mesh_client.call_agent(
                self.agent_id, 
                inputs, 
                validate_inputs=False
            )
            
            # Extract meaningful response
            if isinstance(response.data, dict):
                # Try common response keys
                for key in ["result", "output", "answer", "response"]:
                    if key in response.data:
                        return str(response.data[key])
                return str(response.data)
            else:
                return str(response.data)
                
        except Exception as e:
            return f"Error executing tool '{self.name}': {str(e)}"
    
    async def _arun(self, query: str = None, **kwargs) -> str:
        """Async execution for Mesh agent."""
        if hasattr(self.mesh_client, 'call_agent'):
            # Sync client - run in thread pool
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self._run, query, **kwargs)
        else:
            # Async client
            try:
                if query is not None and not kwargs:
                    inputs = query
                else:
                    inputs = dict(kwargs)
                    if query is not None:
                        inputs["query"] = query
                
                if isinstance(inputs, dict) and self.input_schema:
                    self._validate_inputs(inputs)
                
                response = await self.mesh_client.call_agent(
                    self.agent_id, 
                    inputs, 
                    validate_inputs=False
                )
                
                if isinstance(response.data, dict):
                    for key in ["result", "output", "answer", "response"]:
                        if key in response.data:
                            return str(response.data[key])
                    return str(response.data)
                else:
                    return str(response.data)
                    
            except Exception as e:
                return f"Error executing async tool '{self.name}': {str(e)}"
    
    def _validate_inputs(self, inputs: Dict[str, Any]) -> None:
        """Basic input validation against schema."""
        if not self.input_schema:
            return
        
        required = self.input_schema.get("required", [])
        properties = self.input_schema.get("properties", {})
        
        # Check required fields
        for field in required:
            if field not in inputs:
                raise ValueError(f"Required field '{field}' missing from inputs")
        
        # Basic type checking
        for field, value in inputs.items():
            if field in properties:
                expected_type = properties[field].get("type")
                if expected_type == "string" and not isinstance(value, str):
                    raise ValueError(f"Field '{field}' must be a string")
                elif expected_type == "integer" and not isinstance(value, int):
                    raise ValueError(f"Field '{field}' must be an integer")


def to_crewai_tools(client: "MeshClient") -> List[BaseTool]:
    """Convert Mesh agents to CrewAI tools.
    
    Args:
        client: Mesh client instance
        
    Returns:
        List of CrewAI BaseTool objects
        
    Raises:
        ImportError: If CrewAI is not installed
    """
    if not CREWAI_AVAILABLE:
        raise ImportError(
            "CrewAI is not installed. Install it with: pip install crewai"
        )
    
    tools = []
    agents = client.list_agents()  # Get tools and workflow agents
    
    for agent in agents:
        tool = MeshCrewAITool(
            mesh_client=client,
            agent_id=agent.id,
            agent_name=agent.name,
            agent_description=agent.description or agent.name,
            input_schema=agent.input_schema
        )
        tools.append(tool)
    
    return tools


def create_mesh_agent(
    role: str,
    goal: str,
    backstory: str,
    mesh_client: "MeshClient",
    agent_filter: Optional[callable] = None,
    max_tools: int = 10,
    llm=None
) -> "Agent":
    """Create a CrewAI agent with Mesh tools.
    
    Args:
        role: Agent's role description
        goal: Agent's goal
        backstory: Agent's backstory
        mesh_client: Mesh client instance
        agent_filter: Optional filter function for selecting tools
        max_tools: Maximum number of tools to include
        llm: Optional LLM for the agent
        
    Returns:
        CrewAI Agent instance with Mesh tools
    """
    if not CREWAI_AVAILABLE:
        raise ImportError(
            "CrewAI is not installed. Install it with: pip install crewai"
        )
    
    # Get and filter tools
    all_tools = to_crewai_tools(mesh_client)
    
    if agent_filter:
        filtered_tools = [tool for tool in all_tools if agent_filter(tool)]
    else:
        filtered_tools = all_tools
    
    # Limit number of tools
    selected_tools = filtered_tools[:max_tools]
    
    # Create CrewAI agent
    agent_kwargs = {
        "role": role,
        "goal": goal,
        "backstory": backstory,
        "tools": selected_tools,
        "verbose": True,
        "allow_delegation": True
    }
    
    if llm is not None:
        agent_kwargs["llm"] = llm
    
    return Agent(**agent_kwargs)


def create_mesh_crew(
    agents: List["Agent"],
    tasks: List["Task"],
    process: str = "sequential",
    verbose: bool = True,
    **kwargs
) -> "Crew":
    """Create a CrewAI crew with Mesh-enabled agents.
    
    Args:
        agents: List of CrewAI agents
        tasks: List of CrewAI tasks
        process: Execution process ('sequential' or 'hierarchical')
        verbose: Enable verbose output
        **kwargs: Additional Crew parameters
        
    Returns:
        CrewAI Crew instance
    """
    if not CREWAI_AVAILABLE:
        raise ImportError(
            "CrewAI is not installed. Install it with: pip install crewai"
        )
    
    return Crew(
        agents=agents,
        tasks=tasks,
        process=process,
        verbose=verbose,
        **kwargs
    )


# Convenience functions for specific use cases
def create_research_crew(mesh_client: "MeshClient", llm=None) -> "Crew":
    """Create a pre-configured research crew with Mesh tools."""
    
    # Research agent with search/information tools
    researcher = create_mesh_agent(
        role="Senior Research Analyst",
        goal="Conduct comprehensive research and gather accurate information on any topic",
        backstory="You are an experienced researcher with access to various information sources and search tools.",
        mesh_client=mesh_client,
        agent_filter=lambda tool: any(
            keyword in tool.name.lower() 
            for keyword in ["search", "find", "research", "web", "information"]
        ),
        max_tools=5,
        llm=llm
    )
    
    # Analysis agent with analytical tools
    analyst = create_mesh_agent(
        role="Data Analyst",
        goal="Analyze research findings and extract meaningful insights",
        backstory="You are a skilled data analyst who specializes in interpreting research data and identifying trends.",
        mesh_client=mesh_client,
        agent_filter=lambda tool: any(
            keyword in tool.name.lower() 
            for keyword in ["analyze", "analysis", "data", "process", "calculate"]
        ),
        max_tools=4,
        llm=llm
    )
    
    # Writer agent with content tools
    writer = create_mesh_agent(
        role="Content Writer",
        goal="Create well-structured, comprehensive reports based on research and analysis",
        backstory="You are a professional writer who excels at synthesizing complex information into clear, engaging content.",
        mesh_client=mesh_client,
        agent_filter=lambda tool: any(
            keyword in tool.name.lower() 
            for keyword in ["write", "generate", "create", "summarize", "translate"]
        ),
        max_tools=3,
        llm=llm
    )
    
    # Define tasks
    from crewai import Task
    
    research_task = Task(
        description="Research the given topic comprehensively using available search and information tools",
        agent=researcher,
        expected_output="A comprehensive research report with key findings and sources"
    )
    
    analysis_task = Task(
        description="Analyze the research findings to extract key insights, trends, and patterns",
        agent=analyst,
        expected_output="An analytical summary highlighting the most important insights and trends"
    )
    
    writing_task = Task(
        description="Create a final comprehensive report that synthesizes the research and analysis",
        agent=writer,
        expected_output="A well-structured, comprehensive report that is ready for publication"
    )
    
    return create_mesh_crew(
        agents=[researcher, analyst, writer],
        tasks=[research_task, analysis_task, writing_task],
        process="sequential",
        verbose=True
    )


# Filter functions for tool selection
def search_tools_filter(tool):
    """Filter for search and information gathering tools."""
    return any(keyword in tool.name.lower() 
               for keyword in ["search", "find", "lookup", "web", "information"])

def analysis_tools_filter(tool):
    """Filter for analytical and data processing tools."""
    return any(keyword in tool.name.lower() 
               for keyword in ["analyze", "analysis", "data", "calculate", "process"])

def content_tools_filter(tool):
    """Filter for content creation and generation tools."""
    return any(keyword in tool.name.lower() 
               for keyword in ["write", "generate", "create", "translate", "summarize"])