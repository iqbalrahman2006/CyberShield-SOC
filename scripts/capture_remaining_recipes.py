import os
import sys
import time
import json
sys.path.insert(0, os.path.abspath("."))
from scripts.test_conflict_capture import ChromeCDPClient

def capture_remaining():
    client = ChromeCDPClient()
    client.start('http://localhost:8501', 1440, 1150)
    try:
        time.sleep(3.0)
        
        # 1. Page 1: Pipeline Trace Simulator
        print("--> Page 1: Scrolling down to Trace Simulator...")
        client.evaluate("window.scrollTo(0, 600);")
        time.sleep(1.0)
        print("--> Page 1: Clicking Run Live End-to-End Telemetry Trace...")
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const btn = btns.find(b => b.innerText.includes('Run Live End-to-End Telemetry Trace'));
            if (btn) { btn.click(); return 'Clicked trace'; }
            return 'Not found';
        })()
        """)
        time.sleep(3.5)
        client.evaluate("window.scrollTo(0, 750);")
        time.sleep(1.0)
        client.capture_screenshot("docs/images/01_pipeline_trace_execution.png")

        # 2. Page 2: Recipe 1 Benign Web Traffic
        print("--> Navigating to Page 2...")
        client.evaluate("window.scrollTo(0, 0);")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[1].click()")
        time.sleep(3.0)

        benign_data = {
            "Flow Duration": 65000,
            "Total Fwd Packets": 12,
            "Total Backward Packets": 14,
            "Total Length of Fwd Packets": 1240,
            "Total Length of Bwd Packets": 18200,
            "Flow Bytes/s": 298.5,
            "Flow Packets/s": 0.4,
            "Flow IAT Mean": 2500.0,
            "SYN Flag Count": 1,
            "ACK Flag Count": 12
        }
        b_json = json.dumps(benign_data, indent=2)

        print("--> Entering Benign JSON...")
        client.evaluate(f"""
        (function() {{
            const ta = document.querySelector('textarea');
            if (ta) {{
                ta.focus();
                const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
                nativeSetter.call(ta, {json.dumps(b_json)});
                ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }}
        }})()
        """)
        time.sleep(0.5)
        # Ctrl+Enter
        client.send_cmd("Input.dispatchKeyEvent", {"type": "keyDown", "modifiers": 2, "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13})
        client.send_cmd("Input.dispatchKeyEvent", {"type": "keyUp", "modifiers": 2, "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13})
        time.sleep(1.5)

        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const scanBtn = btns.find(b => b.innerText.includes('Run CyberShield Threat Scan'));
            if (scanBtn) scanBtn.click();
        })()
        """)
        time.sleep(3.5)
        client.capture_screenshot("docs/images/02_recipe1_benign_traffic.png")

        # 3. Page 2: Recipe 5 Memory Injection
        print("--> Entering Memory Injection JSON...")
        mem_data = {
            "pslist.nproc": 56,
            "pslist.nppid": 18,
            "pslist.avg_threads": 14.8,
            "dlllist.ndlls": 288,
            "handles.nhandles": 9100,
            "ldrmodules.not_in_load": 24,
            "malfind.ninjections": 11,
            "callbacks.ncallbacks": 145
        }
        m_json = json.dumps(mem_data, indent=2)

        client.evaluate(f"""
        (function() {{
            const ta = document.querySelector('textarea');
            if (ta) {{
                ta.focus();
                const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
                nativeSetter.call(ta, {json.dumps(m_json)});
                ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }}
        }})()
        """)
        time.sleep(0.5)
        # Ctrl+Enter
        client.send_cmd("Input.dispatchKeyEvent", {"type": "keyDown", "modifiers": 2, "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13})
        client.send_cmd("Input.dispatchKeyEvent", {"type": "keyUp", "modifiers": 2, "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13})
        time.sleep(1.5)

        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const scanBtn = btns.find(b => b.innerText.includes('Run CyberShield Threat Scan'));
            if (scanBtn) scanBtn.click();
        })()
        """)
        time.sleep(3.5)
        client.capture_screenshot("docs/images/04_recipe5_memory_injection.png")

        print("[OK] All remaining recipes captured successfully!")
    finally:
        client.close()

if __name__ == "__main__":
    capture_remaining()
