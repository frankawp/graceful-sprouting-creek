// Background Service Worker

// Open side panel when extension icon is clicked
chrome.action.onClicked.addListener((tab) => {
  if (tab.id) {
    chrome.sidePanel.open({ tabId: tab.id });
  }
});

// Create context menu items
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: 'explain-sql',
    title: '解释SQL',
    contexts: ['selection'],
  });

  chrome.contextMenus.create({
    id: 'find-tables',
    title: '查找相关表',
    contexts: ['selection'],
  });
});

// Handle context menu clicks
chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (!tab?.id) return;

  const selectedText = info.selectionText || '';

  if (info.menuItemId === 'explain-sql') {
    // Send message to side panel to explain SQL
    chrome.runtime.sendMessage({
      type: 'EXPLAIN_SQL',
      sql: selectedText,
    });
    chrome.sidePanel.open({ tabId: tab.id });
  } else if (info.menuItemId === 'find-tables') {
    // Send message to side panel to find tables
    chrome.runtime.sendMessage({
      type: 'FIND_TABLES',
      query: selectedText,
    });
    chrome.sidePanel.open({ tabId: tab.id });
  }
});

// Handle keyboard shortcuts
chrome.commands.onCommand.addListener((command, tab) => {
  if (!tab?.id) return;

  if (command === 'quick-ask') {
    chrome.sidePanel.open({ tabId: tab.id });
  } else if (command === 'explain-sql') {
    // Get selected text and send to side panel
    chrome.tabs.sendMessage(tab.id, { type: 'GET_SELECTION' }, (response) => {
      if (response?.text) {
        chrome.runtime.sendMessage({
          type: 'EXPLAIN_SQL',
          sql: response.text,
        });
        chrome.sidePanel.open({ tabId: tab.id! });
      }
    });
  } else if (command === 'find-tables') {
    chrome.tabs.sendMessage(tab.id, { type: 'GET_SELECTION' }, (response) => {
      if (response?.text) {
        chrome.runtime.sendMessage({
          type: 'FIND_TABLES',
          query: response.text,
        });
        chrome.sidePanel.open({ tabId: tab.id! });
      }
    });
  }
});

// Listen for messages from content script or side panel
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === 'API_REQUEST') {
    // Proxy API requests to avoid CORS issues
    fetch(message.url, {
      method: message.method || 'GET',
      headers: {
        'Content-Type': 'application/json',
        ...message.headers,
      },
      body: message.body ? JSON.stringify(message.body) : undefined,
    })
      .then((res) => res.json())
      .then((data) => sendResponse({ success: true, data }))
      .catch((error) => sendResponse({ success: false, error: error.message }));
    return true; // Keep channel open for async response
  }
});

console.log('SQL Copilot background service worker started');
