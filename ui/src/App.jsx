import { useState, useEffect } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { Play, Square, Activity, TrendingUp, AlertTriangle } from 'lucide-react'

// Mock Data for the chart initially (simulating equity curve)
const INITIAL_DATA = [
  { name: 'Day 0', value: 10000 },
]

function App() {
  const [config, setConfig] = useState({
    strategy_name: 'MovingAverageCrossover',
    symbol: 'TCS',
    start_date: '2023-01-01',
    end_date: '2023-12-31',
    initial_capital: 10000
  })

  const [status, setStatus] = useState({
    status: 'idle',
    progress: 0,
    logs: [],
    result: null
  })

  // Simulated chart data
  const [chartData, setChartData] = useState(INITIAL_DATA)

  useEffect(() => {
    // Poll status every second
    const interval = setInterval(async () => {
      try {
        const res = await fetch('http://localhost:8000/backtest/status')
        const data = await res.json()
        setStatus(data)

        // Update Chart Data based on progress (Mock logic for visual feedback)
        if (data.status === 'running') {
          setChartData(prev => [
            ...prev,
            { name: `Day ${prev.length}`, value: prev[prev.length - 1].value * (1 + (Math.random() - 0.4) * 0.05) }
          ])
        }
      } catch (e) {
        console.error("Failed to fetch status", e)
      }
    }, 1000)
    return () => clearInterval(interval)
  }, [])

  const startBacktest = async () => {
    setChartData(INITIAL_DATA) // Reset chart
    try {
      await fetch('http://localhost:8000/backtest/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config)
      })
    } catch (e) {
      alert("Failed to start backtest. Ensure backend is running.")
    }
  }

  return (
    <div className="container">
      <header className="header">
        <h1 className="title">AlgoTrading Engine</h1>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <span className={`label ${status.status === 'running' ? 'running' : ''}`}
            style={{ color: status.status === 'running' ? 'var(--accent)' : 'var(--text-secondary)' }}>
            Status: {status.status.toUpperCase()}
          </span>
        </div>
      </header>

      <div className="grid">
        {/* Sidebar: Controls */}
        <div className="card">
          <h2 style={{ marginTop: 0, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Activity size={20} /> Configuration
          </h2>

          <div className="input-group">
            <label className="label">Strategy</label>
            <select className="input"
              value={config.strategy_name}
              onChange={(e) => setConfig({ ...config, strategy_name: e.target.value })}>
              <option value="MovingAverageCrossover">Moving Average Crossover</option>
              <option value="RSI_Bollinger">RSI + Bollinger Bands</option>
              <option value="MeanReversion">Mean Reversion</option>
            </select>
          </div>

          <div className="input-group">
            <label className="label">Symbol</label>
            <input className="input" type="text" value={config.symbol}
              onChange={(e) => setConfig({ ...config, symbol: e.target.value })} />
          </div>

          <div className="input-group">
            <label className="label">Start Date</label>
            <input className="input" type="date" value={config.start_date}
              onChange={(e) => setConfig({ ...config, start_date: e.target.value })} />
          </div>

          <div className="input-group">
            <label className="label">Initial Capital</label>
            <input className="input" type="number" value={config.initial_capital}
              onChange={(e) => setConfig({ ...config, initial_capital: Number(e.target.value) })} />
          </div>

          <button className="btn btn-primary" onClick={startBacktest} disabled={status.status === 'running'}>
            {status.status === 'running' ? 'Running...' : <><Play size={18} /> Start Backtest</>}
          </button>
        </div>

        {/* Main Content */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Stats Panel */}
          <div className="stats-grid">
            <div className="card stat-card">
              <div className="stat-label">Net PnL</div>
              <div className="stat-value" style={{ color: (status.result?.pnl || 0) >= 0 ? 'var(--success)' : 'var(--danger)' }}>
                ${status.result?.pnl?.toFixed(2) || "0.00"}
              </div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">Sharpe Ratio</div>
              <div className="stat-value">{status.result?.sharpe_ratio || "0.0"}</div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">Max Drawdown</div>
              <div className="stat-value" style={{ color: 'var(--danger)' }}>
                {status.result?.max_drawdown || "0.0"}%
              </div>
            </div>
          </div>

          {/* Chart Area */}
          <div className="card" style={{ height: '400px' }}>
            <h3 style={{ marginTop: 0, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <TrendingUp size={18} /> Equity Curve
            </h3>
            <ResponsiveContainer width="100%" height="90%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2d3748" />
                <XAxis dataKey="name" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1e2229', borderColor: '#2d3748', color: '#fff' }}
                  itemStyle={{ color: '#3b82f6' }}
                />
                <Line type="monotone" dataKey="value" stroke="#3b82f6" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Logs Console */}
          <div className="card">
            <h3 style={{ marginTop: 0, marginBottom: '0.5rem' }}>Logs</h3>
            <div className="logs">
              {status.logs.length === 0 && <span style={{ opacity: 0.5 }}>Waiting for logs...</span>}
              {status.logs.map((log, i) => (
                <div key={i}>{'> '}{log}</div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
