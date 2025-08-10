#!/usr/bin/env python3
"""Comprehensive error handling example for Mesh SDK."""

import os
import logging
import time
from mesh_sdk import (
    MeshClient,
    MeshSDKError,
    AuthenticationError,
    AuthorizationError,
    APIError,
    NetworkError,
    TimeoutError,
    RateLimitError,
    ValidationError,
    AgentNotFoundError,
    InvalidResponseError,
)


def setup_logging():
    """Set up detailed logging."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)


def test_authentication_error():
    """Test handling of authentication errors."""
    logger = logging.getLogger(__name__)
    logger.info("🔐 Testing authentication error handling...")
    
    try:
        # Use invalid API key
        client = MeshClient(api_key="invalid-api-key")
        agents = client.list_agents()
        logger.error("Expected AuthenticationError but got success")
        
    except AuthenticationError as e:
        logger.info(f"✅ Correctly caught AuthenticationError: {e}")
        if hasattr(e, 'status_code'):
            logger.info(f"   Status code: {e.status_code}")
        if hasattr(e, 'details'):
            logger.info(f"   Details: {e.details}")
            
    except Exception as e:
        logger.warning(f"⚠️  Expected AuthenticationError but got: {type(e).__name__}: {e}")


def test_validation_error():
    """Test handling of validation errors."""
    logger = logging.getLogger(__name__)
    logger.info("✅ Testing validation error handling...")
    
    api_key = os.getenv("MESH_API_KEY")
    if not api_key:
        logger.warning("Skipping validation test - no API key")
        return
    
    try:
        client = MeshClient(api_key=api_key)
        
        # Try to call a non-existent agent
        response = client.call_agent(
            agent_id="non-existent-agent-12345",
            inputs={"test": "data"}
        )
        logger.warning("Expected error but got success")
        
    except AgentNotFoundError as e:
        logger.info(f"✅ Correctly caught AgentNotFoundError: {e}")
        
    except ValidationError as e:
        logger.info(f"✅ Correctly caught ValidationError: {e}")
        
    except APIError as e:
        logger.info(f"✅ Correctly caught APIError (expected): {e}")
        
    except Exception as e:
        logger.warning(f"⚠️  Unexpected error: {type(e).__name__}: {e}")


def test_network_errors():
    """Test handling of network-related errors."""
    logger = logging.getLogger(__name__)
    logger.info("🌐 Testing network error handling...")
    
    api_key = os.getenv("MESH_API_KEY", "test-key")
    
    try:
        # Use invalid base URL to trigger network error
        client = MeshClient(
            api_key=api_key,
            base_url="https://invalid-domain-that-does-not-exist-12345.com",
            timeout=5.0,  # Short timeout
            max_retries=1  # Limit retries for faster test
        )
        
        agents = client.list_agents()
        logger.warning("Expected NetworkError but got success")
        
    except NetworkError as e:
        logger.info(f"✅ Correctly caught NetworkError: {e}")
        
    except TimeoutError as e:
        logger.info(f"✅ Correctly caught TimeoutError: {e}")
        
    except Exception as e:
        logger.info(f"ℹ️  Got other error (may be expected): {type(e).__name__}: {e}")


def test_timeout_handling():
    """Test timeout handling."""
    logger = logging.getLogger(__name__)
    logger.info("⏱️  Testing timeout handling...")
    
    api_key = os.getenv("MESH_API_KEY", "test-key")
    
    try:
        # Use very short timeout to trigger timeout
        client = MeshClient(
            api_key=api_key,
            timeout=0.001,  # 1ms timeout - very short
            max_retries=1
        )
        
        agents = client.list_agents()
        logger.warning("Expected TimeoutError but got success")
        
    except TimeoutError as e:
        logger.info(f"✅ Correctly caught TimeoutError: {e}")
        
    except NetworkError as e:
        logger.info(f"✅ Correctly caught NetworkError (timeout-related): {e}")
        
    except Exception as e:
        logger.info(f"ℹ️  Got other error: {type(e).__name__}: {e}")


def test_rate_limit_handling():
    """Test rate limit handling (simulated)."""
    logger = logging.getLogger(__name__)
    logger.info("🚦 Testing rate limit concepts...")
    
    # This is conceptual - actual rate limiting depends on server configuration
    try:
        api_key = os.getenv("MESH_API_KEY")
        if not api_key:
            logger.info("Skipping rate limit test - no API key")
            return
            
        client = MeshClient(api_key=api_key)
        
        # In a real scenario, you'd make many rapid requests
        # For demo, we'll just show how to handle RateLimitError
        
        def handle_rate_limit_error(e: RateLimitError):
            """Handle rate limit error with backoff."""
            logger.warning(f"Rate limited: {e}")
            if hasattr(e, 'retry_after') and e.retry_after:
                logger.info(f"Retrying after {e.retry_after} seconds...")
                time.sleep(e.retry_after)
            else:
                logger.info("Using exponential backoff...")
                time.sleep(2)  # Simple backoff
        
        # Make a normal request to show structure
        try:
            agents = client.list_agents()
            logger.info(f"✅ Successfully retrieved {len(agents)} agents")
            
        except RateLimitError as e:
            handle_rate_limit_error(e)
            logger.info("Retrying request after rate limit...")
            # In real code, you'd retry the request here
            
    except Exception as e:
        logger.info(f"Rate limit test completed with: {type(e).__name__}: {e}")


def test_comprehensive_error_handling():
    """Demonstrate comprehensive error handling pattern."""
    logger = logging.getLogger(__name__)
    logger.info("🛡️  Testing comprehensive error handling pattern...")
    
    api_key = os.getenv("MESH_API_KEY")
    if not api_key:
        logger.warning("Using demo API key for error handling test")
        api_key = "demo-key"
    
    client = MeshClient(api_key=api_key)
    
    def safe_api_call(operation_name, func, *args, **kwargs):
        """Safely execute an API call with comprehensive error handling."""
        logger.info(f"🔄 Executing: {operation_name}")
        
        try:
            result = func(*args, **kwargs)
            logger.info(f"✅ {operation_name} succeeded")
            return result, None
            
        except AuthenticationError as e:
            logger.error(f"🔐 Authentication failed for {operation_name}: {e}")
            return None, "authentication_failed"
            
        except AuthorizationError as e:
            logger.error(f"🚫 Authorization failed for {operation_name}: {e}")
            return None, "authorization_failed"
            
        except RateLimitError as e:
            logger.warning(f"🚦 Rate limited for {operation_name}: {e}")
            if hasattr(e, 'retry_after'):
                logger.info(f"   Retry after: {e.retry_after} seconds")
            return None, "rate_limited"
            
        except ValidationError as e:
            logger.error(f"❌ Validation error for {operation_name}: {e}")
            return None, "validation_failed"
            
        except AgentNotFoundError as e:
            logger.error(f"🔍 Agent not found for {operation_name}: {e}")
            return None, "agent_not_found"
            
        except NetworkError as e:
            logger.error(f"🌐 Network error for {operation_name}: {e}")
            return None, "network_error"
            
        except TimeoutError as e:
            logger.error(f"⏱️  Timeout for {operation_name}: {e}")
            return None, "timeout"
            
        except InvalidResponseError as e:
            logger.error(f"📄 Invalid response for {operation_name}: {e}")
            return None, "invalid_response"
            
        except APIError as e:
            logger.error(f"🚨 API error for {operation_name}: {e}")
            if hasattr(e, 'status_code'):
                logger.error(f"   Status code: {e.status_code}")
            return None, "api_error"
            
        except MeshSDKError as e:
            logger.error(f"⚠️  SDK error for {operation_name}: {e}")
            return None, "sdk_error"
            
        except Exception as e:
            logger.error(f"💥 Unexpected error for {operation_name}: {type(e).__name__}: {e}")
            return None, "unexpected_error"
    
    # Test various operations
    operations = [
        ("List Agents", client.list_agents),
        ("List Tools", client.list_tools),
        ("List LLMs", client.list_llms),
    ]
    
    results = {}
    for op_name, func in operations:
        result, error_type = safe_api_call(op_name, func)
        results[op_name] = {"result": result, "error": error_type}
    
    # Summary
    print("\n📊 Error Handling Test Results:")
    print("-" * 40)
    
    for op_name, data in results.items():
        if data["error"]:
            print(f"❌ {op_name}: {data['error']}")
        else:
            print(f"✅ {op_name}: Success")
    
    return results


def main():
    """Run all error handling tests."""
    logger = setup_logging()
    logger.info("🧪 Starting comprehensive error handling tests...\n")
    
    # Run individual tests
    test_authentication_error()
    print()
    
    test_validation_error()
    print()
    
    test_network_errors()
    print()
    
    test_timeout_handling()
    print()
    
    test_rate_limit_handling()
    print()
    
    # Run comprehensive test
    results = test_comprehensive_error_handling()
    
    logger.info("\n✅ Error handling tests completed!")
    
    # Provide recommendations
    print("\n💡 Error Handling Best Practices:")
    print("1. Always catch specific exceptions before general ones")
    print("2. Log errors with appropriate detail for debugging")
    print("3. Implement retry logic for transient errors")
    print("4. Provide meaningful error messages to users")
    print("5. Use circuit breaker pattern for repeated failures")
    print("6. Monitor and alert on error patterns in production")


if __name__ == "__main__":
    main()