"""Pytest configuration and fixtures."""

import pytest
from unittest.mock import Mock

from mesh_sdk import MeshClient, AsyncMeshClient


@pytest.fixture
def api_key():
    """Test API key."""
    return "test-api-key"


@pytest.fixture
def base_url():
    """Test base URL."""
    return "https://api.test.meshcore.ai"


@pytest.fixture
def client(api_key, base_url):
    """Mesh client fixture."""
    return MeshClient(api_key=api_key, base_url=base_url)


@pytest.fixture
def async_client(api_key, base_url):
    """Async Mesh client fixture."""
    return AsyncMeshClient(api_key=api_key, base_url=base_url)


@pytest.fixture
def mock_agent_data():
    """Mock agent data for testing."""
    return {
        "id": "test-agent-123",
        "name": "Test Agent",
        "description": "A test agent",
        "type": "AGENT",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The query to process"
                }
            },
            "required": ["query"]
        }
    }


@pytest.fixture
def mock_tool_data():
    """Mock tool data for testing."""
    return {
        "id": "test-tool-456",
        "name": "Test Tool",
        "description": "A test tool",
        "type": "TOOL",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input": {
                    "type": "string",
                    "description": "The input to process"
                }
            },
            "required": ["input"]
        }
    }


@pytest.fixture
def mock_llm_data():
    """Mock LLM data for testing."""
    return {
        "id": "test-llm-789",
        "name": "Test LLM",
        "description": "A test LLM",
        "type": "LLM"
    }


@pytest.fixture
def mock_chat_completion_response():
    """Mock chat completion response."""
    return {
        "id": "chatcmpl-123",
        "object": "chat.completion",
        "created": 1677652288,
        "model": "gpt-3.5-turbo",
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": "Hello! How can I help you?"
                },
                "finish_reason": "stop"
            }
        ],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 8,
            "total_tokens": 18
        }
    }