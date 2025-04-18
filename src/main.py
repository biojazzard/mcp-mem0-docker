from mcp.server.fastmcp import FastMCP, Context
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from dataclasses import dataclass
from dotenv import load_dotenv
from mem0 import Memory
import asyncio
import json
import os
import logging

from utils import get_mem0_client

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

load_dotenv()

# Default user ID for memory operations
DEFAULT_USER_ID = "user"

# Create a dataclass for our application context
@dataclass
class Mem0Context:
    """Context for the Mem0 MCP server."""
    mem0_client: Memory

@asynccontextmanager
async def mem0_lifespan(server: FastMCP) -> AsyncIterator[Mem0Context]:
    """
    Manages the Mem0 client lifecycle.
    
    Args:
        server: The FastMCP server instance
        
    Yields:
        Mem0Context: The context containing the Mem0 client
    """
    logger.info("Initializing Mem0 client...")
    
    try:
        # Create and return the Memory client with the helper function in utils.py
        mem0_client = get_mem0_client()
        
        # Ensure we have a proper initialization
        logger.info("Mem0 client initialized successfully")
        
        # Add a small delay to ensure full initialization
        await asyncio.sleep(1)
        
        yield Mem0Context(mem0_client=mem0_client)
    except Exception as e:
        logger.error(f"Error initializing Mem0 client: {e}")
        raise
    finally:
        logger.info("Shutting down Mem0 client...")
        # No explicit cleanup needed for the Mem0 client
        pass

# Initialize FastMCP server with the Mem0 client as context
mcp = FastMCP(
    "mcp-mem0",
    description="MCP server for long term memory storage and retrieval with Mem0",
    lifespan=mem0_lifespan,
    host=os.getenv("HOST", "0.0.0.0"),
    port=int(os.getenv("PORT", "8050"))
)

@mcp.tool()
async def memory_save(ctx: Context, text: str) -> str:
    """Save information to your long-term memory.

    This tool is designed to store any type of information that might be useful in the future.
    The content will be processed and indexed for later retrieval through semantic search.

    Args:
        ctx: The MCP server provided context which includes the Mem0 client
        text: The content to store in memory, including any relevant details and context
    """
    try:
        mem0_client = ctx.request_context.lifespan_context.mem0_client
        messages = [{"role": "user", "content": text}]
        mem0_client.add(messages, user_id=DEFAULT_USER_ID)
        logger.info(f"Memory saved successfully: {text[:100]}..." if len(text) > 100 else f"Memory saved successfully: {text}")
        return f"Successfully saved memory: {text[:100]}..." if len(text) > 100 else f"Successfully saved memory: {text}"
    except Exception as e:
        logger.error(f"Error saving memory: {e}")
        return f"Error saving memory: {str(e)}"

@mcp.tool()
async def memory_get_all(ctx: Context) -> str:
    """Get all stored memories for the user.
    
    Call this tool when you need complete context of all previously memories.

    Args:
        ctx: The MCP server provided context which includes the Mem0 client

    Returns a JSON formatted list of all stored memories, including when they were created
    and their content. Results are paginated with a default of 50 items per page.
    """
    try:
        mem0_client = ctx.request_context.lifespan_context.mem0_client
        memories = mem0_client.get_all(user_id=DEFAULT_USER_ID)
        if isinstance(memories, dict) and "results" in memories:
            flattened_memories = [memory["memory"] for memory in memories["results"]]
        elif isinstance(memories, list):
            flattened_memories = memories
        else:
            logger.error(f"Unexpected memory format: {type(memories)}")
            return "Error retrieving memories: Unexpected response format"
        logger.info("Retrieved all memories successfully")
        return json.dumps(flattened_memories, indent=2)
    except Exception as e:
        logger.error(f"Error retrieving memories: {e}")
        return f"Error retrieving memories: {str(e)}"

@mcp.tool()
async def memory_search(ctx: Context, query: str, limit: int = 3) -> str:
    """Search memories using semantic search.

    This tool should be called to find relevant information from your memory. Results are ranked by relevance.
    Always search your memories before making decisions to ensure you leverage your existing knowledge.

    Args:
        ctx: The MCP server provided context which includes the Mem0 client
        query: Search query string describing what you're looking for. Can be natural language.
        limit: Maximum number of results to return (default: 3)
    """
    try:
        mem0_client = ctx.request_context.lifespan_context.mem0_client
        memories = mem0_client.search(query, user_id=DEFAULT_USER_ID, limit=limit)
        if isinstance(memories, dict) and "results" in memories:
            flattened_memories = [memory["memory"] for memory in memories["results"]]
        elif isinstance(memories, list):
            flattened_memories = memories
        else:
            logger.error(f"Unexpected memory format: {type(memories)}")
            return "Error searching memories: Unexpected response format"
        logger.info(f"Search completed successfully for query: {query}")
        return json.dumps(flattened_memories, indent=2)
    except Exception as e:
        logger.error(f"Error searching memories: {e}")
        return f"Error searching memories: {str(e)}"

@mcp.tool()
async def memory_delete(ctx: Context, query: str) -> str:
    """Delete a specific memory from your long-term storage.
    
    This tool allows you to remove individual memories that are no longer needed.
    
    Args:
        ctx: The MCP server provided context which includes the Mem0 client
        query: Search query string to find the memory to delete
    """
    try:
        mem0_client = ctx.request_context.lifespan_context.mem0_client
        # First search for the memory using the query
        memories = mem0_client.search(query, user_id=DEFAULT_USER_ID, limit=1)
        
        if isinstance(memories, dict) and "results" in memories:
            results = memories["results"]
        else:
            results = memories
            
        if not results or len(results) == 0:
            logger.warning(f"No memories found for query: {query}")
            return f"No memories found matching: {query}"
            
        # Get the memory_id from the first result
        memory = results[0]
        memory_id = memory.get("id") or memory.get("memory_id")
        
        if not memory_id:
            logger.error("Memory found but no ID available")
            return "Memory found but could not extract ID for deletion"
            
        # Delete the memory
        result = mem0_client.delete(memory_id)
        logger.info(f"Memory deleted successfully: {memory_id}")
        return f"Successfully deleted memory matching '{query}' with ID: {memory_id}"
    except Exception as e:
        logger.error(f"Error deleting memory: {e}")
        return f"Error deleting memory: {str(e)}"

async def main():
    # Explicitly reload env vars to ensure we have the latest values
    load_dotenv(override=True)
    transport = os.getenv("TRANSPORT", "sse")
    logger.info(f"Transport mode configured as: {transport}")
    if transport.lower() == 'sse':
        logger.info("Starting MCP server with SSE transport...")
        # Run the MCP server with sse transport
        await mcp.run_sse_async()
    else:
        logger.info("Starting MCP server with stdio transport...")
        # Run the MCP server with stdio transport
        await mcp.run_stdio_async()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        logger.error(f"Error running MCP server: {e}")
