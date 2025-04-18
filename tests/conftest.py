import pytest
import sys
import os
from pathlib import Path

# Add the src directory to the path so we can import the modules
sys.path.insert(0, str(Path(__file__).parent.parent))

@pytest.fixture
def mock_database():
    """Fixture to mock database connection"""
    class MockDB:
        async def execute(self, *args, **kwargs):
            return []
        
        async def fetch_all(self, *args, **kwargs):
            return []
        
        async def fetch_one(self, *args, **kwargs):
            return None
    
    return MockDB()

@pytest.fixture
def mock_embeddings():
    """Fixture to mock embedding generation"""
    async def get_embeddings(text):
        # Return mock embeddings of fixed dimension
        return [0.1] * 384
    
    return get_embeddings