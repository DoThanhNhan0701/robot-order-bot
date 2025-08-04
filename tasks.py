from robocorp.tasks import task
from robocorp import browser
from RPA.PDF import PDF
from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.Archive import Archive

import os


@task
def order_robots_from_robot_spare_bin():
    page = browser.page()

    open_robot_order_website()
    close_annoying_modal()
    orders = get_orders()
    for row in orders:
        fill_the_form(row)
        preview_robot()
        if not submit_order():
            continue
            
        # Receipt order
        pdf_path = store_receipt_as_pdf(row["Order number"])
        screenshot_path = screenshot_robot(row["Order number"])
        embed_screenshot_to_receipt(screenshot_path, pdf_path)
        page.click("button:text('Order another robot')")
        page.click("button:has-text('Yep')")
    archive_receipts()

def open_robot_order_website():
    browser.configure(
        slowmo=100,
        headless=False,
    )
    page = browser.goto("https://robotsparebinindustries.com/#/robot-order")
    return page

def close_annoying_modal():
    page = browser.page()
    page.click("button:has-text('OK')")
    
def get_orders():
    http = HTTP()
    table = Tables()

    http.download(
        url="https://robotsparebinindustries.com/orders.csv",
        target_file="orders.csv",
        overwrite=True
    )

    orders = table.read_table_from_csv("orders.csv")
    return orders

def fill_the_form(row):
    page = browser.page()
    page.select_option("#head", str(row["Head"]))
    page.click(f'input[name="body"][value="{row["Body"]}"]')
    page.fill('input[placeholder="Enter the part number for the legs"]', str(row["Legs"]))
    page.fill('#address', str(row["Address"]))

def preview_robot():
    page = browser.page()
    page.click("text=Preview")

def submit_order() -> bool:
    page = browser.page()
    
    for attempt in range(3): 
        page.click("button:text('Order')")  
        page.wait_for_timeout(1000)  

        if page.locator(".alert-danger").is_visible():
            print(f"Error when send order, Error is {attempt + 1}")
            continue
        else:
            print("Send order success")
            return True 

    print("Send order failed")
    return False 

def store_receipt_as_pdf(order_number):
    pdf = PDF()
    page = browser.page()

    receipt_html = page.inner_html("#receipt")

    output_dir = "output/receipts"
    os.makedirs(output_dir, exist_ok=True)

    pdf_path = f"{output_dir}/order_{order_number}.pdf"
    pdf.html_to_pdf(receipt_html, pdf_path)

    return pdf_path

def screenshot_robot(order_number):
    page = browser.page()

    output_dir = "output/screenshots"
    os.makedirs(output_dir, exist_ok=True)

    screenshot_path = f"{output_dir}/robot_{order_number}.png"

    robot_element = page.locator("#robot-preview") 
    robot_element.screenshot(path=screenshot_path)

    return screenshot_path

def embed_screenshot_to_receipt(screenshot: str, pdf_file: str):
    pdf = PDF()
    
    pdf.add_files_to_pdf(
        files=[screenshot],
        target_document=pdf_file,
        append=True 
    )

def archive_receipts():
    archive = Archive()

    receipts_dir = "output/receipts"
    zip_path = "output/receipts.zip"

    if not os.path.exists(receipts_dir):
        print("⚠️ receipts directory not found!")
        return

    archive.archive_folder_with_zip(
        folder=receipts_dir,
        archive_name=zip_path
    )

    print(f"✅ ZIP file created at: {zip_path}")