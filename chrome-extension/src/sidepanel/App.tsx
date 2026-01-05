import React, { useState, useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import { sendMessage, Message } from '../utils/api'

const API_BASE = 'http://localhost:8000'

export default function App() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState<'chat' | 'tables' | 'metrics'>('chat')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Listen for messages from background script
  useEffect(() => {
    const handleMessage = (message: any) => {
      if (message.type === 'EXPLAIN_SQL') {
        setInput(`请解释这段SQL：\n\`\`\`sql\n${message.sql}\n\`\`\``)
        setActiveTab('chat')
      } else if (message.type === 'FIND_TABLES') {
        setInput(`查找与"${message.query}"相关的表`)
        setActiveTab('chat')
      }
    }

    chrome.runtime.onMessage.addListener(handleMessage)
    return () => chrome.runtime.onMessage.removeListener(handleMessage)
  }, [])

  // Auto scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || loading) return

    const userMessage: Message = { role: 'user', content: input }
    setMessages((prev) => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await sendMessage([...messages, userMessage], API_BASE)
      const assistantMessage: Message = { role: 'assistant', content: response.content }
      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      const errorMessage: Message = {
        role: 'assistant',
        content: `请求失败：${error instanceof Error ? error.message : '未知错误'}\n\n请确保后端服务已启动（端口 8000）`,
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const quickActions = [
    { label: '查找用户表', query: '用户相关的表有哪些？' },
    { label: '查找订单表', query: '订单相关的表有哪些？' },
    { label: 'DAU口径', query: 'DAU的计算口径是什么？' },
    { label: 'GMV口径', query: 'GMV怎么计算？' },
  ]

  return (
    <div className="app">
      <header className="header">
        <h1>SQL Copilot</h1>
        <div className="tabs">
          <button
            className={activeTab === 'chat' ? 'active' : ''}
            onClick={() => setActiveTab('chat')}
          >
            对话
          </button>
          <button
            className={activeTab === 'tables' ? 'active' : ''}
            onClick={() => setActiveTab('tables')}
          >
            表
          </button>
          <button
            className={activeTab === 'metrics' ? 'active' : ''}
            onClick={() => setActiveTab('metrics')}
          >
            指标
          </button>
        </div>
      </header>

      <main className="main">
        {activeTab === 'chat' && (
          <>
            {messages.length === 0 ? (
              <div className="welcome">
                <h2>你好！我是 SQL 助手</h2>
                <p>我可以帮你：</p>
                <ul>
                  <li>查找相关的数据表和字段</li>
                  <li>解释 SQL 查询的业务含义</li>
                  <li>回答指标口径问题</li>
                  <li>诊断 SQL 错误</li>
                </ul>
                <div className="quick-actions">
                  {quickActions.map((action) => (
                    <button
                      key={action.label}
                      onClick={() => setInput(action.query)}
                    >
                      {action.label}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div className="messages">
                {messages.map((msg, i) => (
                  <div key={i} className={`message ${msg.role}`}>
                    <div className="message-content">
                      <ReactMarkdown>{msg.content}</ReactMarkdown>
                    </div>
                  </div>
                ))}
                {loading && (
                  <div className="message assistant">
                    <div className="message-content loading">
                      <span>思考中...</span>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>
            )}
          </>
        )}

        {activeTab === 'tables' && (
          <div className="tables-list">
            <p className="hint">表列表功能开发中...</p>
          </div>
        )}

        {activeTab === 'metrics' && (
          <div className="metrics-list">
            <p className="hint">指标列表功能开发中...</p>
          </div>
        )}
      </main>

      {activeTab === 'chat' && (
        <footer className="footer">
          <div className="input-container">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="输入问题，如：用户下单相关的表有哪些？"
              rows={3}
              disabled={loading}
            />
            <button onClick={handleSend} disabled={loading || !input.trim()}>
              发送
            </button>
          </div>
        </footer>
      )}
    </div>
  )
}
