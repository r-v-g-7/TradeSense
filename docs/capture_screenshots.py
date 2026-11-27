"""
Clean benchmark IDEA orders on demo account, place realistic diversified NSE
orders & active price alerts, and capture 17 crisp 1366x768 + mobile screenshots
matching the exact 17-figure layout of Chapter 10.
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

        # Login as demo trader
        page.goto(f"{BASE}/login", wait_until="load")
        save_shot(page, "fig10_01_login.png")

        page.goto(f"{BASE}/register", wait_until="load")
        save_shot(page, "fig10_02_register.png")

        page.goto(f"{BASE}/login", wait_until="load")
        page.fill('input[name="username"]', "demo")
        page.fill('input[name="password"]', "demo123")
        page.click('button[type="submit"]')
        page.wait_for_url("**/dashboard", timeout=10000)

        # Cancel any leftover benchmark IDEA open orders so Order Book is crisp & realistic
        page.goto(f"{BASE}/orders", wait_until="load")
        for _ in range(60):
            idea_cancel = page.locator("tr:has-text('IDEA') form[action$='/orders/cancel'] button")
            if idea_cancel.count() == 0:
                break
            idea_cancel.first.click()
            page.wait_for_load_state("load")

        # Ensure diverse holdings + trades + resting conditional orders + active price alerts
        page.goto(f"{BASE}/portfolio", wait_until="load")
        holdings_rows = page.locator("table.table tbody tr").count()
        if holdings_rows < 5:
            for sym, qty in [("TCS", "12"), ("HDFCBANK", "30"), ("RELIANCE", "18"), ("SUNPHARMA", "20"), ("INFY", "25")]:
                page.goto(f"{BASE}/trade?symbol={sym}", wait_until="load")
                page.fill('#qty', qty)
                page.click('#order-form button[type="submit"]')
                page.wait_for_load_state("load")
            time.sleep(2.5)
            # Partial sell to populate realized P&L + closed-trade win rate
            page.goto(f"{BASE}/trade?symbol=SUNPHARMA&side=SELL", wait_until="load")
            page.fill('#qty', "10")
            page.click('#order-form button[type="submit"]')
            page.wait_for_load_state("load")
            time.sleep(2.5)

        # Ensure 3 realistic diverse resting orders in Open Orders (LIMIT, STOP_LIMIT, TRAILING_STOP)
        page.goto(f"{BASE}/orders", wait_until="load")
        open_btns = page.locator("form[action$='/orders/cancel'] button").count()
        if open_btns < 3:
            # 1. LIMIT BUY MARUTI
            page.goto(f"{BASE}/trade?symbol=MARUTI", wait_until="load")
            page.select_option("#type", "LIMIT")
            page.fill('#qty', "2")
            page.fill('#limitPrice', "10500.00")
            page.select_option('select[name="tif"]', "GTC")
            page.click('#order-form button[type="submit"]')
            page.wait_for_load_state("load")
            # 2. LIMIT BUY INFY
            page.goto(f"{BASE}/trade?symbol=INFY", wait_until="load")
            page.select_option("#type", "LIMIT")
            page.fill('#qty', "15")
            page.fill('#limitPrice', "1420.00")
            page.click('#order-form button[type="submit"]')
            page.wait_for_load_state("load")
            # 3. TRAILING_STOP SELL TCS
            page.goto(f"{BASE}/trade?symbol=TCS&side=SELL", wait_until="load")
            page.select_option("#type", "TRAILING_STOP")
            page.fill('#qty', "5")
            page.fill('#trailPercent', "3.5")
            page.select_option('select[name="tif"]', "GTC")
            page.click('#order-form button[type="submit"]')
            page.wait_for_load_state("load")
            time.sleep(2.0)

        # Ensure 2 active server-side price alerts
        page.goto(f"{BASE}/watchlist", wait_until="load")
        if page.locator("form[action$='/alerts/cancel'] button").count() < 2:
            for sym, direction, thresh in [("TCS", "ABOVE", "4250.00"), ("RELIANCE", "BELOW", "1200.00")]:
                page.goto(f"{BASE}/watchlist", wait_until="load")
                page.select_option('form[action$="/alerts"] select[name="symbol"]', sym)
                page.select_option('form[action$="/alerts"] select[name="direction"]', direction)
                page.fill('form[action$="/alerts"] input[name="threshold"]', thresh)
                page.click('form[action$="/alerts"] button[type="submit"]')
                page.wait_for_load_state("load")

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

        # 6. Stock Chart (TCS)
        page.goto(f"{BASE}/stock/TCS", wait_until="load")
        time.sleep(1.5)
        page.click('#tf-group button[data-tf="1w"]')
        time.sleep(0.9)
        page.click('#ind-group button[data-ind="bb"]')
        time.sleep(0.7)
        save_shot(page, "fig10_06_stock_chart.png")

        # 7. Stock TA Panel
        page.evaluate("window.scrollTo(0, 560)")
        time.sleep(0.5)
        save_shot(page, "fig10_07_stock_ta.png")

        # 8. Order Ticket
        page.goto(f"{BASE}/trade?symbol=INFY", wait_until="load")
        time.sleep(1.6)
        page.select_option("#type", "LIMIT")
        page.fill('input[name="qty"]', "15")
        page.fill('input[name="limitPrice"]', "1580.00")
        time.sleep(0.4)
        save_shot(page, "fig10_08_trade.png")

        # 9. Orders page
        page.goto(f"{BASE}/orders", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_09_orders.png")

        # 10. Trade History
        page.goto(f"{BASE}/trades", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_10_trades.png")

        # 11. Portfolio Analytics (Top: KPIs, Open Holdings & Risk Metrics)
        page.goto(f"{BASE}/portfolio", wait_until="load")
        time.sleep(1.5)
        save_shot(page, "fig10_11_portfolio.png")

        # 12. Portfolio Analytics (Bottom: Sector Allocation & Interactive Equity Curve)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(0.7)
        save_shot(page, "fig10_12_portfolio_equity.png")

        # 13. Watchlist & Alerts
        page.goto(f"{BASE}/watchlist", wait_until="load")
        time.sleep(1.6)
        save_shot(page, "fig10_13_watchlist.png")

        # 14. Notification Center
        page.goto(f"{BASE}/notifications", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_14_notifications.png")

        # Mobile 3-up composite (Fig 10.17)
        mctx = browser.new_context(viewport={"width": 390, "height": 780}, device_scale_factor=2)
        mp = mctx.new_page()
        mp.goto(f"{BASE}/login", wait_until="load")
        mp.fill('input[name="username"]', "demo")
        mp.fill('input[name="password"]', "demo123")
        mp.click('button[type="submit"]')
        mp.wait_for_url("**/dashboard", timeout=10000)
        time.sleep(1.8)
        mp.screenshot(path=os.path.join(OUT, "mob_dashboard.png"))
        mp.goto(f"{BASE}/market", wait_until="load")
        time.sleep(1.0)
        mp.screenshot(path=os.path.join(OUT, "mob_market.png"))
        mp.goto(f"{BASE}/portfolio", wait_until="load")
        time.sleep(1.0)
        mp.screenshot(path=os.path.join(OUT, "mob_portfolio.png"))
        mctx.close()

        m1 = Image.open(os.path.join(OUT, "mob_dashboard.png"))
        m2 = Image.open(os.path.join(OUT, "mob_market.png"))
        m3 = Image.open(os.path.join(OUT, "mob_portfolio.png"))
        w, h = m1.size
        gap, cap_h = 40, 56
        comp = Image.new("RGB", (w * 3 + gap * 2, h + cap_h), (255, 255, 255))
        draw = ImageDraw.Draw(comp)
        for i, (im, lbl) in enumerate(zip([m1, m2, m3], ["(a) Trading Cockpit", "(b) Market Screener", "(c) Portfolio Analytics"])):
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
        comp.save(os.path.join(OUT, "fig10_17_mobile_responsive.png"))
        print("Captured fig10_17_mobile_responsive.png")

        # Admin screenshots (Fig 10.15 & Fig 10.16)
        page.goto(f"{BASE}/dashboard", wait_until="load")
        page.click('form[action$="/logout"] button[type="submit"]')
        page.wait_for_url("**/login", timeout=10000)
        page.fill('input[name="username"]', "admin")
        page.fill('input[name="password"]', "admin123")
        page.click('button[type="submit"]')
        page.wait_for_url("**/dashboard", timeout=10000)

        page.goto(f"{BASE}/admin", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_15_admin.png")

        page.goto(f"{BASE}/admin/leaderboard", wait_until="load")
        time.sleep(0.8)
        save_shot(page, "fig10_16_leaderboard.png")

        browser.close()
    print("ALL_17_SCREENSHOTS_DONE")


if __name__ == "__main__":
    main()
