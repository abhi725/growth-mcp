# Hosted / remote MCP endpoint (streamable-http transport).
# docker build -t growth-mcp . && docker run -p 8000:8000 growth-mcp
FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY growth_mcp ./growth_mcp
RUN pip install --no-cache-dir .

EXPOSE 8000
CMD ["growth-mcp", "--transport", "streamable-http", "--port", "8000"]
