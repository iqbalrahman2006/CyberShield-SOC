import os
import sys
import time
import json
sys.path.insert(0, os.path.abspath("."))
from scripts.test_conflict_capture import ChromeCDPClient

def capture_recipe4():
    client = ChromeCDPClient()
    client.start('http://localhost:8501', 1440, 1150)
    try:
        time.sleep(3.0)
        # Page 2
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[1].click()")
        time.sleep(3.0)

        portscan_data = {
            "Flow Duration": 2500,
            "Total Fwd Packets": 2,
            "Total Backward Packets": 1,
            "Total Length of Fwd Packets": 88,
            "Total Length of Bwd Packets": 44,
            "Flow Bytes/s": 52.8,
            "Flow Packets/s": 1.2,
            "Flow IAT Mean": 1200.0,
            "SYN Flag Count": 2,
            "ACK Flag Count": 0
        }
        p_json = json.dumps(portscan_data, indent=2)

        client.evaluate(f"""
        (function() {{
            const ta = document.querySelector('textarea');
            if (ta) {{
                ta.focus();
                const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
                nativeSetter.call(ta, {json.dumps(p_json)});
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
        client.capture_screenshot("docs/images/05_recipe4_stealth_portscan.png")
        print("[OK] Recipe 4 screenshot captured!")
    finally:
        client.close()

if __name__ == "__main__":
    capture_recipe4()
