#!/usr/bin/env python3
"""Simple MCP test script."""
import subprocess
import json
import sys
import time

# Start the MCP server
env = {
    "DATU_OPENAI_API_KEY": "sk-test123",
    "DATU_APP_ENVIRONMENT": "test",
    "DATU_SCHEMA_CACHE_FILE": "schema_cache.json",
    "MCP_USE_ANONYMIZED_TELEMETRY": "false"
}

print("Starting MCP server...")
proc = subprocess.Popen(
    ["/app/auto-mcp-upload/.venv/bin/python", "-m", "datu.mcp.tools.sql_generator"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    env=env,
    cwd="/app/auto-mcp-upload/data/5718"
)

# Send initialize request
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "1.0"}
    }
}

print("Sending initialize request...")
proc.stdin.write((json.dumps(init_request) + "\n").encode())
proc.stdin.flush()

# Read response
try:
    start_time = time.time()
    stdout, stderr = proc.communicate(timeout=10)
    elapsed = time.time() - start_time
    print(f"Response received in {elapsed:.2f} seconds")
    print(f"STDOUT length: {len(stdout)} bytes")
    print(f"STDOUT: {stdout.decode()}")
    if stderr:
        print(f"STDERR: {stderr.decode()}")
    if stdout:
        print("✅ Test passed!")
    else:
        print("❌ No response received")
        sys.exit(1)
except subprocess.TimeoutExpired:
    proc.kill()
    stdout, stderr = proc.communicate()
    print("Timeout waiting for response")
    print(f"STDOUT: {stdout.decode()}")
    print(f"STDERR: {stderr.decode()}")
    sys.exit(1)
