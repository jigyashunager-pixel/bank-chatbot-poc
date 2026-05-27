import React, { useState } from 'react';
import ChatBot from './ChatBot';

export default function App() {
  const [currentPage, setCurrentPage] = useState('AV Offer Variant Dashboard');
  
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
    <div className="app-container">
      <div className="main-screen">
        <h2>🏛️ AV Platform - Administrative Portal</h2>
        
        <div style={{ background: 'white', padding: '1rem', marginBottom: '1rem', borderRadius: '8px' }}>
          <h3>📋 Active Action IDs & Variant Matrix</h3>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
            <thead>
              <tr style={{ background: '#f3f4f6' }}>
                <th>Action ID</th><th>Variant Title</th><th>Category</th><th>Status</th>
              </tr>
            </thead>
            <tbody>
              {activeTableRows.map((row, i) => (
                <tr key={i} style={{ borderBottom: '1px solid #e5e7eb' }}>
                  <td><code>{row.action_id}</code></td>
                  <td>{row.variant_name}</td>
                  <td>{row.category}</td>
                  <td><span style={{ color: row.status === 'Ready to Sync' ? '#10b981' : '#f59e0b' }}>● {row.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
        <div style={{ padding: '1rem', background: '#eff6ff', borderRadius: '6px' }}>
          <strong>Ready for Sync Queue:</strong> {pageContextPayload.pending_sync_count} items waiting pipeline execution.
        </div>
      </div>
      
      {/* Pass the complete structured context payload object right here 👇 */}
      <ChatBot pageContextObj={pageContextPayload} />
    </div>
  );
}