import React from 'react';
import { AlertTriangle, RefreshCcw } from 'lucide-react';

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    // You can log the error to an error reporting service here
    console.error("Uncaught error:", error, errorInfo);
  }

  handleReset = () => {
    this.setState({ hasError: false, error: null });
    window.location.href = '/dashboard';
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-slate-950 flex items-center justify-center p-6">
          <div className="max-w-md w-full bg-slate-900 border border-slate-800 rounded-[32px] p-8 text-center shadow-2xl animate-in fade-in zoom-in duration-500">
            <div className="w-20 h-20 bg-red-500/10 rounded-3xl flex items-center justify-center mb-6 border border-red-500/20 mx-auto">
              <AlertTriangle className="w-10 h-10 text-red-500" />
            </div>
            <h2 className="text-2xl font-black text-white mb-2 tracking-tight">Something went wrong</h2>
            <p className="text-slate-400 mb-8 font-medium">
              An unexpected error occurred in the application. We've been notified and are working on it.
            </p>
            
            <div className="bg-slate-950 rounded-2xl p-4 mb-8 border border-slate-800 text-left overflow-hidden">
              <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2">Error Details</p>
              <p className="text-xs text-red-400 font-mono break-all line-clamp-3">
                {this.state.error?.message || "Unknown Application Error"}
              </p>
            </div>

            <button
              onClick={this.handleReset}
              className="w-full py-4 bg-blue-600 hover:bg-blue-700 text-white rounded-2xl font-black transition-all flex items-center justify-center gap-2 active:scale-95 shadow-xl shadow-blue-600/20"
            >
              <RefreshCcw className="w-5 h-5" />
              Reload Application
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
