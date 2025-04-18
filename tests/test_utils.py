import pytest
import os
from unittest.mock import patch, MagicMock
from src.utils import get_mem0_client

# Mock the Memory class to avoid actual client initialization
@pytest.fixture
def mock_memory():
    with patch('src.utils.Memory') as mock_memory:
        mock_client = MagicMock()
        mock_client.config = {
            'llm': {'provider': None, 'config': {}},
            'embedder': {'provider': None, 'config': {}},
            'vector_store': {'provider': None}
        }
        mock_memory.from_config.return_value = mock_client
        yield mock_memory

def test_get_mem0_client_openai(mock_memory):
    """Test the get_mem0_client function with OpenAI configuration"""
    with patch.dict(os.environ, {
        'LLM_PROVIDER': 'openai',
        'LLM_API_KEY': 'test-key',
        'LLM_MODEL': 'gpt-4o-mini',
        'LLM_EMBEDDING_MODEL': 'text-embedding-3-small',
        'DATABASE_URL': 'postgresql://user:pass@localhost:5432/test'
    }):
        # Call the function
        client = get_mem0_client()
        
        # Verify Memory.from_config was called with the right arguments
        config = mock_memory.from_config.call_args[0][0]
        assert config['llm']['provider'] == 'openai'
        assert config['llm']['config']['model'] == 'gpt-4o-mini'
        assert config['embedder']['provider'] == 'openai'
        assert config['vector_store']['provider'] == 'supabase'
        
def test_get_mem0_client_ollama(mock_memory):
    """Test the get_mem0_client function with Ollama configuration"""
    with patch.dict(os.environ, {
        'LLM_PROVIDER': 'ollama',
        'LLM_MODEL': 'qwen2.5:3b',
        'LLM_BASE_URL': 'http://localhost:11434',
        'DATABASE_URL': 'postgresql://user:pass@localhost:5432/test'
    }):
        # Call the function
        client = get_mem0_client()
        
        # Verify Memory.from_config was called with the right arguments
        config = mock_memory.from_config.call_args[0][0]
        assert config['llm']['provider'] == 'ollama'
        assert config['llm']['config']['model'] == 'qwen2.5:3b'
        assert config['embedder']['provider'] == 'ollama'
        assert 'ollama_base_url' in config['llm']['config']