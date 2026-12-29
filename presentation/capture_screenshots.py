"""Capture real site screenshots for the defense presentation."""

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT = Path(__file__).resolve().parent / "assets"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CHROME,
            headless=True,
            args=["--no-sandbox"],
        )
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=1,
        )
        page = context.new_page()

        def shot(filename, path, full_page=False):
            response = page.goto(BASE + path, wait_until="networkidle")
            page.wait_for_timeout(300)
            assert response is not None and response.status == 200, (
                f"{path}: HTTP {response.status if response else 'None'}"
            )
            page.screenshot(path=str(OUT / filename), full_page=full_page)
            print("saved", filename, response.status)

        shot("home.png", "/")
        shot("about.png", "/about/")
        shot("services.png", "/services/")
        shot("service_detail.png", "/services/general-blood-test/")
        shot("contacts.png", "/contacts/")
        shot("login.png", "/accounts/login/")

        # Patient cabinet
        page.goto(BASE + "/accounts/login/", wait_until="networkidle")
        page.fill("#id_username", "patient@example.com")
        page.fill("#id_password", "Demo12345!")
        page.click('button[type="submit"]')
        page.wait_for_load_state("networkidle")
        shot("profile.png", "/accounts/")
        shot("booking.png", "/appointments/new/")
        shot("appointments.png", "/appointments/")
        shot("results.png", "/appointments/results/")

        # Django admin
        page.goto(BASE + "/admin/login/", wait_until="networkidle")
        page.fill("#id_username", "admin@example.com")
        page.fill("#id_password", "Admin12345!")
        page.click('input[type="submit"]')
        page.wait_for_load_state("networkidle")
        shot("admin.png", "/admin/")
        shot("admin_services.png", "/admin/services/service/")
        shot("admin_settings.png", "/admin/core/sitesettings/1/change/")

        browser.close()


if __name__ == "__main__":
    main()
