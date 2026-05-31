import React, { useState } from 'react';
import ChatBot from './ChatBot';

export default function App() {
  const [currentPage, setCurrentPage] = useState('AV Offer Variant Dashboard');
  const [viewMode, setViewMode] = useState('dashboard'); // 'dashboard' or 'chatbot'
  
  // Simulate active table data directly out of your React component state
  const [activeTableRows, setActiveTableRows] = useState([
    { action_id: "ACT-101", variant_name: "Gold Cash Back", status: "Draft", category: "Credit Card" },
    { action_id: "ACT-202", variant_name: "High Yield Save V2", status: "Ready to Sync", category: "Savings" }
  ]);

  // Package the UI metadata to send to the chatbot dynamically
  const pageContextPayload = {
    screen_name: currentPage,
    visible_table_data: activeTableRows,
    pending_sync_count: activeTableRows.filter(r => r.status === "Ready to Sync").length
  };

  return (
    <div className="app-container" style={{ width: '100vw', height: '100vh', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      
      {/* 🧭 Dynamic Navigation Header Controls */}
      <header style={{ background: '#1e293b', color: 'white', padding: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ margin: 0, fontSize: '1.25rem' }}>🏛️ AV Platform - Administrative Portal</h2>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button 
            onClick={() => setViewMode('dashboard')}
            style={{ padding: '0.5rem 1rem', cursor: 'pointer', background: viewMode === 'dashboard' ? '#3b82f6' : '#475569', color: 'white', border: 'none', borderRadius: '4px' }}
          >
            📊 Operational Dashboard
          </button>
          <button 
            onClick={() => setViewMode('chatbot')}
            style={{ padding: '0.5rem 1rem', cursor: 'pointer', background: viewMode === 'chatbot' ? '#10b981' : '#475569', color: 'white', border: 'none', borderRadius: '4px' }}
          >
            💬 Full Screen AI Co-Pilot
          </button>
        </div>
      </header>

      {/* 🚀 Conditional Render Window Engine */}
      <div className="view-viewport" style={{ flexGrow: 1, position: 'relative', overflow: 'auto' }}>
        
        {viewMode === 'dashboard' && (
          <div className="main-screen" style={{ padding: '2rem' }}>
            <div style={{ background: 'white', padding: '1rem', marginBottom: '1rem', borderRadius: '8px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
              <h3>📋 Active Action IDs & Variant Matrix</h3>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                <thead>
                  <tr style={{ background: '#f3f4f6' }}>
                    <th style={{ padding: '0.5rem' }}>Action ID</th>
                    <th style={{ padding: '0.5rem' }}>Variant Title</th>
                    <th style={{ padding: '0.5rem' }}>Category</th>
                    <th style={{ padding: '0.5rem' }}>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {activeTableRows.map((row, i) => (
                    <tr key={i} style={{ borderBottom: '1px solid #e5e7eb' }}>
                      <td style={{ padding: '0.5rem' }}><code>{row.action_id}</code></td>
                      <td style={{ padding: '0.5rem' }}>{row.variant_name}</td>
                      <td style={{ padding: '0.5rem' }}>{row.category}</td>
                      <td style={{ padding: '0.5rem' }}><span style={{ color: row.status === 'Ready to Sync' ? '#10b981' : '#f59e0b' }}>● {row.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            
            <div style={{ padding: '1rem', background: '#eff6ff', borderRadius: '6px' }}>
              <strong>Ready for Sync Queue:</strong> {pageContextPayload.pending_sync_count} items waiting pipeline execution.
            </div>
          </div>
        )}

        {viewMode === 'chatbot' && (
          <div className="fullscreen-chatbot-wrapper" style={{ width: '100%', height: '100%', position: 'absolute', top: 0, left: 0 }}>
            {/* Pass the complete structured context payload object right here 👇 */}
            <ChatBot pageContextObj={pageContextPayload} />
          </div>
        )}

      </div>
    </div>
  );
}