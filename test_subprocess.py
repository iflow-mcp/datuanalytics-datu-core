#!/usr/bin/env python3
"""使用subprocess的MCP本地测试脚本."""
import subprocess
import json
import sys
import time

def test_mcp_server():
    """测试MCP服务器"""
    env = {
        'DATU_OPENAI_API_KEY': 'sk-test123',
        'DATU_APP_ENVIRONMENT': 'test',
        'DATU_SCHEMA_CACHE_FILE': 'schema_cache.json',
        'MCP_USE_ANONYMIZED_TELEMETRY': 'false'
    }

    print('🚀 启动MCP服务器...')
    proc = subprocess.Popen(
        ['/app/auto-mcp-upload/.venv/bin/python', '-m', 'datu.mcp.tools.sql_generator'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        cwd='/app/auto-mcp-upload/data/5718'
    )

    # 等待服务器启动
    time.sleep(2)

    if proc.poll() is not None:
        stderr_output = proc.stderr.read().decode()
        print(f'❌ 服务器启动失败: {stderr_output}')
        return False

    print('✅ MCP服务器启动成功')

    # 测试initialize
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

    print('📤 发送initialize请求...')
    proc.stdin.write((json.dumps(init_request) + '\n').encode())
    proc.stdin.flush()

    print('📥 等待响应...')
    try:
        response_line = proc.stdout.readline()
        if not response_line:
            print('❌ 未收到响应')
            proc.kill()
            return False

        response = json.loads(response_line.decode())
        print(f'✅ Initialize成功: {response.get("result", {}).get("serverInfo", {}).get("name", "Unknown")}')
    except json.JSONDecodeError as e:
        print(f'❌ 响应解析失败: {e}')
        proc.kill()
        return False
    except Exception as e:
        print(f'❌ 读取响应失败: {e}')
        proc.kill()
        return False

    # 测试list_tools
    tools_request = {
        'jsonrpc': '2.0',
        'id': 2,
        'method': 'tools/list',
        'params': {}
    }

    print('📤 发送tools/list请求...')
    proc.stdin.write((json.dumps(tools_request) + '\n').encode())
    proc.stdin.flush()

    print('📥 等待响应...')
    try:
        response_line = proc.stdout.readline()
        if not response_line:
            print('❌ 未收到响应')
            proc.kill()
            return False

        response = json.loads(response_line.decode())
        tools = response.get('result', {}).get('tools', [])
        print(f'✅ Tools list成功: 共{len(tools)}个工具')
        for tool in tools:
            print(f'  - {tool.get("name", "Unknown")}: {tool.get("description", "")[:50]}...')
    except json.JSONDecodeError as e:
        print(f'❌ 响应解析失败: {e}')
        proc.kill()
        return False
    except Exception as e:
        print(f'❌ 读取响应失败: {e}')
        proc.kill()
        return False

    # 清理
    proc.kill()
    proc.wait()
    print('✅ 所有测试通过！')
    return True

if __name__ == '__main__':
    success = test_mcp_server()
    sys.exit(0 if success else 1)