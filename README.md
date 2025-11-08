# 🛰️ Network Scanner (Local Version)

This is a **standalone desktop tool** built with Python and Tkinter that performs:
- Automatic **network scanning** using `nmap`
- Live **packet capture and analysis** using `pyshark`
- Real-time **interface detection**, with friendly names on Windows and Linux

No backend or web server is required — this app runs entirely on your local machine.

---

## ⚙️ Requirements

Make sure you have the following installed on your system:

- **Python 3.8+**
- **nmap** → [Download here](https://nmap.org/download.html)
- **Wireshark/TShark** → [Download here](https://www.wireshark.org/download.html)
- **pip** (Python package manager)

---

## 📦 Installation

1. Clone or download this repository:
   ```bash
   git clone https://github.com/yourusername/network-scanner-demo.git
   cd code 
   copy main.py 

   Install the dependencies:
    pip install pyshark asyncio
Run the application with:

python main.py