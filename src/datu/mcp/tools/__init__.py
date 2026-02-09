"""MCP tools package."""

import logging
import sys

# Redirect telemetry logs to stderr to avoid interfering with MCP communication
# This must be done before importing mcp_use
mcp_use_logger = logging.getLogger("mcp_use.telemetry.telemetry")
mcp_use_logger.setLevel(logging.WARNING)
