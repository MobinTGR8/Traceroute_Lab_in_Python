"""
Additional Network Scanner Module
Provides ping functionality and network diagnostics
"""

import subprocess
import platform
import re

class NetworkScanner:
    @staticmethod
    def ping_host(host, count=4):
        """Ping a host and return statistics"""
        try:
            param = "-n" if platform.system().lower() == "windows" else "-c"
            cmd = ["ping", param, str(count), host]
            
            output = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if output.returncode == 0:
                # Parse ping results
                lines = output.stdout.split('\n')
                stats = {
                    'host': host,
                    'status': 'Reachable',
                    'output': output.stdout
                }
                
                # Extract packet loss and timing
                for line in lines:
                    if 'packets' in line.lower():
                        stats['summary'] = line.strip()
                    if 'time=' in line:
                        time_match = re.search(r'time=([\d.]+) ms', line)
                        if time_match:
                            stats['last_rtt'] = float(time_match.group(1))
                
                return stats
            else:
                return {
                    'host': host,
                    'status': 'Unreachable',
                    'output': output.stderr if output.stderr else output.stdout
                }
                
        except subprocess.TimeoutExpired:
            return {
                'host': host,
                'status': 'Timeout',
                'output': 'Ping request timed out'
            }
        except Exception as e:
            return {
                'host': host,
                'status': 'Error',
                'output': str(e)
            }