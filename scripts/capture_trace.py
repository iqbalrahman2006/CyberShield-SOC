import os
import sys
import time
sys.path.insert(0, os.path.abspath("."))
from scripts.test_conflict_capture import ChromeCDPClient

def capture_trace():
    client = ChromeCDPClient()
    client.start('http://localhost:8501', 1440, 1150)
    try:
        time.sleep(3.0)
        print("--> Clicking Run Live End-to-End Telemetry Trace...")
        client.evaluate("""
        (function() {
            const btns = Array.from(document.querySelectorAll('button'));
            const btn = btns.find(b => b.innerText.includes('Run Live End-to-End Telemetry Trace'));
            if (btn) btn.click();
        })()
        """)
        time.sleep(3.5)

        print("--> Scrolling container to reveal 7-layer architectural trace log...")
        client.evaluate("""
        (function() {
            const container = document.querySelector('[data-testid="stAppViewContainer"]') || document.querySelector('section.main');
            if (container) {
                container.scrollTop = 550;
            }
        })()
        """)
        time.sleep(1.5)

        client.capture_screenshot("docs/images/01_pipeline_trace_execution.png")
        print("[OK] Trace capture completed!")
    finally:
        client.close()

if __name__ == "__main__":
    capture_trace()
