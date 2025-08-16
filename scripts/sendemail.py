import requests
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time


URLS = [
    "http://mctw.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mcdc.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mt21.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mcr9.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mzpe.nbrest.com:8081/doc/page/login.asp",
	"http://mscq.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mcpk.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mcr3.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mics.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mscp.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mtmk.nbrest.com:60300/cgi-bin/login.cgi",
	"http://mccw.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mcwg.nbrest.com:8081/cgi-bin/login.cgi",
	"http://msct.nbrest.com:2281/cgi-bin/login.cgi",
	"http://mclp.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mesr.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mtr3.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mlnr.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mcev.nbrest.com:50101/cgi-bin/login.cgi",
	"http://memp.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mmbk.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mmka.nbrest.com:8002/cgi-bin/login.cgi",
	"http://mcwv.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mmbp.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mpmn.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mcbn.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mmgb.nbrest.com:8081/cgi-bin/login.cgi",
	"http://mcr2.nbrest.com:50101/cgi-bin/login.cgi",
	"http://mccb.nbrest.com:8081/doc/page/login.asp",
	"http://mcri.nbrest.com:50101/doc/page/login.asp",
	"http://mobk.nbrest.com:50101/cgi-bin/login.cgi"
]


SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USERNAME = "pativat719@gmail.com"        
SMTP_PASSWORD = "ywzwttogttkvmwkc"       
EMAIL_SENDER = SMTP_USERNAME
EMAIL_RECEIVERS = ["pativat.k@kkumail.com"]    
EMAIL_SUBJECT = f"NVR URL Report - {datetime.now().strftime('%d/%m/%Y')}"


def check_url_status(url):
    if "mzpe.nbrest.com" in url:
        return check_mzpe_login(url)

    session = requests.Session()
    login_url = url.replace("login.cgi", "login_chk.cgi")
    check_url = url.replace("login.cgi", "main_manage.cgi")

    login_data = {
        "org_id": "aieatlab",
        "org_pw": "5z*4qHkL",
        "me": ""
    }

    try:
        session.post(login_url, data=login_data, timeout=5)
        response = session.get(check_url, timeout=5)
        if response.status_code == 500:
            return "Error (500)"
        return response.status_code
    except requests.exceptions.RequestException:
        return "Error"


def check_mzpe_login(url):
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")

    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    try:
        driver.get(url)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "username"))
        )
        driver.execute_script("document.querySelectorAll('div[style*=opacity]').forEach(el => el.style.display = 'none');")

        driver.find_element(By.ID, "username").send_keys("aieatlab")
        driver.find_element(By.ID, "password").send_keys("pass1234")

        login_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.TAG_NAME, "button"))
        )
        driver.execute_script("arguments[0].click();", login_button)

        time.sleep(3)

        if "Invalid username or password" in driver.page_source:
            return "Login Failed"
        return "Login Successful"

    except Exception as e:
        return f"Selenium Error: {e}"

    finally:
        driver.quit()


def send_email(success_urls, error_urls):
    total_success = len(success_urls)
    total_errors = len(error_urls)
    total_urls = total_success + total_errors

    status_report = f"🔎 URL Status Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    status_report += f"📊 Total Checked: {total_urls}\n✅ Success: {total_success}\n❌ Errors: {total_errors}\n\n"

    if success_urls:
        status_report += "✅ URLs OK:\n" + "\n".join(success_urls) + "\n\n"

    if error_urls:
        status_report += "❌ URLs Error:\n" + "\n".join(error_urls) + "\n\n"

    msg = MIMEMultipart()
    msg["From"] = f"NVR Monitor <{EMAIL_SENDER}>"
    msg["To"] = ", ".join(EMAIL_RECEIVERS)
    msg["Subject"] = EMAIL_SUBJECT
    msg.attach(MIMEText(status_report, "plain"))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVERS, msg.as_string())
        server.quit()
        print("✅ Gmail: Email sent successfully!")
    except Exception as e:
        print(f"❌ Gmail: Failed to send email: {e}")


def main():
    print(f"\n🔍 Checking URLs at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    statuses = {url: check_url_status(url) for url in URLS}
    success_urls = [f"{url} - {status}" for url, status in statuses.items() if status == 200 or status == "Login Successful"]
    error_urls = [f"{url} - {status}" for url, status in statuses.items() if status != 200 and status != "Login Successful"]

    print(f"✅ {len(success_urls)} Success | ❌ {len(error_urls)} Errors")

    if error_urls:
        send_email(success_urls, error_urls)

if __name__ == "__main__":
    main()
