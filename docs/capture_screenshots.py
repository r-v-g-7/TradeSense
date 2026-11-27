"""
Capture real live screenshots of TradeSense running on Apache Tomcat 11
at http://localhost:8080/tradesense using Playwright Chromium at 1366x768
(desktop) and 390x844 (mobile responsive composite).
"""
import os
import time
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080/tradesense"
OUT = os.path.join("docs", "screenshots")
os.makedirs(OUT, exist_ok=True)


def save_shot(page, name, full_page=False):
    path = os.path.join(OUT, name)
    page.screenshot(path=path, full_page=full_page)
    print(f"Captured {path}")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1366, "height": 768}, device_scale_factor=1.5)
        page = ctx.new_page()

        # 1. Login page
        page.goto(f"{BASE}/login", wait_until="load")
        save_shot(page, "fig10_01_login.png")

        # 2. Registration page
        page.goto(f"{BASE}/register", wait_until="load")
        save_shot(page, "fig10_02_register.png")

        # Login as demo trader
        page.goto(f"{BASE}/login", wait_until="load")
        page.fill('input[name="username"]', "demo")
        page.fill('input[name="password"]', "demo123")
        page.click('button[type="submit"]')
        page.wait_for_url("**/dashboard", timeout=10000)
        time.sleep(2.5)  # let SSE populate movers and live ticks

        # Seed diversified demo portfolio if demo has < 3 holdings
        page.goto(f"{BASE}/portfolio", wait_until="load")
        if page.locator("table.table tbody tr").count() < 3:
            for sym, qty in [("TCS", "15"), ("HDFCBANK", "35"), ("RELIANCE", "20"), ("SUNPHARMA", "25")]:
                page.goto(f"{BASE}/trade?symbol={sym}", wait_until="load")
                page.fill('input[name="qty"]', qty)
                page.click('button[type="submit"]')
                page.wait_for_load_state("load")
            time.sleep(2.5)
            page.goto(f"{BASE}/trade?symbol=SUNPHARMA&side=SELL", wait_until="load")
            page.fill('input[name="qty"]', "10")
            page.click('button[type="submit"]')
            page.wait_for_load_state("load")
            page.goto(f"{BASE}/trade?symbol=MARUTI", wait_until="load")
            page.select_option('#type', 'LIMIT')
            page.fill('input[name="qty"]', "2")
            page.fill('input[name="limitPrice"]', "9500.00")
            page.click('button[type="submit"]')
            page.wait_for_load_state("load")
            page.goto(f"{BASE}/watchlist", wait_until="load")
            page.select_option('form[action$="/alerts"] select[name="symbol"]', 'TCS')
            page.fill('form[action$="/alerts"] input[name="threshold"]', '4500.00')
            page.click('form[action$="/alerts"] button[type="submit"]')
            page.wait_for_load_state("load")
            time.sleep(2.5)

        # 3. Dashboard
        page.goto(f"{BASE}/dashboard", wait_until="load")
        time.sleep(2.2)
        save_shot(page, "fig10_03_dashboard.png")

        # 4. Market Screener (All)
        page.goto(f"{BASE}/market", wait_until="load")
        time.sleep(1.5)
        save_shot(page, "fig10_04_market.png")

        # 5. Market Screener (IT Sector filtered)
        page.click('#sector-chips button[data-sector="IT"]')
        time.sleep(0.5)
        save_shot(page, "fig10_05_market_filtered.png")

        # 6. Stock Detail - Candlestick Chart (TCS, 6M with SMA + Bollinger)
        page.goto(f"{BASE}/stock/TCS", wait_until="load")
        time.sleep(1.5)
        page.click('#tf-group button[data-tf="1w"]')
        time.sleep(1.0)
        page.click('#ind-group button[data-ind="bb"]')
        time.sleep(0.8)
        save_shot(page, "fig10_06_stock_chart.png")

        # 7. Stock Detail - Technical Analysis panel (scroll to TA section)
        page.evaluate("window.scrollTo(0, 560)")
        time.sleep(0.5)
        save_shot(page, "fig10_07_stock_ta.png")

        # 8. Order Ticket (Trade page)
        page.goto(f"{BASE}/trade?symbol=INFY", wait_until="load")
        time.sleep(1.8)
        page.select_option('#type', 'LIMIT')
        page.fill('input[name="qty"]', "15")
        page.fill('input[name="limitPrice"]', "1580.00")
        time.sleep(0.4)
        save_shot(page, "fig10_08_trade.png")

        # 9. Orders page
        page.goto(f"{BASE}/orders", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_09_orders.png")

        # 10. Trade History page
        page.goto(f"{BASE}/trades", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_10_trades.png")

        # 11. Portfolio Analytics (full page cropped cleanly or viewport + equity curve)
        page.goto(f"{BASE}/portfolio", wait_until="load")
        time.sleep(1.5)
        save_shot(page, "fig10_11_portfolio.png", full_page=True)

        # 12. Watchlist & Alerts
        page.goto(f"{BASE}/watchlist", wait_until="load")
        time.sleep(1.8)
        save_shot(page, "fig10_12_watchlist.png")

        # 13. Notification Center
        page.goto(f"{BASE}/notifications", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_13_notifications.png")

        # Mobile 390px screenshots while logged in as demo
        mctx = browser.new_context(viewport={"width": 390, "height": 780}, device_scale_factor=2)
        mp = mctx.new_page()
        mp.goto(f"{BASE}/login", wait_until="load")
        mp.fill('input[name="username"]', "demo")
        mp.fill('input[name="password"]', "demo123")
        mp.click('button[type="submit"]')
        mp.wait_for_url("**/dashboard", timeout=10000)
        time.sleep(2.0)
        mp.screenshot(path=os.path.join(OUT, "mob_dashboard.png"))
        mp.goto(f"{BASE}/market", wait_until="load")
        time.sleep(1.2)
        mp.screenshot(path=os.path.join(OUT, "mob_market.png"))
        mp.goto(f"{BASE}/portfolio", wait_until="load")
        time.sleep(1.2)
        mp.screenshot(path=os.path.join(OUT, "mob_portfolio.png"))
        mctx.close()

        # Compose 3-up mobile figure like SmartPark Figure 10.17
        m1 = Image.open(os.path.join(OUT, "mob_dashboard.png"))
        m2 = Image.open(os.path.join(OUT, "mob_market.png"))
        m3 = Image.open(os.path.join(OUT, "mob_portfolio.png"))
        w, h = m1.size
        gap = 40
        cap_h = 56
        comp = Image.new("RGB", (w * 3 + gap * 2, h + cap_h), (255, 255, 255))
        draw = ImageDraw.Draw(comp)
        labels = ["(a) Trading Cockpit", "(b) Market Screener", "(c) Portfolio Analytics"]
        for i, (im, lbl) in enumerate(zip([m1, m2, m3], labels)):
            x = i * (w + gap)
            comp.paste(im, (x, 0))
            draw.rectangle([x, 0, x + w - 1, h - 1], outline=(190, 195, 205), width=2)
            try:
                font = ImageFont.truetype("timesbd.ttf", 28)
            except Exception:
                font = ImageFont.load_default()
            bbox = draw.textbbox((0, 0), lbl, font=font)
            tw = bbox[2] - bbox[0]
            draw.text((x + (w - tw) // 2, h + 14), lbl, fill=(0, 0, 0), font=font)
        comp.save(os.path.join(OUT, "fig10_16_mobile_responsive.png"))
        print("Captured fig10_16_mobile_responsive.png")

        # Sign out demo, login as admin
        page.goto(f"{BASE}/dashboard", wait_until="load")
        page.click('form[action$="/logout"] button[type="submit"]')
        page.wait_for_url("**/login", timeout=10000)
        page.fill('input[name="username"]', "admin")
        page.fill('input[name="password"]', "admin123")
        page.click('button[type="submit"]')
        page.wait_for_url("**/dashboard", timeout=10000)

        # 14. Admin Console
        page.goto(f"{BASE}/admin", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_14_admin.png")

        # 15. Trader Leaderboard
        page.goto(f"{BASE}/admin/leaderboard", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_15_leaderboard.png")

        browser.close()
    print("ALL_SCREENSHOTS_DONE")


if __name__ == "__main__":
    main()
