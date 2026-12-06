export class GraphicCapture {
  constructor(url, anchors = []) {
    this.url = url;
    this.anchors = anchors;
    this.tabId = null;
  }

  async open() {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    this.tabId = tab?.id ?? null;
  }

  async capture(graphic) {
    if (!this.tabId) return { index: graphic.index, skipped: true };
    try {
      const dataUrl = await chrome.tabs.captureVisibleTab(null, { format: 'png' });
      const base64 = dataUrl.split(',')[1] || '';
      return { index: graphic.index, mime: 'image/png', base64 };
    } catch {
      return { index: graphic.index, skipped: true };
    }
  }

  async close() {
    this.tabId = null;
  }
}
