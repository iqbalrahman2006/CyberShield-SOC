import os
import sys
import time
import json
sys.path.insert(0, os.path.abspath("."))
from scripts.test_conflict_capture import ChromeCDPClient

def capture_conflict():
    client = ChromeCDPClient()
    client.start('http://localhost:8501', 1440, 1150)
    try:
        time.sleep(3.0)
        # Go to Page 2
        print("--> Navigating to Page 2...")
        client.evaluate("document.querySelectorAll('[data-testid=\"stRadio\"] input[type=\"radio\"]')[1].click()")
        time.sleep(3.0)

        # Recipe 3 JSON that forces IoT models to disagree
        conflict_data = {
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
        }
        json_str = json.dumps(conflict_data, indent=2)

        print("--> Updating textarea...")
        client.evaluate(f"""
        (function() {{
            const ta = document.querySelector('textarea');
            if (ta) {{
                ta.focus();
                const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
                nativeSetter.call(ta, {json.dumps(json_str)});
                ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }}
        }})()
        """)
        time.sleep(1.0)

        print("--> Sending Ctrl+Enter...")
        client.send_cmd("Input.dispatchKeyEvent", {
            "type": "keyDown",
            "modifiers": 2,
            "key": "Enter",
            "code": "Enter",
            "windowsVirtualKeyCode": 13,
            "nativeVirtualKeyCode": 13
        })
        client.send_cmd("Input.dispatchKeyEvent", {
            "type": "keyUp",
            "modifiers": 2,
            "key": "Enter",
            "code": "Enter",
            "windowsVirtualKeyCode": 13,
            "nativeVirtualKeyCode": 13
        })
        time.sleep(2.0)

        print("--> Clicking Run CyberShield Threat Scan...")
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const scanBtn = btns.find(b => b.innerText.includes('Run CyberShield Threat Scan'));
            if (scanBtn) scanBtn.click();
        })()
        """)
        time.sleep(3.5)

        client.capture_screenshot("docs/images/03_recipe3_conflict_detected.png")
        print("[DONE] Conflict screenshot captured!")
    finally:
        client.close()

if __name__ == "__main__":
    capture_conflict()
