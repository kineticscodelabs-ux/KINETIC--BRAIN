import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Send, Terminal, Cpu, Activity, Server, Loader2 } from 'lucide-react';

export default function App() {
  const [messages, setMessages] = useState([
    { role: 'agent', content: 'KINETIC-BRAIN OS v1.0 initialized. How can I assist you today?' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [logs, setLogs] = useState([]);
  
  const historyEndRef = useRef(null);

  const scrollToBottom = () => {
    historyEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, logs]);

  const handleSend = async () => {
    if (!input.trim()) return;
    
    const userMsg = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setLoading(true);
    setLogs(prev => [...prev, { status: 'pending', tool: 'SYSTEM', args: 'Evaluating intent...' }]);

    try {
      const response = await axios.post('http://127.0.0.1:8000/api/chat', { intent: userMsg });
      const data = response.data;
      
      if (data.success) {
        if (Array.isArray(data.report)) {
          // It's an array of steps
          data.report.forEach(step => {
            setLogs(prev => [...prev, {
              status: step.result === 'Success' ? 'success' : 'error',
              tool: step.action,
              args: step.execution_output || 'No output.'
            }]);
          });
        } else if (data.report && data.report.status === 'failed') {
          // Workflow failed before steps could be generated
          setLogs(prev => [...prev, {
            status: 'error',
            tool: 'ENGINE_FAILURE',
            args: data.report.error || 'Unknown error occurred.'
          }]);
        }
        
        setMessages(prev => [...prev, { 
          role: 'agent', 
          content: data.report?.status === 'failed' ? 'The engine encountered a critical error.' : 'I have completed your request. Check the Execution Logs for details.' 
        }]);
      } else {
        setMessages(prev => [...prev, { role: 'agent', content: 'There was an error processing your request.' }]);
        setLogs(prev => [...prev, { status: 'error', tool: 'SYSTEM ERROR', args: JSON.stringify(data) }]);
      }
    } catch (err) {
      setMessages(prev => [...prev, { role: 'agent', content: 'Failed to connect to the KINETIC-BRAIN engine.' }]);
      setLogs(prev => [...prev, { status: 'error', tool: 'NETWORK', args: err.message }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="os-container">
      {/* Header */}
      <div className="os-header">
        <div className="os-title">
          <Cpu size={24} color="#00f2fe" />
          KINETIC-BRAIN OS
        </div>
        <div className="status-indicator">
          <Server size={14} />
          {loading ? 'Processing Agent Pipeline...' : 'System Idle'}
          <div className={`dot ${loading ? 'processing' : ''}`}></div>
        </div>
      </div>

      {/* Main Body */}
      <div className="os-body">
        
        {/* Chat / Interaction Area */}
        <div className="chat-section">
          <div className="chat-history">
            {messages.map((msg, idx) => (
              <div key={idx} className={`message ${msg.role}`}>
                {msg.content}
              </div>
            ))}
            <div ref={historyEndRef} />
          </div>
          
          <div className="input-area">
            <div className="input-box">
              <input
                type="text"
                placeholder="Enter command for the AI OS..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                disabled={loading}
              />
              <button onClick={handleSend} disabled={loading || !input.trim()}>
                {loading ? <Loader2 className="animate-spin" size={20} /> : <Send size={20} />}
              </button>
            </div>
          </div>
        </div>

        {/* Execution Logs Sidebar */}
        <div className="logs-section">
          <div className="logs-title">
            <Terminal size={16} />
            Execution Logs
          </div>
          <div className="logs-container">
            {logs.map((log, idx) => (
              <div key={idx} className={`log-entry ${log.status}`}>
                <div className="log-tool">[{log.status.toUpperCase()}] {log.tool}</div>
                <div className="log-args">{log.args.slice(0, 150)}{log.args.length > 150 ? '...' : ''}</div>
              </div>
            ))}
            {logs.length === 0 && (
              <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No tasks executed yet.</div>
            )}
          </div>
        </div>

      </div>
    </div>
  );
}
