import React, { useState, useEffect } from 'react';

function Header() {
  const [status, setStatus] = useState('checking');

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/health');
        if (response.ok) {
          setStatus('connected');
        } else {
          setStatus('error');
        }
      } catch (error) {
        setStatus('error');
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000); // Check every 30s
    return () => clearInterval(interval);
  }, []);

  return (
    <header style={{
      background: '#1e293b',
      borderBottom: '1px solid #334155',
      height: '72px',
      position: 'sticky',
      top: 0,
      zIndex: 100,
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)'
    }}>
      <div className="container" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        
        {/* Left Section: Logo & Brand */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer' }}>
          <div style={{
            width: '40px',
            height: '40px',
            background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
            borderRadius: '10px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 0 15px rgba(37, 99, 235, 0.3)'
          }}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
            </svg>
          </div>
          <div>
            <h1 style={{
              fontSize: '18px',
              fontWeight: '800',
              color: '#fff',
              margin: 0,
              letterSpacing: '-0.5px',
              lineHeight: '1'
            }}>
              SENTINEL <span style={{ color: '#3b82f6' }}>AI</span>
            </h1>
            <span style={{
              fontSize: '11px',
              color: '#94a3b8',
              fontWeight: '600',
              letterSpacing: '1px',
              textTransform: 'uppercase'
            }}>
              Advanced Threat Intelligence
            </span>
          </div>
        </div>

        {/* Right Section: Model Connection Status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
          <div style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '12px', 
            background: 'rgba(255, 255, 255, 0.05)', 
            padding: '8px 16px', 
            borderRadius: '8px',
            border: '1px solid rgba(255, 255, 255, 0.1)'
          }}>
            <div style={{ textAlign: 'right' }}>
              <div style={{ fontSize: '12px', fontWeight: '600', color: '#e2e8f0' }}>Model Engine</div>
              <div style={{ fontSize: '11px', color: status === 'connected' ? '#4ade80' : '#f87171' }}>
                {status === 'connected' ? 'Connected' : status === 'checking' ? 'Connecting...' : 'Disconnected'}
              </div>
            </div>
            <div style={{ position: 'relative' }}>
              <div style={{
                width: '10px',
                height: '10px',
                background: status === 'connected' ? '#22c55e' : status === 'checking' ? '#fbbf24' : '#ef4444',
                borderRadius: '50%',
                boxShadow: status === 'connected' ? '0 0 10px #22c55e' : 'none'
              }}></div>
              {status === 'connected' && (
                <div style={{
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  width: '10px',
                  height: '10px',
                  background: '#22c55e',
                  borderRadius: '50%',
                  opacity: 0.5,
                  animation: 'ping 1.5s cubic-bezier(0, 0, 0.2, 1) infinite'
                }}></div>
              )}
            </div>
          </div>
        </div>
      </div>
      <style>{`
        @keyframes ping {
          75%, 100% {
            transform: scale(2);
            opacity: 0;
          }
        }
      `}</style>
    </header>
  );
}

export default Header;
