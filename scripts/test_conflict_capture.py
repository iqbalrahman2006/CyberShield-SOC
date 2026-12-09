"""
Test capturing conflict detection and trace execution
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
        print("[CDP] Connected.")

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

def run():
    client = ChromeCDPClient()
    client.start("http://localhost:8501", width=1440, height=1150)
    try:
        time.sleep(3.0)
        
        # 1. Page 1: Run Live End-to-End Telemetry Trace
        print("--> Page 1: Triggering Trace Simulator...")
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const btn = btns.find(b => b.innerText.includes('Run Live End-to-End Telemetry Trace'));
            if (btn) { btn.click(); return 'Clicked'; }
            return 'Not found';
        })()
        """)
        time.sleep(3.0)
        client.capture_screenshot("docs/images/01_pipeline_trace_execution.png")

        # 2. Page 2: Benign Traffic
        print("--> Navigating to Page 2...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[1].click()")
        time.sleep(3.0)

        # Select preset: Benign Web Traffic (UNSW-NB15)
        print("--> Selecting Benign Preset...")
        client.evaluate("""
        (function() {
            // Find the selectbox for preset
            const selectboxes = document.querySelectorAll('[data-testid="stSelectbox"]');
            if (selectboxes.length > 0) {
                // Click the selectbox to open dropdown
                const box = selectboxes[0].querySelector('div[role="combobox"], [data-baseweb="select"]');
                if (box) box.click();
            }
        })()
        """)
        time.sleep(1.0)
        # Select option 2: Benign Web Traffic
        client.evaluate("""
        (function() {
            const options = Array.from(document.querySelectorAll('li[role="option"]'));
            const benignOpt = options.find(o => o.innerText.includes('Benign Web Traffic'));
            if (benignOpt) { benignOpt.click(); return 'Clicked option'; }
            return 'Option not found';
        })()
        """)
        time.sleep(2.0)
        # Click Run Threat Scan
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const scanBtn = btns.find(b => b.innerText.includes('Run CyberShield Threat Scan'));
            if (scanBtn) { scanBtn.click(); return 'Clicked'; }
        })()
        """)
        time.sleep(3.5)
        client.capture_screenshot("docs/images/02_recipe1_benign_traffic.png")

        # 3. Recipe 3: Test Conflict Detection by pasting custom JSON
        print("--> Testing Custom Conflict JSON in textarea...")
        conflict_json = json.dumps({
            "seq": 500,
            "stddev": 0.5,
            "N_IN_Conn_P_SrcIP": 10,
            "min": 0.1,
            "state_number": 1,
            "mean": 0.5,
            "drate": 0.0,
            "srate": 50.0,
            "max": 1.0,
            "duration": 5.0,
            "src_bytes": 1000,
            "dst_bytes": 200,
            "missed_bytes": 0
        }, indent=2)

        client.evaluate(f"""
        (function() {{
            const ta = document.querySelector('textarea');
            if (ta) {{
                const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
                nativeSetter.call(ta, {json.dumps(conflict_json)});
                ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
                ta.dispatchEvent(new Event('change', {{ bubbles: true }}));
                return 'Updated textarea';
            }}
            return 'Textarea not found';
        }})()
        """)
        time.sleep(1.5)
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const scanBtn = btns.find(b => b.innerText.includes('Run CyberShield Threat Scan'));
            if (scanBtn) { scanBtn.click(); return 'Clicked'; }
        })()
        """)
        time.sleep(3.5)
        client.capture_screenshot("docs/images/03_recipe3_conflict_detected.png")

        # 4. Recipe 5: Memory Injection
        print("--> Selecting Endpoint Volatile Memory Preset...")
        client.evaluate("""
        (function() {
            const selectboxes = document.querySelectorAll('[data-testid="stSelectbox"]');
            if (selectboxes.length > 0) {
                const box = selectboxes[0].querySelector('div[role="combobox"], [data-baseweb="select"]');
                if (box) box.click();
            }
        })()
        """)
        time.sleep(1.0)
        client.evaluate("""
        (function() {
            const options = Array.from(document.querySelectorAll('li[role="option"]'));
            const memOpt = options.find(o => o.innerText.includes('Endpoint Volatile Memory'));
            if (memOpt) { memOpt.click(); return 'Clicked option'; }
            return 'Option not found';
        })()
        """)
        time.sleep(2.0)
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const scanBtn = btns.find(b => b.innerText.includes('Run CyberShield Threat Scan'));
            if (scanBtn) { scanBtn.click(); return 'Clicked'; }
        })()
        """)
        time.sleep(3.5)
        client.capture_screenshot("docs/images/04_recipe5_memory_injection.png")

        print("--> All extra captures completed!")
    finally:
        client.close()

if __name__ == "__main__":
    run()
