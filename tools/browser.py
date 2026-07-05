from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from readability import Document # Need to install readability-lxml
from loguru import logger
from tools.registry import tool_registry
from core.types import ToolMetadata, CapabilityEnum, RiskLevel

class BrowserManager:
    """
    Singleton Manager to keep the browser instance alive across requests,
    saving massive overhead compared to launching per request.
    """
    _instance = None
    _playwright = None
    _browser = None
    _context = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(BrowserManager, cls).__new__(cls)
            cls._instance._started = False
        return cls._instance

    def start(self):
        if self._started:
            return
        logger.info("Initializing Singleton BrowserManager (Lazy Start)...")
        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.launch(headless=True)
        self._context = self._browser.new_context()
        self._started = True

    def stop(self):
        if self._context: self._context.close()
        if self._browser: self._browser.close()
        if self._playwright: self._playwright.stop()

    def fetch_article(self, url: str) -> str:
        """Fetches and smartly extracts main article text."""
        try:
            self.start()
            page = self._context.new_page()
            page.goto(url, timeout=30000)
            html = page.content()
            page.close()
            
            # Smart extraction using Readability
            doc = Document(html)
            soup = BeautifulSoup(doc.summary(), 'html.parser')
            text = soup.get_text(separator='\n', strip=True)
            return text
        except Exception as e:
            logger.error(f"Browser Fetch Error: {e}")
            return f"Error: {e}"

    def execute_actions(self, actions: list) -> str:
        """Executes a list of actions sequentially on the current page."""
        try:
            self.start()
            # Re-use existing page if we have one, else create new
            if not hasattr(self, '_active_page') or self._active_page is None or self._active_page.is_closed():
                self._active_page = self._context.new_page()
                
            page = self._active_page
            
            for action in actions:
                cmd = action.get("action")
                logger.info(f"Browser Action: {cmd} -> {action}")
                
                if cmd == "goto":
                    page.goto(action.get("url"), timeout=30000)
                elif cmd == "click":
                    page.click(action.get("selector"))
                elif cmd == "type":
                    page.fill(action.get("selector"), action.get("text"))
                elif cmd == "press":
                    page.press(action.get("selector", "body"), action.get("key"))
                elif cmd == "wait":
                    page.wait_for_timeout(action.get("time", 1000))
                elif cmd == "scroll":
                    direction = action.get("direction", "down")
                    if direction == "down":
                        page.mouse.wheel(0, 1000)
                    else:
                        page.mouse.wheel(0, -1000)
                        
            return "Actions executed successfully."
        except Exception as e:
            logger.error(f"Browser Actions Error: {e}")
            return f"Error executing browser actions: {e}"

browser_manager = BrowserManager()

def browser_fetch(url: str) -> str:
    return browser_manager.fetch_article(url)

def browser_execute_actions(actions: list) -> str:
    return browser_manager.execute_actions(actions)

# Register Metadata Tools
tool_registry.register_tool(
    ToolMetadata(
        name="browser_fetch",
        description="Smartly fetches and extracts main article text from a URL.",
        capability=CapabilityEnum.BROWSER,
        risk_level=RiskLevel.LOW,
        input_schema={"url": "string"}
    ),
    browser_fetch
)

tool_registry.register_tool(
    ToolMetadata(
        name="browser_execute_actions",
        description="Executes a sequence of browser automation actions (goto, click, type, press, wait, scroll).",
        capability=CapabilityEnum.BROWSER,
        risk_level=RiskLevel.MEDIUM,
        input_schema={"actions": "array of objects containing action and parameters"}
    ),
    browser_execute_actions
)
