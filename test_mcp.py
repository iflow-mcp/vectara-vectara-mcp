#!/usr/bin/env python3.11
import subprocess
import json
import os
import sys

def test_mcp():
    env = os.environ.copy()
    env['VECTARA_API_KEY'] = 'test-key-for-validation'

    proc = subprocess.Popen(
        ['/usr/local/bin/python3.11', '-m', 'vectara_mcp', '--transport', 'stdio'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        cwd='/app/auto-mcp-upload/data/1870'
    )

    try:
        # Initialize
        init_msg = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "test", "version": "1.0"}
            }
        }) + '\n'
        proc.stdin.write(init_msg)
        proc.stdin.flush()

        import time
        time.sleep(1)

        # List tools
        tools_msg = json.dumps({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }) + '\n'
        proc.stdin.write(tools_msg)
        proc.stdin.flush()

        time.sleep(1)
        proc.stdin.close()

        output = proc.stdout.read()
        lines = [l for l in output.split('\n') if l.strip()]

        if lines:
            try:
                resp = json.loads(lines[-1])
                if 'result' in resp and 'tools' in resp['result']:
                    tools = resp['result']['tools']
                    print(f"✓ Success! Found {len(tools)} tools:")
                    for t in tools:
                        print(f"  - {t['name']}")
                    return True
            except:
                pass

        print(f"Output: {output}")
        return False
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except:
            proc.kill()

if __name__ == '__main__':
    sys.exit(0 if test_mcp() else 1)