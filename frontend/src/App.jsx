import { useEffect } from 'react';
import Home from './pages/Home';
import { useAuthStore } from './store/authStore';
import './App.css';

function App() {
  const initializeAuth = useAuthStore((s) => s.initializeAuth);
  const isInitializing = useAuthStore((s) => s.isInitializing);

  useEffect(() => {
    initializeAuth();
  }, [initializeAuth]);

  if (isInitializing) {
    return (
      <div className="app-shell app-shell--loading">
        <div className="state state--loading">
          <div className="spinner" aria-hidden="true" />
          <p>Loading tÖury…</p>
        </div>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <Home />
    </div>
  );
}

export default App;
