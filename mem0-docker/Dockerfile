FROM python:3.12-slim

# Labels for better container management
LABEL maintainer="Alfredo Llanos <alfredo@1un.es>"
LABEL version="1.0"
LABEL description="MCP server container with uv"

ARG PORT=8050

WORKDIR /app

# Install uv
RUN pip install uv

# Copy the MCP server files
COPY . .

# Install packages
RUN python -m venv .venv
RUN uv pip install -e .

EXPOSE ${PORT}

# Command to run the MCP server
CMD ["uv", "run", "src/main.py"]
