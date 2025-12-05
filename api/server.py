import sys
import os

# Add project root to sys.path to allow imports from engine, config, etc.
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import threading
import time

app = FastAPI(title="AlgoTrading Engine API")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -- Models --
class BacktestConfig(BaseModel):
    strategy_name: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float

# -- Mock Data Store for Demo --
backtest_status = {"status": "idle", "progress": 0, "logs": []}

@app.get("/")
def health_check():
    return {"status": "ok", "message": "AlgoTrading Engine API is running"}

@app.post("/backtest/start")
def start_backtest(config: BacktestConfig):
    """
    Starts a backtest in a background thread.
    """
    global backtest_status
    if backtest_status["status"] == "running":
        raise HTTPException(status_code=400, detail="Backtest already running")
    
    # Reset status
    backtest_status = {
        "status": "running",
        "progress": 0,
        "logs": [f"Starting backtest for {config.strategy_name} on {config.symbol}..."]
    }

    # Simulate backtest in a thread (replace with real Engine call later)
    thread = threading.Thread(target=_run_mock_backtest, args=(config,))
    thread.start()
    
    return {"message": "Backtest started", "config": config}

@app.get("/backtest/status")
def get_status():
    return backtest_status

def _run_mock_backtest(config: BacktestConfig):
    """
    Simulates the engine processing for UI demonstration.
    """
    global backtest_status
    
    # Initialize components
    from engine.backtester import Backtester
    from strategies.ma_crossover import MovingAverageCrossover
    
    try:
        # Create Strategy Instance
        strategy_params = {'symbol': config.symbol, 'fast_period': 10, 'slow_period': 50, 'quantity': 10}
        strategy = MovingAverageCrossover(name=config.strategy_name, params=strategy_params)
        
        # Initialize Backtester
        engine = Backtester(
            strategy=strategy,
            symbol=config.symbol,
            start_date=config.start_date,
            end_date=config.end_date,
            initial_capital=config.initial_capital
        )
        
        backtest_status["logs"].append("Engine initialized. Running backtest...")
        
        # Run Backtest
        results = engine.run()
        
        if results['status'] == 'completed':
            backtest_status["status"] = "completed"
            backtest_status["progress"] = 100
            backtest_status["result"] = {
                "pnl": results['pnl'],
                "max_drawdown": -5.0, # Placeholder
                "sharpe_ratio": results.get('sharpe_ratio', 0.0)
            }
            backtest_status["logs"].append(f"Backtest Finished. PnL: {results['pnl']:.2f}")
            
            # Optionally populate chart data if UI expects it here
            # Ideally UI should poll a separate endpoint for full chart data, but for now we can simplify.
            # Convert timestamp which might be index to string
            chart_data = [{"name": str(x['timestamp']), "value": x['value']} for x in results['equity_curve']]
            # Note: The UI currently mocks chart data. We might need to send this in a separate payload or just log it.
        else:
            backtest_status["status"] = "failed"
            backtest_status["logs"].append(f"Backtest failed: {results.get('reason')}")

    except Exception as e:
         backtest_status["status"] = "failed"
         backtest_status["logs"].append(f"Critical Error: {str(e)}")
         print(f"Error in backtest thread: {e}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
