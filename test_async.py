#!/usr/bin/env python3
"""Async MCP test script."""
import asyncio
import json
import sys

async def test():
    env = {
        'DATU_OPENAI_API_KEY': 'sk-test123',
        'DATU_APP_ENVIRONMENT': 'test',
        'DATU_SCHEMA_CACHE_FILE': 'schema_cache.json',
        'MCP_USE_ANONYMIZED_TELEMETRY': 'false'
    }

    proc = await asyncio.create_subprocess_exec(
        '/app/auto-mcp-upload/.venv/bin/python', '-m', 'datu.mcp.tools.sql_generator',
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=env,
        cwd='/app/auto-mcp-upload/data/5718'
    )

    print('Server started')

    # Send initialize request
    init_request = {
        'jsonrpc': '2.0',
        'id': 1,
        'method': 'initialize',
        'params': {
            'protocolVersion': '2024-11-05',
            'capabilities': {},
            'clientInfo': {'name': 'test', 'version': '1.0'}
        }
    }

    request_json = json.dumps(init_request) + '\n'
    print(f'Sending request: {request_json.strip()}')
    proc.stdin.write(request_json.encode())
    await proc.stdin.drain()

    print('Waiting for response...')
    try:
        response_line = await asyncio.wait_for(proc.stdout.readline(), timeout=10)
        print(f'Received {len(response_line)} bytes')
        if response_line:
            decoded = response_line.decode()
            print(f'Decoded: {decoded}')
            try:
                response = json.loads(decoded)
                print(f'Parsed JSON: {response}')
                print('✅ Test passed!')
            except json.JSONDecodeError as e:
                print(f'Failed to parse JSON: {e}')
        else:
            print('No response received')
    except asyncio.TimeoutError:
        print('Timeout')

    proc.kill()
    await proc.wait()

asyncio.run(test())