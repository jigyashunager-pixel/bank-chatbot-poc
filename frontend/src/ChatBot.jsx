import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
// 1. Add these two math-parsing imports at the top 👇
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import 'katex/dist/katex.min.css'; // Import the default math stylesheet for proper alignment

export default function ChatBot({ pageContextObj }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [formStatus, setFormStatus] = useState({ id: '', cat: '', active: false });

  const handleSend = async () => {
    if (!input.trim()) return;
    const userMsg = { sender: 'user', text: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');

    try {
      const res = await fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          message: input, 
          session_id: 'user_1', 
          page_context: JSON.stringify(pageContextObj) 
        })
      });
      
      const data = await res.json();
      setMessages(prev => [...prev, { sender: 'bot', text: data.reply }]);
      setFormStatus({ id: data.action_id, cat: data.category, active: data.is_wizard_active });
    } catch (error) {
      setMessages(prev => [...prev, { sender: 'bot', text: `❌ Network Error: ${error.message}` }]);
    }
  };

  const handleFileUpload = async (e) => {
    const selectedFile = e.target.files[0];
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('session_id', 'user_1');

    setMessages(prev => [...prev, { sender: 'user', text: `[Uploaded File: ${selectedFile.name}]` }]);

    const res = await fetch('http://localhost:5000/api/upload', {
      method: 'POST',
      body: formData
    });
    const data = await res.json();
    setMessages(prev => [...prev, { sender: 'bot', text: data.success || data.error }]);
  };

  return (
    <div 
      className="chatbot-fullview" 
      style={{ 
        width: '100%', 
        height: '100%', 
        display: 'flex', 
        flexDirection: 'column',
        background: '#f8fafc' 
      }}
    >
      {/* 🟦 Chat Header Banner */}
      <div style={{ padding: '1rem', background: '#1e3a8a', color: 'white', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <span>🏛️</span>
        <span>AV Platform Assistant</span>
      </div>
      
      {/* 💬 Chat Messages Stream Window */}
      <div 
        className="chat-messages" 
        style={{ 
          flexGrow: 1, 
          overflowY: 'auto', 
          padding: '1.5rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1rem'
        }}
      >
        {messages.map((m, i) => (
          <div 
            key={i} 
            className={`msg ${m.sender}`}
            style={{
              alignSelf: m.sender === 'user' ? 'flex-end' : 'flex-start',
              background: m.sender === 'user' ? '#3b82f6' : '#e2e8f0',
              color: m.sender === 'user' ? 'white' : '#1e293b',
              padding: '0.75rem 1rem',
              borderRadius: '8px',
              maxWidth: '70%',
              boxShadow: '0 1px 2px rgba(0,0,0,0.05)'
            }}
          >
            {m.sender === 'user' ? (
              <span style={{ whiteSpace: 'pre-wrap' }}>{m.text}</span>
            ) : (
              <div className="markdown-render-target">
                {/* 2. UPDATE THE WRAPPER COMPONENTS WITH MATH PLUGINS HERE 👇 */}
                <ReactMarkdown 
                  remarkPlugins={[remarkGfm, remarkMath]} 
                  rehypePlugins={[rehypeKatex]}
                >
                  {m.text}
                </ReactMarkdown>
              </div>
            )}
          </div>
        ))}
      </div>
      
      {/* 📥 Input Control Tray Footer */}
      <div 
        className="chat-input-area"
        style={{ 
          padding: '1.5rem', 
          background: 'white', 
          borderTop: '1px solid #e2e8f0',
          display: 'flex',
          flexDirection: 'column',
          gap: '0.75rem'
        }}
      >
        {formStatus.active && (
          <div style={{ padding: '0.75rem', background: '#fef3c7', borderLeft: '4px solid #f59e0b', borderRadius: '4px', fontSize: '0.9rem', color: '#78350f' }}>
            📋 <b>Variant Form Status:</b><br />
            Action ID: <code>{formStatus.id || 'Waiting...'}</code> <br />
            Category: <b>{formStatus.cat || 'Waiting...'}</b>
          </div>
        )}
        
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <input type="file" accept=".pdf" onChange={handleFileUpload} style={{ fontSize: '0.85rem', color: '#64748b' }} />
        </div>

        <div className="input-row" style={{ display: 'flex', gap: '0.5rem', width: '100%' }}>
          <input 
            type="text" 
            placeholder="Ask about visible AV data rows..." 
            value={input} 
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()}
            style={{ 
              flexGrow: 1, 
              padding: '0.75rem 1rem', 
              borderRadius: '6px', 
              border: '1px solid #cbd5e1',
              outline: 'none',
              fontSize: '1rem'
            }}
          />
          <button 
            onClick={handleSend}
            style={{
              background: '#2563eb',
              color: 'white',
              border: 'none',
              padding: '0.75rem 1.75rem',
              borderRadius: '6px',
              cursor: 'pointer',
              fontWeight: 'bold',
              fontSize: '1rem'
            }}
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}