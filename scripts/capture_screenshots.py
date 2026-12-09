"""
Comprehensive Multi-Page Screenshot Capture Script for CyberShield
"""
import os
import sys
import time
import json
import base64
import socket
import struct
import subprocess
import urllib.request

def get_websocket_frame(payload_bytes):
    mask = os.urandom(4)
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload_bytes))
    length = len(payload_bytes)
    header = bytearray([0x81])
    if length < 126:
        header.append(0x80 | length)
    elif length < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack('>H', length))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack('>Q', length))
    header.extend(mask)
    header.extend(masked)
    return header

def recv_ws_frame(sock):
    b1 = sock.recv(1)
    if not b1:
        return b""
    b2 = sock.recv(1)
    opcode = b1[0] & 0x0F
    masked = bool(b2[0] & 0x80)
    length = b2[0] & 0x7F
    if length == 126:
        length = struct.unpack('>H', sock.recv(2))[0]
    elif length == 127:
        length = struct.unpack('>Q', sock.recv(8))[0]
    
    mask = b""
    if masked:
        mask = sock.recv(4)
    
    payload = bytearray()
    remaining = length
    while remaining > 0:
        chunk = sock.recv(min(65536, remaining))
        if not chunk:
            break
        payload.extend(chunk)
        remaining -= len(chunk)
    
    if masked:
        payload = bytearray(b ^ mask[i % 4] for i, b in enumerate(payload))
    return bytes(payload)

class ChromeCDPClient:
    def __init__(self, port=9222):
        self.port = port
        self.proc = None
        self.sock = None
        self.cmd_id = 100

    def start(self, url="http://localhost:8501", width=1440, height=1150):
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        self.proc = subprocess.Popen([
            chrome_path,
            "--headless=new",
            f"--remote-debugging-port={self.port}",
            "--disable-gpu",
            f"--window-size={width},{height}",
            url
        ])
        time.sleep(3.5)
        
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json") as r:
            tabs = json.loads(r.read().decode())
            tab = [t for t in tabs if "8501" in t.get("url", "")][0]
            ws_url = tab["webSocketDebuggerUrl"]
        
        path = ws_url.split(str(self.port))[1]
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect(("127.0.0.1", self.port))
        
        key = base64.b64encode(os.urandom(16)).decode("utf-8")
        handshake = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{self.port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(handshake.encode("utf-8"))
        res = self.sock.recv(4096)
        assert b"101 " in res, f"Handshake failed: {res}"
        print("[CDP] Connected successfully.")

    def send_cmd(self, method, params=None):
        self.cmd_id += 1
        cid = self.cmd_id
        payload = json.dumps({"id": cid, "method": method, "params": params or {}}).encode("utf-8")
        if self.sock:
            self.sock.sendall(get_websocket_frame(payload))
        
        while self.sock:
            resp = recv_ws_frame(self.sock)
            if not resp:
                break
            try:
                msg = json.loads(resp.decode("utf-8", errors="ignore"))
                if msg.get("id") == cid:
                    return msg
            except Exception:
                continue
        return None

    def evaluate(self, script):
        return self.send_cmd("Runtime.evaluate", {"expression": script})

    def capture_screenshot(self, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        res = self.send_cmd("Page.captureScreenshot", {"format": "png"})
        if res and "result" in res and "data" in res["result"]:
            img_data = base64.b64decode(res["result"]["data"])
            with open(output_path, "wb") as f:
                f.write(img_data)
            print(f"[OK] Saved {os.path.basename(output_path)} ({len(img_data)} bytes)")
            return True
        print(f"[ERR] Failed {output_path}")
        return False

    def close(self):
        if self.sock:
            self.sock.close()
        if self.proc:
            self.proc.terminate()
            time.sleep(1)

def run_all_captures():
    os.makedirs("docs/images", exist_ok=True)
    client = ChromeCDPClient()
    client.start("http://localhost:8501", width=1440, height=1150)
    
    try:
        time.sleep(3.5)
        
        # 1. Page 1: Mission Control
        print("--> Capturing Page 1: Mission Control...")
        client.capture_screenshot("docs/images/01_mission_control.png")
        
        # 2. Page 2: Threat Scanner & Live Scan (DDoS)
        print("--> Navigating to Page 2 (Live Threat Scanner)...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[1].click()")
        time.sleep(3.0)
        
        print("--> Clicking Run CyberShield Threat Scan...")
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const scanBtn = btns.find(b => b.innerText.includes('Run CyberShield Threat Scan'));
            if (scanBtn) { scanBtn.click(); return 'Clicked'; }
            return 'Not found';
        })()
        """)
        time.sleep(3.5)
        client.capture_screenshot("docs/images/02_live_threat_scanner_ddos.png")
        
        # 3. Page 3: Model Zoo & Calibration
        print("--> Navigating to Page 3 (Model Zoo & Calibration)...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[2].click()")
        time.sleep(3.0)
        client.capture_screenshot("docs/images/03_model_zoo_calibration.png")
        
        # 4. Page 4: Explainability & TreeSHAP
        print("--> Navigating to Page 4 (Explainability Studio)...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[3].click()")
        time.sleep(3.0)
        
        print("--> Clicking Compute Local TreeSHAP Explanation...")
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const xaiBtn = btns.find(b => b.innerText.includes('Compute Local TreeSHAP Explanation'));
            if (xaiBtn) { xaiBtn.click(); return 'Clicked'; }
            return 'Not found';
        })()
        """)
        time.sleep(3.5)
        client.capture_screenshot("docs/images/04_explainability_waterfall.png")
        
        # 5. Page 5: Robustness & Adversarial Stress Lab
        print("--> Navigating to Page 5 (Robustness & Adversarial Lab)...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[4].click()")
        time.sleep(3.0)
        client.capture_screenshot("docs/images/05_adversarial_stress_lab.png")
        
        # 6. Page 6: Dataset Registry & Feature Analytics
        print("--> Navigating to Page 6 (Dataset Registry)...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[5].click()")
        time.sleep(3.0)
        client.capture_screenshot("docs/images/06_dataset_registry.png")
        
        # 7. Page 7: SIEM Audit Logs & MITRE ATT&CK
        print("--> Navigating to Page 7 (SIEM Audit Logs)...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[6].click()")
        time.sleep(3.0)
        client.capture_screenshot("docs/images/07_siem_audit_logs.png")
        
        # 8. Page 8: Complete System Manual
        print("--> Navigating to Page 8 (Complete System Manual)...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[7].click()")
        time.sleep(3.0)
        client.capture_screenshot("docs/images/08_system_manual.png")
        
        print("==> All screenshots captured successfully!")
    finally:
        client.close()

if __name__ == "__main__":
    run_all_captures()
