#!/usr/bin/env python3
"""Basic usage example of the Mesh SDK."""

import os
import logging
from mesh_sdk import MeshClient, MeshSDKError


def main():
    """Demonstrate basic SDK usage."""
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Initialize the client
    api_key = os.getenv("MESH_API_KEY")
    if not api_key:
        print("Please set the MESH_API_KEY environment variable")
        return
        
    client = MeshClient(api_key=api_key)
    
    try:
        # List different types of agents
        logger.info("📋 Listing all available agents...")
        
        # Get all agents (tools + workflow agents, excluding LLMs)
        agents = client.list_agents()
        logger.info(f"Found {len(agents)} agents and tools")
        
        # Get only tools
        tools = client.list_tools()
        logger.info(f"Found {len(tools)} tools")
        
        # Get only workflow agents
        workflows = client.list_workflow_agents()
        logger.info(f"Found {len(workflows)} workflow agents")
        
        # Get only LLMs
        llms = client.list_llms()
        logger.info(f"Found {len(llms)} LLMs")
        
        # Print details of first few agents
        print("\n🤖 Available Agents:")
        for agent in agents[:3]:  # Show first 3
            print(f"- {agent.name} ({agent.type.value}): {agent.description}")
            if agent.input_schema:
                required_fields = agent.input_schema.get("required", [])
                print(f"  Required inputs: {', '.join(required_fields)}")
        
        if len(agents) > 3:
            print(f"  ... and {len(agents) - 3} more")
        
        # Call an agent if we have any
        if agents:
            logger.info("\n🚀 Calling an agent...")
            first_agent = agents[0]
            
            try:
                # Example inputs - adjust based on your agent's schema
                inputs = {"query": "Hello, this is a test message"}
                
                response = client.call_agent(
                    agent_id=first_agent.id,
                    inputs=inputs,
                    validate_inputs=False  # Skip validation for demo
                )
                
                print(f"\n✅ Agent Response from {first_agent.name}:")
                print(response.data)
                
            except Exception as e:
                logger.warning(f"Agent call failed: {e}")
        
        # Try chat completions if we have LLMs
        if llms:
            logger.info("\n💬 Testing chat completions...")
            
            messages = [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "What is 2+2? Give a brief answer."}
            ]
            
            try:
                response = client.chat_completions(
                    model=llms[0].id,  # Use first available LLM
                    messages=messages,
                    temperature=0.7,
                    max_tokens=50
                )
                
                print(f"\n✅ Chat Response:")
                print(response.choices[0].message.content)
                
            except Exception as e:
                logger.warning(f"Chat completion failed: {e}")
        
    except MeshSDKError as e:
        logger.error(f"Mesh SDK error: {e}")
        if hasattr(e, 'status_code'):
            logger.error(f"Status code: {e.status_code}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        # Clean up
        client.close()


if __name__ == "__main__":
    main()