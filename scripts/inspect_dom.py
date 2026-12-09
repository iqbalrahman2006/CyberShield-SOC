import time
import os
from capture_screenshots import ChromeCDPClient

client = ChromeCDPClient(port=9225)
client.start("http://localhost:8501")
time.sleep(3)

# Test clicking the radio input directly
click_script = """
(function() {
    const inputs = document.querySelectorAll('[data-testid="stRadio"] input[type="radio"]');
    if (inputs.length > 1) {
        inputs[1].click();
        return "Clicked input[1]";
    }
    return "Inputs not found: " + inputs.length;
})()
"""
res = client.evaluate(click_script)
print("Click input result:", res)
time.sleep(3)

# Take screenshot to see if it moved to page 2
client.capture_screenshot(os.path.abspath("docs/images/test_page2.png"))
client.close()
