#!/usr/bin/env python3
"""Async usage example of the Mesh SDK."""

import asyncio
import os
import logging
from mesh_sdk import AsyncMeshClient, MeshSDKError


async def main():
    """Demonstrate async SDK usage."""
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Initialize the async client
    api_key = os.getenv("MESH_API_KEY")
    if not api_key:
        print("Please set the MESH_API_KEY environment variable")
        return
    
    # Use async context manager for automatic cleanup
    async with AsyncMeshClient(api_key=api_key) as client:
        try:
            # Demonstrate concurrent operations
            logger.info("🔄 Fetching data concurrently...")
            
            # Run multiple API calls concurrently
            agents_task = client.list_agents()
            tools_task = client.list_tools()
            llms_task = client.list_llms()
            
            # Wait for all tasks to complete
            agents, tools, llms = await asyncio.gather(
                agents_task, 
                tools_task, 
                llms_task,
                return_exceptions=True
            )
            
            # Handle results
            if isinstance(agents, Exception):
                logger.error(f"Failed to get agents: {agents}")
                agents = []
            else:
                logger.info(f"✅ Found {len(agents)} agents")
            
            if isinstance(tools, Exception):
                logger.error(f"Failed to get tools: {tools}")
                tools = []
            else:
                logger.info(f"✅ Found {len(tools)} tools")
            
            if isinstance(llms, Exception):
                logger.error(f"Failed to get LLMs: {llms}")
                llms = []
            else:
                logger.info(f"✅ Found {len(llms)} LLMs")
            
            # Print agent details
            print("\n🤖 Available Agents:")
            for agent in agents[:3]:
                print(f"- {agent.name} ({agent.type.value}): {agent.description}")
            
            # Demonstrate concurrent agent calls
            if len(agents) >= 2:
                logger.info("\n🚀 Calling multiple agents concurrently...")
                
                # Prepare multiple agent calls
                tasks = []
                for i, agent in enumerate(agents[:2]):  # Call first 2 agents
                    task = client.call_agent(
                        agent_id=agent.id,
                        inputs={"query": f"Test message {i+1}"},
                        validate_inputs=False
                    )
                    tasks.append(task)
                
                # Execute concurrently
                try:
                    responses = await asyncio.gather(*tasks, return_exceptions=True)
                    
                    for i, response in enumerate(responses):
                        if isinstance(response, Exception):
                            logger.warning(f"Agent {i+1} call failed: {response}")
                        else:
                            print(f"\n✅ Agent {i+1} Response:")
                            print(response.data)
                            
                except Exception as e:
                    logger.error(f"Concurrent agent calls failed: {e}")
            
            # Test async streaming chat completions
            if llms:
                logger.info("\n💬 Testing async streaming chat...")
                
                try:
                    messages = [
                        {"role": "user", "content": "Count from 1 to 5, each number on a new line"}
                    ]
                    
                    print("\n📡 Streaming response:")
                    async for chunk in await client.chat_completions(
                        model=llms[0].id,
                        messages=messages,
                        stream=True,
                        max_tokens=50
                    ):
                        if chunk.choices[0].delta.content:
                            print(chunk.choices[0].delta.content, end="", flush=True)
                    
                    print("\n✅ Streaming completed")
                    
                except Exception as e:
                    logger.warning(f"Streaming failed: {e}")
            
            # Demonstrate async batch processing
            logger.info("\n📦 Batch processing example...")
            
            if agents:
                # Create multiple queries
                queries = [
                    "What's the weather like?",
                    "Tell me a joke",
                    "Explain quantum computing",
                    "What is machine learning?"
                ]
                
                # Process queries concurrently (limited concurrency)
                semaphore = asyncio.Semaphore(2)  # Max 2 concurrent requests
                
                async def process_query(query, agent):
                    async with semaphore:
                        try:
                            response = await client.call_agent(
                                agent_id=agent.id,
                                inputs={"query": query},
                                validate_inputs=False
                            )
                            return f"Query: '{query}' -> Success"
                        except Exception as e:
                            return f"Query: '{query}' -> Error: {e}"
                
                # Select an agent for batch processing
                selected_agent = agents[0]
                
                # Process all queries
                tasks = [process_query(query, selected_agent) for query in queries]
                results = await asyncio.gather(*tasks)
                
                print("\n📊 Batch processing results:")
                for result in results:
                    print(f"  {result}")
                
        except MeshSDKError as e:
            logger.error(f"Mesh SDK error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")


if __name__ == "__main__":
    asyncio.run(main())