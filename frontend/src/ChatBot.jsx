import React, { useState } from 'react';

// 1. Make sure pageContextObj is explicitly passed in as a prop here 👇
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
      // 2. We can now safely convert the structured data object into a string for Flask
      const res = await fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          message: input, 
          session_id: 'user_1', 
          // 👇 Stringify the object so Python can read it cleanly as text/JSON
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
    <div className="chatbot-sidebar">
      <div style={{ padding: '1rem', background: '#1e3a8a', color: 'white', fontWeight: 'bold' }}>
        🏛️ AV Platform Assistant
      </div>
      <div className="chat-messages">
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.sender}`}>{m.text}</div>
        ))}
      </div>
      
      <div className="chat-input-area">
        {formStatus.active && (
          <div className="form-preview">
            📋 <b>Variant Form Status:</b><br />
            Action ID: {formStatus.id || 'Waiting...'} <br />
            Category: {formStatus.cat || 'Waiting...'}
          </div>
        )}
        <input type="file" accept=".pdf" onChange={handleFileUpload} style={{ fontSize: '0.8rem' }} />
        <div className="input-row">
          <input 
            type="text" 
            placeholder="Ask about visible AV data rows..." 
            value={input} 
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()}
          />
          <button onClick={handleSend}>Send</button>
        </div>
      </div>
    </div>
  );
}