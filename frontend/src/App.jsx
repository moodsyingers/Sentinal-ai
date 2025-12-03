import { useState } from 'react';
import './App.css';
import DetectionForm from './components/DetectionForm';
import ResultsPanel from './components/ResultsPanel';
import Header from './components/Header';
import ModelInfo from './components/ModelInfo';

function App() {
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showModelInfo, setShowModelInfo] = useState(false);

  const handlePredict = async (formData) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('http://localhost:5000/api/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (!response.ok) {
        throw new Error('Prediction failed');
      }

      const data = await response.json();
      setPrediction(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <Header />
      
      <div className="container">
        <div style={{ display: 'flex', justifyContent: 'flex-end', padding: '16px 0' }}>
          <button 
            className="btn" 
            style={{ 
              background: 'transparent', 
              border: '1px solid #e2e8f0', 
              color: '#475569',
              fontSize: '13px'
            }}
            onClick={() => setShowModelInfo(!showModelInfo)}
          >
            {showModelInfo ? 'Hide Model Details' : 'Show Model Details'}
          </button>
        </div>

        {showModelInfo && (
          <div style={{ marginBottom: '24px' }}>
            <ModelInfo />
          </div>
        )}

        <div className="main-content-horizontal">
          <div className="analysis-panel">
            <DetectionForm onSubmit={handlePredict} loading={loading} />
            {error && (
              <div className="error-message">
                <strong>Error:</strong> {error}
              </div>
            )}
          </div>
          
          <div className="results-panel">
            {prediction ? (
              <ResultsPanel prediction={prediction} />
            ) : (
              <div className="card" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#94a3b8', minHeight: '200px' }}>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: '48px', marginBottom: '16px', opacity: 0.2 }}>🛡️</div>
                  <p>Ready to analyze network traffic</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
