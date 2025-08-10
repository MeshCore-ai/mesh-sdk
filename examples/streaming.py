#!/usr/bin/env python3
"""Streaming responses example for Mesh SDK."""

import asyncio
import os
import logging
from mesh_sdk import MeshClient, AsyncMeshClient, MeshSDKError


def synchronous_streaming_example():
    """Demonstrate synchronous streaming."""
    logger = logging.getLogger(__name__)
    logger.info("🔄 Testing synchronous streaming...")
    
    api_key = os.getenv("MESH_API_KEY")
    if not api_key:
        print("Please set the MESH_API_KEY environment variable")
        return
    
    client = MeshClient(api_key=api_key)
    
    try:
        # Get available LLMs
        llms = client.list_llms()
        if not llms:
            logger.warning("No LLMs available for streaming test")
            return
        
        print(f"📡 Using LLM: {llms[0].name}")
        
        # Test streaming chat completion
        messages = [
            {
                "role": "system", 
                "content": "You are a helpful assistant. Provide detailed responses."
            },
            {
                "role": "user", 
                "content": "Tell me a short story about a robot learning to paint. Be descriptive."
            }
        ]
        
        print("\n🎨 Streaming Story Response:")
        print("-" * 40)
        
        full_response = ""
        try:
            for chunk in client.chat_completions(
                model=llms[0].id,
                messages=messages,
                stream=True,
                temperature=0.8,
                max_tokens=300
            ):
                if chunk.choices and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        print(delta.content, end="", flush=True)
                        full_response += delta.content
                        
        except Exception as e:
            logger.error(f"Streaming failed: {e}")
            return
        
        print(f"\n\n✅ Streaming completed. Total characters: {len(full_response)}")
        
        # Test another streaming example - code generation
        print("\n" + "="*50 + "\n")
        
        code_messages = [
            {
                "role": "user",
                "content": "Write a Python function to calculate fibonacci numbers with comments"
            }
        ]
        
        print("💻 Streaming Code Response:")
        print("-" * 40)
        
        try:
            for chunk in client.chat_completions(
                model=llms[0].id,
                messages=code_messages,
                stream=True,
                temperature=0.3,  # Lower temperature for code
                max_tokens=200
            ):
                if chunk.choices and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        print(delta.content, end="", flush=True)
                        
        except Exception as e:
            logger.error(f"Code streaming failed: {e}")
        
        print(f"\n\n✅ Code streaming completed")
        
    except MeshSDKError as e:
        logger.error(f"SDK error: {e}")
    finally:
        client.close()


async def asynchronous_streaming_example():
    """Demonstrate asynchronous streaming."""
    logger = logging.getLogger(__name__)
    logger.info("⚡ Testing asynchronous streaming...")
    
    api_key = os.getenv("MESH_API_KEY")
    if not api_key:
        print("Please set the MESH_API_KEY environment variable")
        return
    
    async with AsyncMeshClient(api_key=api_key) as client:
        try:
            # Get available LLMs
            llms = await client.list_llms()
            if not llms:
                logger.warning("No LLMs available for async streaming test")
                return
            
            print(f"📡 Using LLM: {llms[0].name}")
            
            # Test async streaming
            messages = [
                {
                    "role": "user",
                    "content": "Explain quantum computing in simple terms, step by step"
                }
            ]
            
            print("\n🔬 Streaming Quantum Computing Explanation:")
            print("-" * 45)
            
            full_response = ""
            chunk_count = 0
            
            try:
                # Get the async iterator
                response_stream = await client.chat_completions(
                    model=llms[0].id,
                    messages=messages,
                    stream=True,
                    temperature=0.7,
                    max_tokens=400
                )
                
                # Iterate through the stream
                async for chunk in response_stream:
                    chunk_count += 1
                    if chunk.choices and len(chunk.choices) > 0:
                        delta = chunk.choices[0].delta
                        if delta.content:
                            print(delta.content, end="", flush=True)
                            full_response += delta.content
                            
                            # Add small delay to see streaming effect
                            await asyncio.sleep(0.02)
                    
            except Exception as e:
                logger.error(f"Async streaming failed: {e}")
                return
            
            print(f"\n\n✅ Async streaming completed")
            print(f"   Total chunks: {chunk_count}")
            print(f"   Total characters: {len(full_response)}")
            
        except MeshSDKError as e:
            logger.error(f"SDK error: {e}")


async def concurrent_streaming_example():
    """Demonstrate concurrent streaming requests."""
    logger = logging.getLogger(__name__)
    logger.info("🔀 Testing concurrent streaming...")
    
    api_key = os.getenv("MESH_API_KEY")
    if not api_key:
        print("Please set the MESH_API_KEY environment variable")
        return
    
    async with AsyncMeshClient(api_key=api_key) as client:
        try:
            llms = await client.list_llms()
            if not llms:
                logger.warning("No LLMs available for concurrent streaming test")
                return
            
            # Prepare multiple streaming requests
            requests = [
                {
                    "name": "Weather",
                    "messages": [{"role": "user", "content": "What's the weather like in different seasons?"}]
                },
                {
                    "name": "Recipe", 
                    "messages": [{"role": "user", "content": "Give me a simple pasta recipe"}]
                },
                {
                    "name": "Joke",
                    "messages": [{"role": "user", "content": "Tell me a programming joke"}]
                }
            ]
            
            print("🚀 Starting concurrent streaming requests...")
            print("=" * 60)
            
            # Function to handle individual stream
            async def handle_stream(request_info):
                print(f"\n📡 Starting {request_info['name']} stream...")
                response_text = ""
                
                try:
                    response_stream = await client.chat_completions(
                        model=llms[0].id,
                        messages=request_info["messages"],
                        stream=True,
                        temperature=0.7,
                        max_tokens=150
                    )
                    
                    async for chunk in response_stream:
                        if chunk.choices and len(chunk.choices) > 0:
                            delta = chunk.choices[0].delta
                            if delta.content:
                                response_text += delta.content
                    
                    return {
                        "name": request_info["name"],
                        "response": response_text,
                        "status": "success"
                    }
                    
                except Exception as e:
                    return {
                        "name": request_info["name"],
                        "error": str(e),
                        "status": "failed"
                    }
            
            # Execute concurrent streams
            tasks = [handle_stream(req) for req in requests]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Display results
            print("\n📊 Concurrent Streaming Results:")
            print("-" * 40)
            
            for result in results:
                if isinstance(result, Exception):
                    print(f"❌ Error: {result}")
                elif result["status"] == "success":
                    print(f"✅ {result['name']}: {len(result['response'])} characters")
                    print(f"   Preview: {result['response'][:100]}...")
                else:
                    print(f"❌ {result['name']}: {result['error']}")
                print()
                
        except MeshSDKError as e:
            logger.error(f"SDK error: {e}")


def streaming_with_progress():
    """Demonstrate streaming with progress tracking."""
    logger = logging.getLogger(__name__)
    logger.info("📊 Testing streaming with progress tracking...")
    
    api_key = os.getenv("MESH_API_KEY")
    if not api_key:
        print("Please set the MESH_API_KEY environment variable")
        return
    
    client = MeshClient(api_key=api_key)
    
    try:
        llms = client.list_llms()
        if not llms:
            logger.warning("No LLMs available")
            return
        
        messages = [
            {
                "role": "user",
                "content": "Write a detailed explanation of how neural networks work, including the mathematics behind backpropagation"
            }
        ]
        
        print("🧠 Streaming Neural Network Explanation with Progress:")
        print("-" * 55)
        
        # Progress tracking variables
        total_tokens = 0
        estimated_max_tokens = 500  # Expected response length
        start_time = time.time()
        
        try:
            import time
            
            for chunk in client.chat_completions(
                model=llms[0].id,
                messages=messages,
                stream=True,
                temperature=0.6,
                max_tokens=estimated_max_tokens
            ):
                if chunk.choices and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        content = delta.content
                        print(content, end="", flush=True)
                        
                        # Update progress
                        total_tokens += len(content.split())  # Rough token estimation
                        progress = min(total_tokens / estimated_max_tokens * 100, 100)
                        
                        # Show progress every 50 characters
                        if total_tokens % 10 == 0:
                            elapsed = time.time() - start_time
                            tokens_per_sec = total_tokens / elapsed if elapsed > 0 else 0
                            
                            # Simple progress indicator
                            if total_tokens % 50 == 0:
                                print(f"\n[Progress: {progress:.1f}% | Tokens/sec: {tokens_per_sec:.1f}]", end="")
            
            elapsed = time.time() - start_time
            print(f"\n\n✅ Streaming completed in {elapsed:.1f}s")
            print(f"   Total tokens: {total_tokens}")
            print(f"   Average speed: {total_tokens/elapsed:.1f} tokens/second")
            
        except Exception as e:
            logger.error(f"Progress streaming failed: {e}")
            
    except MeshSDKError as e:
        logger.error(f"SDK error: {e}")
    finally:
        client.close()


def main():
    """Run all streaming examples."""
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🌊 Starting streaming examples...\n")
    
    print("1. Synchronous Streaming")
    print("=" * 30)
    synchronous_streaming_example()
    
    print("\n\n2. Asynchronous Streaming")
    print("=" * 30)
    asyncio.run(asynchronous_streaming_example())
    
    print("\n\n3. Concurrent Streaming")
    print("=" * 30)
    asyncio.run(concurrent_streaming_example())
    
    print("\n\n4. Streaming with Progress")
    print("=" * 30)
    streaming_with_progress()
    
    print("\n\n✅ All streaming examples completed!")


if __name__ == "__main__":
    main()