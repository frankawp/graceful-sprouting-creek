// Content Script - Injected into web pages

// Listen for messages from background script
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === 'GET_SELECTION') {
    const selection = window.getSelection();
    const text = selection?.toString().trim() || '';
    sendResponse({ text });
  }
  return true;
});

// Detect SQL editors on page
function detectSQLEditors(): HTMLElement[] {
  const editors: HTMLElement[] = [];

  // CodeMirror
  document.querySelectorAll('.CodeMirror').forEach((el) => {
    editors.push(el as HTMLElement);
  });

  // Ace Editor
  document.querySelectorAll('.ace_editor').forEach((el) => {
    editors.push(el as HTMLElement);
  });

  // Monaco Editor
  document.querySelectorAll('.monaco-editor').forEach((el) => {
    editors.push(el as HTMLElement);
  });

  // Generic textarea with SQL
  document.querySelectorAll('textarea').forEach((el) => {
    const value = el.value.toLowerCase();
    if (value.includes('select') || value.includes('from') || value.includes('where')) {
      editors.push(el);
    }
  });

  return editors;
}

// Add floating action button near SQL editors
function addFloatingButton(editor: HTMLElement) {
  // Check if button already exists
  if (editor.querySelector('.sql-copilot-btn')) return;

  const btn = document.createElement('button');
  btn.className = 'sql-copilot-btn';
  btn.innerHTML = '🤖';
  btn.title = 'SQL Copilot';
  btn.style.cssText = `
    position: absolute;
    top: 8px;
    right: 8px;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: none;
    background: #6366f1;
    color: white;
    cursor: pointer;
    font-size: 16px;
    z-index: 9999;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    transition: transform 0.2s;
  `;

  btn.addEventListener('mouseenter', () => {
    btn.style.transform = 'scale(1.1)';
  });

  btn.addEventListener('mouseleave', () => {
    btn.style.transform = 'scale(1)';
  });

  btn.addEventListener('click', () => {
    // Get SQL content from editor
    let sql = '';

    if (editor.classList.contains('CodeMirror')) {
      const cm = (editor as any).CodeMirror;
      sql = cm?.getValue() || '';
    } else if (editor.classList.contains('ace_editor')) {
      const ace = (window as any).ace;
      const aceEditor = ace?.edit(editor);
      sql = aceEditor?.getValue() || '';
    } else if (editor instanceof HTMLTextAreaElement) {
      sql = editor.value;
    }

    if (sql) {
      chrome.runtime.sendMessage({
        type: 'EXPLAIN_SQL',
        sql: sql,
      });
    }
  });

  // Make editor position relative if needed
  const position = window.getComputedStyle(editor).position;
  if (position === 'static') {
    editor.style.position = 'relative';
  }

  editor.appendChild(btn);
}

// Initialize
function init() {
  // Initial detection
  const editors = detectSQLEditors();
  editors.forEach(addFloatingButton);

  // Watch for dynamically added editors
  const observer = new MutationObserver(() => {
    const newEditors = detectSQLEditors();
    newEditors.forEach(addFloatingButton);
  });

  observer.observe(document.body, {
    childList: true,
    subtree: true,
  });
}

// Run when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}

console.log('SQL Copilot content script loaded');
