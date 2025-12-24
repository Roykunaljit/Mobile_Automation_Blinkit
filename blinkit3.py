import time
import subprocess
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

def type_slowly(driver, element, text):
    element.click()
    actions = ActionChains(driver)
    for char in text:
        actions.send_keys(char)
        actions.pause(0.2)
    actions.perform()

# Launch App
subprocess.run(["adb", "shell", "monkey", "-p", "com.grofers.customerapp", "-c", "android.intent.category.LAUNCHER", "1"], capture_output=True)
time.sleep(3)

options = UiAutomator2Options()
options.device_name = "emulator-5554"
options.automation_name = "UiAutomator2"
options.no_reset = True
options.new_command_timeout = 300

driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
wait = WebDriverWait(driver, 30)

try:
    # 1. Location Permission
    try:
        wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.android.permissioncontroller:id/permission_allow_foreground_only_button"))).click()
    except:
        pass # Permission might be already granted

    # 2. Login
    try:
        phone_input = wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.grofers.customerapp:id/input_phone")))
        phone_input.send_keys("8415098273")
        driver.find_element(AppiumBy.ID, "com.grofers.customerapp:id/continue_button").click()
    except:
        pass # Already logged in

    # 3. Manual OTP
    input("Please enter OTP on device and press Enter here...")
    time.sleep(3)

    # 4. Change Location
    wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.grofers.customerapp:id/subtitle2"))).click()
    
    search_field = wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.grofers.customerapp:id/edittext")))
    search_field.clear()
    type_slowly(driver, search_field, "roach olympus")
    time.sleep(2)

    # Select first address result (Generic XPath that worked in logs)
    wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, "(//androidx.recyclerview.widget.RecyclerView//android.view.ViewGroup)[1]"))).click()
    
    # Confirm Location
    wait.until(EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "Confirm Location"))).click()
    time.sleep(3)

    # 5. Search Product
    wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.grofers.customerapp:id/vsearch_parent"))).click()
    
    product_input = wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.grofers.customerapp:id/edittext")))
    type_slowly(driver, product_input, "perfumes man")
    time.sleep(3)

    # Click Product Image
    wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.grofers.customerapp:id/image_view"))).click()
    time.sleep(2)

    # Capture Product Name
    titles = driver.find_elements(AppiumBy.ID, "com.grofers.customerapp:id/tv_title")
    # Logic to find actual name (longest string that isn't the delivery tag)
    product_name = max([t.text for t in titles if "FREE" not in t.text], key=len)
    print(f"Selected: {product_name}")

    # Add to Cart
    driver.find_element(AppiumBy.ID, "com.grofers.customerapp:id/stepper_container").click()
    
    # Go to Cart
    wait.until(EC.element_to_be_clickable((AppiumBy.ID, "com.grofers.customerapp:id/fl_lottie"))).click()
    time.sleep(4)

    # 6. Verify Product in Cart
    # Dynamic xpath to find the captured name in the cart
    chk_xpath = f"//*[contains(@text, \"{product_name}\") or contains(@content-desc, \"{product_name}\")]"
    wait.until(EC.presence_of_element_located((AppiumBy.XPATH, chk_xpath)))
    
    print("Test Passed: Product verified in cart.")

except Exception as e:
    print(f"Test Failed: {e}")
    driver.save_screenshot("error.png")

finally:
    driver.quit()