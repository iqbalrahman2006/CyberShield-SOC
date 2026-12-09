import os
import sys
import time
sys.path.insert(0, os.path.abspath("."))
from scripts.test_conflict_capture import ChromeCDPClient

def find():
    client = ChromeCDPClient()
    client.start('http://localhost:8501', 1440, 1150)
    time.sleep(3.0)
    res = client.evaluate("""
    (function() {
        const scrollables = Array.from(document.querySelectorAll('*')).filter(el => {
            const style = window.getComputedStyle(el);
            return el.scrollHeight > el.clientHeight && (style.overflowY === 'auto' || style.overflowY === 'scroll');
        });
        return scrollables.map(el => (el.tagName + ' ' + el.className + ' [testId=' + el.getAttribute('data-testid') + ']')).join(' || ');
    })()
    """)
    if res:
        print("Found scrollables:", res.get("result", {}).get("value"))
    client.close()

if __name__ == "__main__":
    find()
