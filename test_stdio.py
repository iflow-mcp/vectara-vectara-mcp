#!/usr/bin/env python3
"""
Simple test script to verify the MCP server can start and list tools
"""
import subprocess
import json
import os
import sys
import time

def test_mcp_server():
    """Test the MCP server using stdio"""
    env = os.environ.copy()
    env['VECTARA_API_KEY'] = 'test-key-for-validation'

    # Start the server
    proc = subprocess.Popen(
        ['/usr/local/bin/python3.11', '-m', 'vectara_mcp', '--stdio'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        cwd='/app/auto-mcp-upload/data/1870'
    )

    try:
        # Wait for server to start
        time.sleep(2)

        # Send initialize request
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }

        proc.stdin.write(json.dumps(init_request) + '\n')
        proc.stdin.flush()

        # Wait for response
        time.sleep(1)

        # Send tools/list request
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }

        proc.stdin.write(json.dumps(tools_request) + '\n')
        proc.stdin.flush()

        # Read response
        time.sleep(2)

        # Get stdout
        proc.stdin.close()
        output = proc.stdout.read()

        print("=== MCP Server Output ===")
        print(output)

        # Try to parse the last response
        lines = output.strip().split('\n')
        if lines:
            try:
                last_response = json.loads(lines[-1])
                if 'result' in last_response and 'tools' in last_response['result']:
                    tools = last_response['result']['tools']
                    print(f"\n✓ Server is working! Found {len(tools)} tools:")
                    for tool in tools:
                        print(f"  - {tool['name']}: {tool.get('description', 'No description')}")
                    return True
            except json.JSONDecodeError:
                pass

        print("\n✗ Failed to parse server response")
        return False

    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

if __name__ == '__main__':
    success = test_mcp_server()
    sys.exit(0 if success else 1)