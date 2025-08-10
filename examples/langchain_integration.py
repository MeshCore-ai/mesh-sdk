#!/usr/bin/env python3
"""LangChain integration example with Mesh SDK."""

import os
import logging

# Check for optional dependencies
try:
    from langchain.agents import create_react_agent, AgentExecutor
    from langchain import hub
    from langchain_openai import ChatOpenAI  # You'll need this for the LLM
    LANGCHAIN_AVAILABLE = True
except ImportError as e:
    print(f"LangChain not available: {e}")
    print("Install with: pip install mesh-sdk[langchain] langchain-openai")
    LANGCHAIN_AVAILABLE = False

from mesh_sdk import MeshClient, MeshSDKError


def main():
    """Demonstrate LangChain integration."""
    if not LANGCHAIN_AVAILABLE:
        return
        
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Check for required API keys
    mesh_api_key = os.getenv("MESH_API_KEY")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    
    if not mesh_api_key:
        print("Please set the MESH_API_KEY environment variable")
        return
        
    if not openai_api_key:
        print("Please set the OPENAI_API_KEY environment variable for the LLM")
        return
    
    try:
        # Initialize Mesh client
        logger.info("🔌 Initializing Mesh SDK...")
        mesh_client = MeshClient(api_key=mesh_api_key)
        
        # Convert Mesh agents to LangChain tools
        logger.info("🔧 Converting Mesh agents to LangChain tools...")
        from mesh_sdk.integrations.langchain import to_langchain_tools
        
        tools = to_langchain_tools(mesh_client)
        logger.info(f"✅ Created {len(tools)} LangChain tools from Mesh agents")
        
        if not tools:
            print("No tools available. Make sure your Mesh account has agents configured.")
            return
        
        # Print available tools
        print("\n🛠️  Available Tools:")
        for tool in tools[:5]:  # Show first 5 tools
            print(f"- {tool.name}: {tool.description[:100]}...")
        
        if len(tools) > 5:
            print(f"  ... and {len(tools) - 5} more tools")
        
        # Initialize LangChain LLM (using OpenAI as an example)
        logger.info("🧠 Initializing LangChain LLM...")
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.7,
            api_key=openai_api_key
        )
        
        # Get ReAct prompt template
        logger.info("📋 Loading ReAct prompt template...")
        try:
            prompt = hub.pull("hwchase17/react")
        except Exception as e:
            logger.warning(f"Could not load prompt from hub: {e}")
            # Fallback to a simple prompt
            from langchain.prompts import PromptTemplate
            prompt = PromptTemplate.from_template("""
            Answer the following questions as best you can. You have access to the following tools:

            {tools}

            Use the following format:

            Question: the input question you must answer
            Thought: you should always think about what to do
            Action: the action to take, should be one of [{tool_names}]
            Action Input: the input to the action
            Observation: the result of the action
            ... (this Thought/Action/Action Input/Observation can repeat N times)
            Thought: I now know the final answer
            Final Answer: the final answer to the original input question

            Begin!

            Question: {input}
            Thought:{agent_scratchpad}
            """)
        
        # Create ReAct agent
        logger.info("🤖 Creating LangChain ReAct agent...")
        agent = create_react_agent(llm, tools, prompt)
        
        # Create agent executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3  # Limit iterations for demo
        )
        
        # Example queries to test the integration
        test_queries = [
            "What tools do I have available?",
            "Can you help me search for information about Python programming?",
            "What's the current time?",
        ]
        
        for query in test_queries:
            print(f"\n🔍 Query: {query}")
            print("-" * 50)
            
            try:
                response = agent_executor.invoke({"input": query})
                print(f"\n✅ Final Answer: {response['output']}")
                
            except Exception as e:
                logger.error(f"Query failed: {e}")
            
            print("\n" + "="*60 + "\n")
        
        # Demonstrate direct tool usage
        print("🔨 Direct Tool Usage Example:")
        if tools:
            first_tool = tools[0]
            print(f"Using tool: {first_tool.name}")
            
            try:
                # Use the tool directly
                result = first_tool.run("test query")
                print(f"Tool result: {result}")
                
            except Exception as e:
                logger.warning(f"Direct tool usage failed: {e}")
        
    except MeshSDKError as e:
        logger.error(f"Mesh SDK error: {e}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        # Clean up
        if 'mesh_client' in locals():
            mesh_client.close()


if __name__ == "__main__":
    main()