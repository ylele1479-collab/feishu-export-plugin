import { GraphicCapture } from './capture.js';

const HOST = 'com.feishu.complete_copy';
let connection = null;
let running = false;
let state = { phase: 'idle', message: '打开可阅读的飞书文档，点击保存。' };
const pending = new Map();
let serial = 0;

async function update(patch) {
  state = { ...state, ...patch };
  await chrome.storage.local.set({ state });
}

function connect() {
  connection = chrome.runtime.connectNative(HOST);
  connection.onMessage.addListener((m) => {
    if (m.event === 'progress') {
      update({ phase: 'running', message: m.stage });
      return;
    }
    const req = pending.get(m.id);
    if (!req) return;
    clearTimeout(req.timer);
    pending.delete(m.id);
    if (m.ok) req.resolve(m.data);
    else {
      const e = new Error(m.error || '本地程序返回错误。');
      e.destination_url = m.destination_url;
      e.report_path = m.report_path;
      req.reject(e);
    }
  });

  connection.onDisconnect.addListener(() => {
    const error = chrome.runtime.lastError?.message;
    connection = null;
    for (const p of pending.values()) {
      clearTimeout(p.timer);
      let help = '请检查本地配套程序是否正常。';
      if (error?.includes('host not found')) help = '未找到本地配套程序注册项，请确认 NativeMessagingHosts 已登记。';
      if (error?.includes('forbidden')) help = `当前扩展 ID (${chrome.runtime.id}) 未加入 host/com.feishu.complete_copy.json 的 allowed_origins。`;
      p.reject(new Error(error ? `配套程序连接失败：${error}。${help}` : '本地配套程序连接中断。'));
    }
    pending.clear();
  });
}

function request(op, args = {}, timeout = 600000) {
  if (!connection) connect();
  const id = ++serial;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      pending.delete(id);
      reject(new Error('本地程序超时，请查看检查报告。'));
    }, timeout);
    pending.set(id, { resolve, reject, timer });
    try {
      connection.postMessage({ id, op, args });
    } catch (e) {
      clearTimeout(timer);
      pending.delete(id);
      reject(e);
    }
  });
}

export function sourceURL(raw) {
  const u = new URL(raw);
  if (
    u.protocol !== 'https:' ||
    !/(^|\.)(feishu\.cn|larksuite\.com|larkoffice\.com)$/.test(u.hostname) ||
    u.username ||
    u.password ||
    (u.port && u.port !== '443') ||
    !/^\/(wiki|docx|docs)\/[A-Za-z0-9]+\/?$/.test(u.pathname)
  ) {
    throw new Error('请先打开你有阅读权限的飞书文档。');
  }
  u.search = '';
  u.hash = '';
  return u.href;
}

async function readPage(tabId) {
  try {
    const injected = await chrome.scripting.executeScript({
      target: { tabId },
      func: () => ({
        title: document.title || '',
        text: document.body?.innerText || '',
      }),
    });
    return injected?.[0]?.result || { title: '', text: '' };
  } catch {
    return { title: '', text: '' };
  }
}

async function run(tabId) {
  if (running) throw new Error('已有保存任务正在运行。');
  running = true;
  let capture = null;
  try {
    const tab = await chrome.tabs.get(tabId);
    const url = sourceURL(tab.url);
    await update({ phase: 'running', message: '读取页面内容…', result: null });
    const page = await readPage(tabId);
    await update({ message: '连接配套程序…' });
    const hello = await request('ping', {}, 15000);
    if (hello.version !== '0.17.0' || !hello.cli_available) {
      throw new Error('配套程序版本不匹配或 lark-cli 未就绪。');
    }
    const plan = await request('prepare', {
      url,
      title: page.title,
      content: page.text,
    });
    if (plan.graphics?.length) {
      capture = new GraphicCapture(url, plan.anchors || []);
      await capture.open();
      for (const g of plan.graphics) {
        await update({ message: `保存图形 ${g.index}/${plan.graphics.length}…` });
        const graphic = await capture.capture(g);
        await request('graphic', { job: plan.job, graphic });
      }
      await capture.close();
      capture = null;
    }
    const result = await request('finish', { job: plan.job });
    if (plan.destination_url && !result.destination_url) {
      result.destination_url = plan.destination_url;
      result.message = (result.message || '已保存。') + ' ' + plan.destination_url;
    }
    await update({
      phase: result.passed ? 'complete' : 'warning',
      message: result.passed ? (result.message || '已保存到我的文档库。') : (result.message || '已完成处理，请查看结果。'),
      result
    });
    chrome.action.setBadgeText({ text: result.passed ? '✓' : '!' });
    chrome.action.setBadgeBackgroundColor({ color: result.passed ? '#17745b' : '#a95513' });
    return result;
  } catch (err) {
    if (capture) await capture.close();
    await update({ phase: 'error', message: err.message || String(err) });
    chrome.action.setBadgeText({ text: '!' });
    chrome.action.setBadgeBackgroundColor({ color: '#b42318' });
    throw err;
  } finally {
    running = false;
  }
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg?.type === 'RUN_EXPORT') {
    run(msg.tabId)
      .then((res) => sendResponse({ ok: true, res }))
      .catch((err) => sendResponse({ ok: false, error: err.message }));
    return true;
  }
  if (msg?.type === 'GET_STATE') {
    chrome.storage.local.get('state').then((d) => sendResponse(d.state || state));
    return true;
  }
});
