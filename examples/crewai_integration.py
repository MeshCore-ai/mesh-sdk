#!/usr/bin/env python3
"""CrewAI integration example with Mesh SDK."""

import os
import logging

# Check for required dependencies
try:
    from crewai import Agent, Task, Crew
    from crewai.tools import BaseTool
    CREWAI_AVAILABLE = True
except ImportError as e:
    print(f"CrewAI not available: {e}")
    print("Install with: pip install crewai")
    CREWAI_AVAILABLE = False

# Check for LLM providers
try:
    from langchain_openai import ChatOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from langchain_anthropic import ChatAnthropic  
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

from mesh_sdk import MeshClient, MeshSDKError


def basic_crewai_integration():
    """Basic example of CrewAI integration with Mesh tools."""
    
    if not CREWAI_AVAILABLE:
        print("❌ CrewAI not available - skipping example")
        return
        
    print("🔧 Basic CrewAI Integration Example")
    print("=" * 50)
    
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Check API keys
    mesh_api_key = os.getenv("MESH_API_KEY")
    if not mesh_api_key:
        print("❌ MESH_API_KEY environment variable not set")
        return
    
    # Check for LLM API key
    llm = None
    if os.getenv("OPENAI_API_KEY") and OPENAI_AVAILABLE:
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1)
        logger.info("🧠 Using OpenAI GPT-3.5-turbo")
    elif os.getenv("ANTHROPIC_API_KEY") and ANTHROPIC_AVAILABLE:
        llm = ChatAnthropic(model="claude-3-sonnet-20240229")
        logger.info("🧠 Using Anthropic Claude-3-Sonnet")
    else:
        logger.warning("⚠️ No LLM API key found - using default LLM")
    
    try:
        # Initialize Mesh client
        logger.info("🔌 Initializing Mesh SDK...")
        mesh_client = MeshClient(api_key=mesh_api_key)
        
        # Convert Mesh agents to CrewAI tools
        logger.info("🛠️ Converting Mesh agents to CrewAI tools...")
        from mesh_sdk.integrations.crewai import to_crewai_tools
        
        tools = to_crewai_tools(mesh_client)
        logger.info(f"✅ Converted {len(tools)} Mesh agents to CrewAI tools")
        
        if not tools:
            print("❌ No tools available. Make sure your Mesh account has agents configured.")
            return
        
        # Display available tools
        print("\n🛠️ Available CrewAI Tools:")
        for i, tool in enumerate(tools[:5]):  # Show first 5 tools
            print(f"  {i+1}. {tool.name}")
            print(f"     Description: {tool.description[:80]}...")
        
        if len(tools) > 5:
            print(f"     ... and {len(tools) - 5} more tools")
        
        # Test individual tool
        if tools:
            print(f"\n🧪 Testing first tool: {tools[0].name}")
            try:
                result = tools[0]._run("test query about artificial intelligence")
                print(f"✅ Tool test result: {str(result)[:100]}...")
            except Exception as e:
                print(f"❌ Tool test failed: {e}")
        
        return tools
        
    except MeshSDKError as e:
        logger.error(f"Mesh SDK error: {e}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        mesh_client.close()


def create_simple_crew_example():
    """Example of creating a simple crew with Mesh tools."""
    
    if not CREWAI_AVAILABLE:
        print("❌ CrewAI not available - skipping crew example")
        return
    
    print("\n🤖 Simple Crew Creation Example")
    print("=" * 50)
    
    mesh_client = MeshClient(api_key=os.getenv("MESH_API_KEY"))
    
    try:
        # Set up LLM
        llm = None
        if os.getenv("OPENAI_API_KEY"):
            llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.3)
        
        # Create a researcher agent with Mesh tools
        from mesh_sdk.integrations.crewai import create_mesh_agent
        
        researcher = create_mesh_agent(
            role="Research Specialist",
            goal="Gather comprehensive information on any given topic using available research tools",
            backstory="""You are an experienced researcher with access to various information 
                        sources and search capabilities. You excel at finding relevant, 
                        accurate information and presenting it in a structured manner.""",
            mesh_client=mesh_client,
            max_tools=5,
            llm=llm
        )
        
        # Create a task for the researcher
        research_task = Task(
            description="""Research the topic of 'artificial intelligence in healthcare' and 
                          provide a comprehensive overview including current applications, 
                          benefits, challenges, and future potential.""",
            agent=researcher,
            expected_output="""A detailed research report covering AI applications in healthcare, 
                             including specific examples, benefits, challenges, and future outlook."""
        )
        
        # Create and run the crew
        from mesh_sdk.integrations.crewai import create_mesh_crew
        
        crew = create_mesh_crew(
            agents=[researcher],
            tasks=[research_task],
            process="sequential",
            verbose=True
        )
        
        print("🚀 Starting crew execution...")
        result = crew.kickoff()
        
        print("\n✅ Crew execution completed!")
        print(f"Result: {result}")
        
        return result
        
    except Exception as e:
        print(f"❌ Crew creation failed: {e}")
        return None
    finally:
        mesh_client.close()


def multi_agent_crew_example():
    """Example of creating a multi-agent crew for complex tasks."""
    
    if not CREWAI_AVAILABLE:
        print("❌ CrewAI not available - skipping multi-agent example")
        return
    
    print("\n👥 Multi-Agent Crew Example")
    print("=" * 50)
    
    mesh_client = MeshClient(api_key=os.getenv("MESH_API_KEY"))
    
    try:
        # Set up LLM
        llm = None
        if os.getenv("OPENAI_API_KEY"):
            llm = ChatOpenAI(model="gpt-4", temperature=0.2)  # Use GPT-4 for better reasoning
        
        from mesh_sdk.integrations.crewai import (
            create_mesh_agent, 
            search_tools_filter,
            analysis_tools_filter,
            content_tools_filter
        )
        
        # Create specialized agents
        
        # 1. Researcher - focused on information gathering
        researcher = create_mesh_agent(
            role="Senior Research Analyst",
            goal="Conduct thorough research and gather comprehensive information on assigned topics",
            backstory="""You are a meticulous researcher with years of experience in information 
                        gathering. You have access to various search tools and databases, and you 
                        excel at finding relevant, credible sources.""",
            mesh_client=mesh_client,
            agent_filter=search_tools_filter,
            max_tools=4,
            llm=llm
        )
        
        # 2. Analyst - focused on data analysis  
        analyst = create_mesh_agent(
            role="Data Analysis Expert",
            goal="Analyze research findings to extract meaningful insights and identify trends",
            backstory="""You are a skilled data analyst who specializes in processing and 
                        interpreting complex information. You can identify patterns, trends, 
                        and key insights from research data.""",
            mesh_client=mesh_client,
            agent_filter=analysis_tools_filter,
            max_tools=3,
            llm=llm
        )
        
        # 3. Writer - focused on content creation
        writer = create_mesh_agent(
            role="Content Strategist",
            goal="Create compelling, well-structured content based on research and analysis",
            backstory="""You are a professional content creator with expertise in synthesizing 
                        complex information into clear, engaging, and actionable content. You 
                        understand how to structure information for maximum impact.""",
            mesh_client=mesh_client,
            agent_filter=content_tools_filter,
            max_tools=2,
            llm=llm
        )
        
        # Create tasks for each agent
        
        research_task = Task(
            description="""Research the current state of renewable energy technologies, focusing on:
                          1. Latest technological developments
                          2. Market adoption trends  
                          3. Key players and innovations
                          4. Challenges and barriers
                          Use all available research tools to gather comprehensive information.""",
            agent=researcher,
            expected_output="""A comprehensive research dossier with latest information on renewable 
                             energy technologies, market trends, key players, and challenges."""
        )
        
        analysis_task = Task(
            description="""Analyze the research findings to identify:
                          1. Most promising renewable energy technologies
                          2. Market growth patterns and projections
                          3. Critical success factors
                          4. Investment opportunities and risks
                          Provide data-driven insights and recommendations.""",
            agent=analyst,
            expected_output="""An analytical report highlighting key insights, trends, opportunities, 
                             and strategic recommendations for renewable energy sector."""
        )
        
        content_task = Task(
            description="""Create a comprehensive strategic report that synthesizes the research 
                          and analysis into actionable insights. The report should be suitable 
                          for executive decision-making and include:
                          1. Executive summary
                          2. Key findings and insights
                          3. Strategic recommendations
                          4. Implementation considerations""",
            agent=writer,
            expected_output="""A professional strategic report on renewable energy technologies 
                             that is ready for executive review and decision-making."""
        )
        
        # Create and execute the crew
        crew = Crew(
            agents=[researcher, analyst, writer],
            tasks=[research_task, analysis_task, content_task],
            process="sequential",
            verbose=True,
            full_output=True
        )
        
        print("🚀 Starting multi-agent crew execution...")
        print("This may take a few minutes as agents collaborate...")
        
        result = crew.kickoff()
        
        print("\n✅ Multi-agent crew execution completed!")
        print("\n📋 Final Report:")
        print("-" * 50)
        print(result)
        
        return result
        
    except Exception as e:
        print(f"❌ Multi-agent crew failed: {e}")
        import traceback
        traceback.print_exc()
        return None
    finally:
        mesh_client.close()


def pre_configured_research_crew():
    """Example using the pre-configured research crew."""
    
    if not CREWAI_AVAILABLE:
        print("❌ CrewAI not available - skipping research crew example")
        return
    
    print("\n🔬 Pre-configured Research Crew Example")  
    print("=" * 50)
    
    mesh_client = MeshClient(api_key=os.getenv("MESH_API_KEY"))
    
    try:
        # Set up LLM
        llm = None
        if os.getenv("OPENAI_API_KEY"):
            llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1)
        
        # Create pre-configured research crew
        from mesh_sdk.integrations.crewai import create_research_crew
        
        research_crew = create_research_crew(mesh_client, llm=llm)
        
        # The research crew comes with predefined tasks, but we can customize them
        # Let's update the first task with our specific research topic
        
        research_crew.tasks[0].description = """Research the impact of quantum computing 
                                               on cybersecurity, including current developments, 
                                               potential threats to existing encryption, and 
                                               emerging quantum-safe security solutions."""
        
        research_crew.tasks[1].description = """Analyze the quantum computing research findings 
                                               to identify key cybersecurity implications, timeline 
                                               for mainstream adoption, and strategic recommendations 
                                               for organizations."""
        
        research_crew.tasks[2].description = """Create a comprehensive executive briefing on 
                                               quantum computing's cybersecurity impact, including 
                                               actionable recommendations for security preparedness."""
        
        print("🚀 Starting pre-configured research crew...")
        result = research_crew.kickoff()
        
        print("\n✅ Research crew completed!")
        print(f"Result: {result}")
        
        return result
        
    except Exception as e:
        print(f"❌ Research crew failed: {e}")
        return None
    finally:
        mesh_client.close()


def main():
    """Run all CrewAI integration examples."""
    
    print("🎯 AI Mesh SDK - CrewAI Integration Examples")
    print("=" * 60)
    
    # Check requirements
    if not CREWAI_AVAILABLE:
        print("❌ CrewAI is required for these examples")
        print("Install with: pip install crewai")
        return
    
    if not os.getenv("MESH_API_KEY"):
        print("❌ MESH_API_KEY environment variable is required")
        return
    
    if not (os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")):
        print("⚠️ LLM API key recommended for better results")
        print("Set OPENAI_API_KEY or ANTHROPIC_API_KEY")
    
    # Run examples
    tools = basic_crewai_integration()
    
    if tools:
        print("\n" + "="*60)
        simple_result = create_simple_crew_example()
        
        print("\n" + "="*60) 
        multi_result = multi_agent_crew_example()
        
        print("\n" + "="*60)
        research_result = pre_configured_research_crew()
        
        print("\n🎉 All CrewAI integration examples completed!")
        
        return {
            "tools": tools,
            "simple_crew": simple_result,
            "multi_agent_crew": multi_result,  
            "research_crew": research_result
        }


if __name__ == "__main__":
    main()