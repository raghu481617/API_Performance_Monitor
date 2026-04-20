import React, { useEffect } from 'react';
import { BrowserRouter as Router } from 'react-router-dom';
import AppRoutes from './routes/AppRoutes';
import { useAuthStore } from './store/authStore';
import { refreshAccessToken } from './api/auth.api';
import { Toaster } from 'react-hot-toast';
import { useProjectStore } from './store/useProjectStore';

function App() {
  const { isAuthenticated, isSessionChecked, setAuth, setSessionChecked } = useAuthStore();

  useEffect(() => {
    const initAuth = async () => {
      // Cleanup any corrupted project state from previous sessions
      const { selectedProjectId, setSelectedProjectId } = useProjectStore.getState();
      if (selectedProjectId === 'null' || selectedProjectId === 'undefined') {
        setSelectedProjectId(null);
      }

      if (!isAuthenticated) {
        try {
          const data = await refreshAccessToken();
          if (data.user) {
            setAuth(data);
          }
        } catch (err) {
        }
      }
      setSessionChecked(true);
    };
    initAuth();
  }, [isAuthenticated, setAuth, setSessionChecked]);

  return (
    <Router>
      <Toaster position="top-right" toastOptions={{
        style: {
          background: '#0f172a',
          color: '#fff',
          border: '1px solid #1e293b'
        }
      }} />
      <AppRoutes />
    </Router>
  );
}

export default App;
