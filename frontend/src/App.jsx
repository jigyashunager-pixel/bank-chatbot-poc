import React, { useState, useEffect } from 'react';
import ChatBot from './ChatBot';

export default function App() {
  const [currentPage, setCurrentPage] = useState('AV Offer Variant Dashboard');
  
  // 1. Initialize state as an empty array since Oracle holds the true rows now
  const [activeTableRows, setActiveTableRows] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState(null);

  // 2. Fetch function to hit your Flask/Oracle API endpoint
  const fetchDashboardRows = async () => {
    try {
      setIsLoading(true);
      const response = await fetch('http://127.0.0.1:5000/api/dashboard-data');
      
      if (!response.ok) {
        throw new Error(`API server returned code: ${response.status}`);
      }
      
      const data = await response.json();
      setActiveTableRows(data);
      setErrorMessage(null);
    } catch (error) {
      console.error("Dashboard synchronization failure:", error);
      setErrorMessage("Unable to sync data grid with Oracle Database.");
    } finally {
      setIsLoading(false);
    }
  };

  // 3. Trigger the network fetch automatically when the component mounts
  useEffect(() => {
    fetchDashboardRows();
  }, []);

  // 4. Create the context payload using the live, updated state data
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
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h3>📋 Active Action IDs & Variant Matrix</h3>
            {/* Manual refresh action button */}
            <button 
              onClick={fetchDashboardRows} 
              style={{ padding: '4px 8px', cursor: 'pointer', borderRadius: '4px', border: '1px solid #ccc' }}
            >
              🔄 Refresh View
            </button>
          </div>

          {/* Conditional Layout Rendering States */}
          {isLoading && <p style={{ padding: '1rem', color: '#666' }}>Querying Oracle backend systems...</p>}
          {errorMessage && <p style={{ padding: '1rem', color: '#ef4444' }}>❌ {errorMessage}</p>}

          {!isLoading && !errorMessage && (
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', marginTop: '0.5rem' }}>
              <thead>
                <tr style={{ background: '#f3f4f6' }}>
                  <th>Action ID</th><th>Variant Title</th><th>Category</th><th>Status</th>
                </tr>
              </thead>
              <tbody>
                {activeTableRows.length === 0 ? (
                  <tr><td colSpan="4" style={{ textAlign: 'center', padding: '1rem', color: '#999' }}>No data variants recorded in database.</td></tr>
                ) : (
                  activeTableRows.map((row, i) => (
                    <tr key={i} style={{ borderBottom: '1px solid #e5e7eb' }}>
                      <td><code>{row.action_id}</code></td>
                      <td>{row.variant_name}</td>
                      <td>{row.category}</td>
                      <td>
                        <span style={{ color: row.status === 'Ready to Sync' ? '#10b981' : '#f59e0b' }}>
                          ● {row.status}
                        </span>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          )}
        </div>
        
        <div style={{ padding: '1rem', background: '#eff6ff', borderRadius: '6px' }}>
          <strong>Ready for Sync Queue:</strong> {pageContextPayload.pending_sync_count} items waiting pipeline execution.
        </div>
      </div>
      
      {/* The ChatBot automatically gets the fresh Oracle rows via context objects! */}
      <ChatBot pageContextObj={pageContextPayload} onWizardComplete={fetchDashboardRows} />
    </div>
  );
}