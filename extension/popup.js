const statusEl = document.getElementById('status');
const runBtn = document.getElementById('runBtn');
const extIdEl = document.getElementById('extId');

extIdEl.textContent = `扩展 ID: ${chrome.runtime.id}`;

async function refresh() {
  const st = await chrome.runtime.sendMessage({ type: 'GET_STATE' });
  statusEl.textContent = st?.message || '就绪';
  runBtn.disabled = st?.phase === 'running';
}

runBtn.addEventListener('click', async () => {
  runBtn.disabled = true;
  statusEl.textContent = '正在启动导出…';
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const resp = await chrome.runtime.sendMessage({ type: 'RUN_EXPORT', tabId: tab.id });
  if (!resp?.ok) {
    statusEl.textContent = resp?.error || '执行失败';
    runBtn.disabled = false;
  } else {
    await refresh();
  }
});

chrome.storage.onChanged.addListener(() => refresh());
refresh();
