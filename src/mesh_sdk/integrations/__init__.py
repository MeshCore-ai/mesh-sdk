"""Optional integrations for the Mesh SDK."""

# LangChain integration
try:
    from .langchain import to_langchain_tools
    __all__ = ["to_langchain_tools"]
except ImportError:
    __all__ = []

# CrewAI integration
try:
    from .crewai import (
        to_crewai_tools,
        create_mesh_agent,
        create_mesh_crew,
        create_research_crew,
        search_tools_filter,
        analysis_tools_filter,
        content_tools_filter
    )
    __all__.extend([
        "to_crewai_tools",
        "create_mesh_agent", 
        "create_mesh_crew",
        "create_research_crew",
        "search_tools_filter",
        "analysis_tools_filter", 
        "content_tools_filter"
    ])
except ImportError:
    pass