#lib
from typing import List

#crawl4ai
from crawl4ai import BrowserConfig as Crawl4AIBrowserConfig

RECOMMENDED_BROWSER_ARGS: List[str] = [
    "--disable-gpu", "--no-sandbox", "--disable-dev-shm-usage",
    "--no-zygote", "--disable-setuid-sandbox", "--disable-accelerated-2d-canvas",
    "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
    "--disable-background-timer-throttling", "--disable-client-side-phishing-detection",
    "--disable-component-update", "--disable-default-apps", "--disable-domain-reliability",
    "--disable-features=AudioServiceOutOfProcess", "--disable-hang-monitor",
    "--disable-ipc-flooding-protection", "--disable-popup-blocking", "--disable-prompt-on-repost",
    "--disable-renderer-backgrounding", "--disable-sync", "--force-color-profile=srgb",
    "--metrics-recording-only", "--mute-audio", "--no-pings", "--use-gl=swiftshader",
    "--window-size=1280,1696"
]

class BrowserConfig():
    @staticmethod
    def create() -> Crawl4AIBrowserConfig:
        return Crawl4AIBrowserConfig(
            browser_type="chromium",
            headless=True,
            browser_mode="dedicated",
            use_managed_browser=False,
            cdp_url=None,
            use_persistent_context=False,
            user_data_dir=None,
            chrome_channel="chromium",
            channel="chromium",
            proxy=None,
            proxy_config=None,
            viewport_width=1080,
            viewport_height=600,
            viewport=None,
            accept_downloads=False,
            downloads_path=None,
            storage_state=None,
            ignore_https_errors=True,
            java_script_enabled=True,
            sleep_on_close=False,
            verbose=True,
            cookies=None,
            headers=None,
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/116.0.0.0 Safari/537.36",
            user_agent_mode="",
            user_agent_generator_config={},
            text_mode=True,
            light_mode=False,
            extra_args=RECOMMENDED_BROWSER_ARGS,
            debugging_port=9222,
            host="localhost",
        )
    
    