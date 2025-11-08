import tkinter as tk
from tkinter import ttk
import subprocess
import pyshark
import threading
import asyncio
import socket
import ipaddress


def get_all_interfaces():
    """Get all available network interfaces with user-friendly names."""
    try:
        raw_interfaces = pyshark.LiveCapture().interfaces
        friendly_interfaces = []

        # Detect OS and get user-friendly names
        import platform
        if platform.system() == "Windows":
            try:
                # Use PowerShell to fetch friendly interface names
                ps_output = subprocess.check_output(
                    ["powershell", "-Command", "Get-NetAdapter | Select-Object Name, InterfaceDescription"],
                    text=True
                ).splitlines()
                ps_output = ps_output[2:]  # Skip headers
                for line in ps_output:
                    if line.strip():
                        name_desc = " ".join(line.split())  # Clean whitespace
                        friendly_interfaces.append(name_desc)
            except Exception as e:
                friendly_interfaces = raw_interfaces
        elif platform.system() == "Linux":
            try:
                # Use 'ip link' to get friendly interface names
                linux_output = subprocess.check_output(["ip", "link"], text=True).splitlines()
                for line in linux_output:
                    if line and ":" in line:
                        parts = line.split(": ")
                        friendly_interfaces.append(parts[1] if len(parts) > 1 else parts[0])
            except Exception as e:
                friendly_interfaces = raw_interfaces
        else:
            friendly_interfaces = raw_interfaces

        # Fallback to raw names if no friendly names found
        if not friendly_interfaces:
            friendly_interfaces = raw_interfaces

        # Return a mapping of raw to friendly names
        return {friendly: raw for friendly, raw in zip(friendly_interfaces, raw_interfaces)}

    except Exception as e:
        return {}


def get_local_ip_range():
    """Detect the local IP address and calculate the IP range."""
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        ip = ipaddress.ip_network(local_ip + "/24", strict=False)
        return str(ip)
    except Exception:
        return None


def auto_scan_and_analyze():
    """Automatically perform network scanning and packet analysis."""
    result_text.delete(1.0, tk.END)
    result_text.insert(tk.END, "Starting automatic scanning and analysis...\n\n")

    # Get the selected interface (friendly name)
    selected_friendly_interface = interface_combo.get()
    if not selected_friendly_interface:
        result_text.insert(tk.END, "No interface selected. Please choose an interface.\n")
        return

    # Map friendly name to raw interface name
    selected_raw_interface = interfaces_mapping.get(selected_friendly_interface)
    if not selected_raw_interface:
        result_text.insert(tk.END, "Error: Selected interface not found in mapping.\n")
        return
    result_text.insert(tk.END, f"Selected interface: {selected_friendly_interface} ({selected_raw_interface})\n\n")

    # Detect local IP range
    ip_range = get_local_ip_range()
    if not ip_range:
        result_text.insert(tk.END, "Unable to detect local IP range.\n")
        return
    result_text.insert(tk.END, f"Detected local IP range: {ip_range}\n\n")

    # Perform network scan
    result_text.insert(tk.END, "Scanning network...\n")
    try:
        scan_output = subprocess.check_output(["nmap", "-F", ip_range], text=True)
        result_text.insert(tk.END, f"Network scan results:\n{scan_output}\n")
    except Exception as e:
        result_text.insert(tk.END, f"Error during network scan: {str(e)}\n")
        return

    # Perform packet capture
    result_text.insert(tk.END, "Capturing packets...\n")

    def capture_packets():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            # Capture packets on the selected raw interface
            capture = pyshark.LiveCapture(interface=selected_raw_interface)
            packets = capture.sniff(timeout=10)  # Capture packets for 10 seconds
            if not packets:
                result_text.insert(tk.END, "No packets captured. Ensure traffic is present on the network.\n")
                return

            for idx, packet in enumerate(packets[:20], 1):  # Limit to 20 packets
                result_text.insert(
                    tk.END,
                    f"Packet {idx}: {packet.highest_layer}, "
                    f"Source: {getattr(packet, 'ip.src', 'N/A')}, "
                    f"Destination: {getattr(packet, 'ip.dst', 'N/A')}, "
                    f"Length: {packet.length} bytes\n"
                )
            result_text.insert(tk.END, f"Total packets captured: {len(packets)}\n")
            capture.close()
        except Exception as e:
            result_text.insert(tk.END, f"Error during packet capture: {str(e)}\n")
        finally:
            loop.close()

    threading.Thread(target=capture_packets, daemon=True).start()


def save_results_to_file():
    """Save the content of the result_text area to a file."""
    try:
        with open("results.txt", "w") as file:
            file.write(result_text.get(1.0, tk.END))  # Get all text from the Text widget
        result_text.insert(tk.END, "Results saved to results.txt\n")
    except Exception as e:
        result_text.insert(tk.END, f"Error saving results: {str(e)}\n")


def on_closing():
    """Clean up resources on application exit."""
    try:
        loop = asyncio.get_event_loop()
        if not loop.is_closed():
            loop.run_until_complete(asyncio.sleep(0.1))
            loop.stop()
            loop.close()
    except Exception:
        pass
    window.destroy()


# Create the main application window
window = tk.Tk()
window.title("AI-Powered Network Scanner")

# Add a dropdown for selecting the interface
interface_label = tk.Label(window, text="Select Interface:")
interface_label.pack()

interfaces_mapping = get_all_interfaces()  # Get a mapping of friendly to raw names
friendly_interfaces = list(interfaces_mapping.keys())  # Friendly names for the dropdown
interface_combo = ttk.Combobox(window, values=friendly_interfaces)
interface_combo.pack()

# Add a button to start the automated process
auto_scan_button = tk.Button(window, text="Start Automatic Scan and Analysis", command=auto_scan_and_analyze)
auto_scan_button.pack()

# Add a button to save results to a file
save_results_button = tk.Button(window, text="Save Results to File", command=save_results_to_file)
save_results_button.pack()

# Add a text area to display results
result_text = tk.Text(window, height=30, width=100)
result_text.pack()

# Handle window close event
window.protocol("WM_DELETE_WINDOW", on_closing)

# Start the Tkinter main loop
window.mainloop()
