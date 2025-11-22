"""
Traceroute Lab with GUI
Network Path Analysis Tool
Author: MD Mobin Haque
ID: 2102064
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import subprocess
import platform
import time
import socket
import re

class AdvancedTracerouteGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Traceroute Lab in Python By MD Mobin Haque (2102064)")
        self.root.geometry("900x700")
        self.root.configure(bg='#0a0a2a')
        
        # Variables
        self.is_running = False
        self.current_thread = None
        self.hop_data = []
        
        self.setup_gui()
        self.apply_styling()
        
    def setup_gui(self):
        # Main container
        main_container = ttk.Frame(self.root, padding="15")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(header_frame, 
                              text="Traceroute Lab in Python",
                              font=("Arial", 20, "bold"),
                              fg="#00ff00",
                              bg='#0a0a2a')
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame,
                                 text="Visual Traceroute Implementation in Python",
                                 font=("Arial", 12),
                                 fg="#00bfff",
                                 bg='#0a0a2a')
        subtitle_label.pack(pady=(5, 0))
        
        # Control Panel
        control_frame = ttk.LabelFrame(main_container, text="Traceroute Controls", padding="15")
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Input section
        input_frame = ttk.Frame(control_frame)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(input_frame, text="Target Host:", 
                font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.host_entry = ttk.Entry(input_frame, width=35, font=("Arial", 10))
        self.host_entry.grid(row=0, column=1, padx=(0, 15))
        self.host_entry.insert(0, "google.com")
        
        # Options frame
        options_frame = ttk.Frame(control_frame)
        options_frame.pack(fill=tk.X)
        
        tk.Label(options_frame, text="Max Hops:").grid(row=0, column=0, padx=(0, 5))
        self.max_hops = ttk.Spinbox(options_frame, from_=1, to=64, width=8, value="30")
        self.max_hops.grid(row=0, column=1, padx=(0, 15))
        
        tk.Label(options_frame, text="Timeout (s):").grid(row=0, column=2, padx=(0, 5))
        self.timeout = ttk.Spinbox(options_frame, from_=1, to=10, width=8, value="2")
        self.timeout.grid(row=0, column=3, padx=(0, 15))
        
        # Button frame
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.start_btn = ttk.Button(button_frame, text="🚀 Start Traceroute", 
                                   command=self.start_traceroute)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_btn = ttk.Button(button_frame, text="⏹️ Stop", 
                                  command=self.stop_traceroute,
                                  state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_btn = ttk.Button(button_frame, text="🗑️ Clear", 
                                   command=self.clear_results)
        self.clear_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.export_btn = ttk.Button(button_frame, text="💾 Export Results", 
                                    command=self.export_results)
        self.export_btn.pack(side=tk.LEFT)
        
        # Progress section
        progress_frame = ttk.Frame(main_container)
        progress_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.progress = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X)
        
        # Results section
        results_frame = ttk.LabelFrame(main_container, text="Traceroute Results", padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(results_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Text results tab
        text_tab = ttk.Frame(self.notebook)
        self.notebook.add(text_tab, text="📋 Detailed Output")
        
        self.results_text = scrolledtext.ScrolledText(text_tab, 
                                                     wrap=tk.WORD,
                                                     font=("Consolas", 9),
                                                     bg='#1a1a3a',
                                                     fg='#00ff00')
        self.results_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Summary tab
        summary_tab = ttk.Frame(self.notebook)
        self.notebook.add(summary_tab, text="📊 Summary")
        
        self.summary_text = scrolledtext.ScrolledText(summary_tab,
                                                     wrap=tk.WORD,
                                                     font=("Arial", 10),
                                                     bg="#FFFFFF")
        self.summary_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        status_frame = ttk.Frame(main_container)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_var = tk.StringVar(value="Ready to start network analysis")
        status_bar = ttk.Label(status_frame, textvariable=self.status_var, 
                              relief=tk.SUNKEN, padding=(5, 2))
        status_bar.pack(fill=tk.X)
        
    def apply_styling(self):
        style = ttk.Style()
        style.configure('TFrame', background='#0a0a2a')
        style.configure('TLabelframe', background='#0a0a2a', font=('Arial', 10, 'bold'))
        style.configure('TLabelframe.Label', background='#0a0a2a', foreground='#00ff00')
        
    def start_traceroute(self):
        host = self.host_entry.get().strip()
        if not host:
            messagebox.showerror("Input Error", "Please enter a valid hostname or IP address")
            return
        
        # Validate host
        try:
            socket.gethostbyname(host)
        except socket.gaierror:
            messagebox.showerror("Host Error", f"Cannot resolve host: {host}")
            return
        
        self.is_running = True
        self.hop_data = []
        self.update_controls(False)
        self.progress.start(10)
        self.status_var.set(f"🔍 Tracing route to {host}...")
        
        # Clear previous results
        self.results_text.delete(1.0, tk.END)
        self.summary_text.delete(1.0, tk.END)
        
        header = f"""
╔══════════════════════════════════════════════════╗
║             NETWORK PATH ANALYSIS REPORT         ║
╠══════════════════════════════════════════════════╣
║ Target: {host:<35}       ║
║ Started: {time.strftime('%Y-%m-%d %H:%M:%S'):<30}           ║
╚══════════════════════════════════════════════════╝

"""
        self.results_text.insert(tk.END, header)
        self.results_text.insert(tk.END, "Hop | IP Address        | Hostname                  | RTT (ms)\n")
        self.results_text.insert(tk.END, "----|-------------------|---------------------------|----------\n")
        
        # Run in separate thread
        self.current_thread = threading.Thread(target=self.execute_traceroute, args=(host,))
        self.current_thread.daemon = True
        self.current_thread.start()
    
    def execute_traceroute(self, host):
        """Execute system traceroute command"""
        try:
            max_hops = self.max_hops.get()
            timeout = self.timeout.get()
            
            # Platform-specific commands
            system = platform.system().lower()
            if system == "windows":
                cmd = ["tracert", "-d", "-w", str(int(float(timeout)*1000)), 
                       "-h", max_hops, host]
            else:  # Linux, macOS, BSD
                cmd = ["traceroute", "-n", "-w", timeout, "-m", max_hops, host]
            
            self.root.after(0, self.update_display, f"Executing: {' '.join(cmd)}\n\n")
            
            process = subprocess.Popen(cmd, 
                                     stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE,
                                     text=True,
                                     bufsize=1,
                                     universal_newlines=True)
            
            # Process output in real-time
            for line in iter(process.stdout.readline, ''):
                if not self.is_running:
                    process.terminate()
                    break
                    
                if line.strip():
                    parsed_data = self.parse_traceroute_line(line, system)
                    if parsed_data:
                        self.hop_data.append(parsed_data)
                    
                    # Update GUI
                    self.root.after(0, self.update_display, line)
                    
            process.wait()
            
            # Check for errors
            if process.returncode != 0 and process.stderr:
                error_output = process.stderr.read()
                if error_output:
                    self.root.after(0, self.analysis_error, f"Command failed: {error_output}")
                    return
            
            if self.is_running:
                self.root.after(0, self.analysis_complete)
                
        except Exception as e:
            self.root.after(0, self.analysis_error, str(e))
    
    def parse_traceroute_line(self, line, system):
        """Parse traceroute output line to extract hop information"""
        line = line.strip()
        
        # Skip header lines and empty lines
        if (not line or 
            'traceroute' in line.lower() or 
            'tracing' in line.lower() or
            'over a maximum' in line.lower()):
            return None
        
        # Windows tracert format
        if system == "windows":
            if line[0].isdigit():
                parts = line.split()
                if len(parts) >= 2 and parts[0].isdigit():
                    hop_num = int(parts[0])
                    
                    # Find IP address (last element that looks like an IP)
                    ip = "Unknown"
                    for part in reversed(parts):
                        if self.is_valid_ip(part):
                            ip = part
                            break
                    
                    # Extract RTT values safely
                    rtt_values = []
                    for part in parts[1:]:
                        if part.replace('.', '').replace('<', '').isdigit():
                            try:
                                rtt_values.append(float(part))
                            except ValueError:
                                continue
                    
                    avg_rtt = sum(rtt_values) / len(rtt_values) if rtt_values else 0
                    
                    # Try to get hostname
                    hostname = "N/A"
                    if ip != "Unknown":
                        try:
                            hostname = socket.gethostbyaddr(ip)[0]
                        except (socket.herror, socket.gaierror):
                            hostname = "N/A"
                    
                    return {
                        'hop': hop_num,
                        'ip': ip,
                        'hostname': hostname,
                        'rtt': avg_rtt
                    }
        
        # Linux/Unix traceroute format
        else:
            # Pattern for Linux traceroute output: hop_num  hostname (ip)  rtt1 rtt2 rtt3
            pattern = r'^\s*(\d+)\s+(\S+)\s+\(([\d.]+)\)\s+([\d.]+\s+ms.*)'
            match = re.match(pattern, line)
            if match:
                hop_num = int(match.group(1))
                hostname = match.group(2)
                ip = match.group(3)
                
                # Extract RTT values
                rtt_part = match.group(4)
                rtt_values = []
                rtt_matches = re.findall(r'([\d.]+)\s*ms', rtt_part)
                for rtt_str in rtt_matches:
                    try:
                        rtt_values.append(float(rtt_str))
                    except ValueError:
                        continue
                
                avg_rtt = sum(rtt_values) / len(rtt_values) if rtt_values else 0
                
                return {
                    'hop': hop_num,
                    'ip': ip,
                    'hostname': hostname,
                    'rtt': avg_rtt
                }
            
            # Alternative pattern for timeout lines
            pattern_timeout = r'^\s*(\d+)\s+\*\s+\*\s+\*'
            match_timeout = re.match(pattern_timeout, line)
            if match_timeout:
                hop_num = int(match_timeout.group(1))
                return {
                    'hop': hop_num,
                    'ip': 'Timeout',
                    'hostname': 'N/A',
                    'rtt': 0
                }
        
        return None
    
    def is_valid_ip(self, ip_str):
        """Check if string is a valid IP address"""
        try:
            parts = ip_str.split('.')
            if len(parts) != 4:
                return False
            for part in parts:
                if not part.isdigit() or not 0 <= int(part) <= 255:
                    return False
            return True
        except:
            return False
    
    def update_display(self, line):
        """Update results display with new line"""
        self.results_text.insert(tk.END, line)
        self.results_text.see(tk.END)
    
    def update_controls(self, enabled):
        """Update control buttons state"""
        state = tk.NORMAL if enabled else tk.DISABLED
        self.start_btn.config(state=state)
        self.stop_btn.config(state=tk.DISABLED if enabled else tk.NORMAL)
        self.host_entry.config(state=state)
        self.max_hops.config(state=state)
        self.timeout.config(state=state)
    
    def stop_traceroute(self):
        """Stop the traceroute operation"""
        self.is_running = False
        self.status_var.set("⏹️ Traceroute stopped by user")
        self.progress.stop()
        self.update_controls(True)
    
    def clear_results(self):
        """Clear all results"""
        self.results_text.delete(1.0, tk.END)
        self.summary_text.delete(1.0, tk.END)
        self.hop_data = []
        self.status_var.set("Ready to start network analysis")
    
    def export_results(self):
        """Export results to file"""
        try:
            filename = f"traceroute_report_{time.strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.results_text.get(1.0, tk.END))
            messagebox.showinfo("Export Successful", f"Results exported to {filename}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {str(e)}")
    
    def analysis_complete(self):
        """Called when traceroute completes successfully"""
        self.is_running = False
        self.progress.stop()
        self.update_controls(True)
        self.status_var.set("✅ Traceroute completed successfully")
        
        # Generate summary
        self.generate_summary()
        
        completion_msg = f"""
╔══════════════════════════════════════════════════╗
║               ANALYSIS COMPLETED                 ║
╠══════════════════════════════════════════════════╣
║ Hops analyzed: {len(self.hop_data):<33}      ║
║ Completed: {time.strftime('%Y-%m-%d %H:%M:%S'):<30}           ║
╚══════════════════════════════════════════════════╝
"""
        self.results_text.insert(tk.END, completion_msg)
    
    def generate_summary(self):
        """Generate analysis summary"""
        if not self.hop_data:
            self.summary_text.insert(tk.END, "No data available for analysis.")
            return
            
        total_hops = len(self.hop_data)
        successful_hops = len([h for h in self.hop_data if h['ip'] not in ['Unknown', 'Timeout']])
        rtt_values = [h['rtt'] for h in self.hop_data if h['rtt'] > 0]
        avg_rtt = sum(rtt_values) / len(rtt_values) if rtt_values else 0
        max_rtt = max(rtt_values) if rtt_values else 0
        
        summary = f"""
📊 NETWORK ANALYSIS SUMMARY
────────────────────────────────────────────

📈 Basic Statistics:
• Total hops attempted: {total_hops}
• Successful hops: {successful_hops}
• Success rate: {(successful_hops/total_hops)*100:.1f}%

⏱️ Performance Metrics:
• Average RTT: {avg_rtt:.2f} ms
• Maximum RTT: {max_rtt:.2f} ms

🌍 Network Path:
"""
        
        for hop in self.hop_data[:15]:  # Show first 15 hops
            if hop['ip'] == 'Timeout':
                status = "⏱️"
                display_text = f"Hop {hop['hop']:2d}: {status} Request timed out\n"
            elif hop['ip'] == 'Unknown':
                status = "❓"
                display_text = f"Hop {hop['hop']:2d}: {status} Unknown\n"
            else:
                status = "✅"
                display_text = f"Hop {hop['hop']:2d}: {status} {hop['ip']:15} ({hop['rtt']:.1f} ms)\n"
            summary += display_text
        
        if total_hops > 15:
            summary += f"... and {total_hops - 15} more hops\n"
        
        # Add network insights
        summary += f"\n💡 Network Insights:\n"
        if avg_rtt < 50:
            summary += "• Excellent connection quality\n"
        elif avg_rtt < 100:
            summary += "• Good connection quality\n"
        elif avg_rtt < 200:
            summary += "• Average connection quality\n"
        else:
            summary += "• High latency detected\n"
            
        if successful_hops / total_hops > 0.8:
            summary += "• High path reliability\n"
        else:
            summary += "• Some network instability detected\n"
        
        self.summary_text.insert(tk.END, summary)
        self.notebook.select(1)  # Switch to summary tab
    
    def analysis_error(self, error_msg):
        """Handle analysis errors"""
        self.is_running = False
        self.progress.stop()
        self.update_controls(True)
        self.status_var.set(f"❌ Error: {error_msg}")
        
        error_display = f"\n⚠️  TRACEROUTE ERROR:\n{error_msg}\n"
        self.results_text.insert(tk.END, error_display)
        messagebox.showerror("Analysis Error", f"Traceroute failed:\n{error_msg}")

def main():
    """Main application entry point"""
    try:
        root = tk.Tk()
        app = AdvancedTracerouteGUI(root)
        
        # Center window on screen
        root.update_idletasks()
        x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
        y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
        root.geometry(f"+{x}+{y}")
        
        root.mainloop()
    except Exception as e:
        print(f"Failed to start application: {e}")
        messagebox.showerror("Startup Error", f"Application failed to start:\n{e}")

if __name__ == "__main__":
    main()