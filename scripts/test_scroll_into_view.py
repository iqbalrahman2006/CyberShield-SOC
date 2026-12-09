import os
import sys
import time
sys.path.insert(0, os.path.abspath("."))
from scripts.test_conflict_capture import ChromeCDPClient

def test():
    client = ChromeCDPClient()
    client.start('http://localhost:8501', 1440, 1150)
    time.sleep(3.0)
    print("--> Clicking trace button...")
    client.evaluate("""
    (function() {
        const btns = Array.from(document.querySelectorAll('button'));
        const btn = btns.find(b => b.innerText.includes('Run Live End-to-End Telemetry Trace'));
        if (btn) {
            btn.scrollIntoView({ block: 'center' });
            btn.click();
            return 'Clicked';
        }
        return 'Not found';
    })()
    """)
    time.sleep(3.5)

    print("--> Scrolling results into view...")
    client.evaluate("""
    (function() {
        const exp = document.querySelector('[data-testid="stExpander"]');
        if (exp) {
            exp.scrollIntoView({ block: 'center' });
            return 'Scrolled expander into view';
        }
        return 'Expander not found';
    })()
    """)
    time.sleep(1.5)

    client.capture_screenshot("docs/images/01_pipeline_trace_execution.png")
    client.close()
    print("Done!")

if __name__ == "__main__":
    test()
