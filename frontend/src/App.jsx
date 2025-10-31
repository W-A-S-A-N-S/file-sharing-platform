import { useState, useEffect } from 'react';
import Login from './components/Login';
import FileUpload from './components/FileUpload';
import FileList from './components/FileList';
import './App.css';

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [user, setUser] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    // Check if user is already logged in
    const token = localStorage.getItem('access_token');
    const savedUser = localStorage.getItem('user');
    if (token && savedUser) {
      setIsLoggedIn(true);
      setUser(JSON.parse(savedUser));
    }
  }, []);

  const handleFileUploaded = () => {
    // Refresh file list
    setRefreshKey(prev => prev + 1);
  };

  const handleFileDeleted = () => {
    // Can add additional logic if needed
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    setIsLoggedIn(false);
    setUser(null);
  };

  return (
    <div className="App">
      <header style={{ padding: '20px', background: '#282c34', color: 'white' }}>
        <h1>File Sharing Platform</h1>
        {isLoggedIn && user && (
          <div>
            <span>Welcome, {user.name}! </span>
            <button onClick={handleLogout} style={{ marginLeft: '10px' }}>
              Logout
            </button>
          </div>
        )}
      </header>

      <main>
        {!isLoggedIn ? (
          <div>
            <Login />
            <div style={{ textAlign: 'center', marginTop: '20px' }}>
              <p>Test Account: sans@sans.com / Test1234</p>
              <p style={{ fontSize: '12px', color: '#666' }}>
                Backend API: {import.meta.env.VITE_API_BASE_URL}
              </p>
            </div>
          </div>
        ) : (
          <div>
            <FileUpload onFileUploaded={handleFileUploaded} />
            <FileList key={refreshKey} onFileDeleted={handleFileDeleted} />
          </div>
        )}
      </main>

      <footer style={{
        textAlign: 'center',
        padding: '20px',
        marginTop: '50px',
        borderTop: '1px solid #ccc'
      }}>
        <p>File Sharing Platform - Built with FastAPI + React</p>
        <p style={{ fontSize: '12px' }}>
          Backend: <a href="http://localhost:8000/docs" target="_blank" rel="noopener noreferrer">
            API Docs
          </a>
        </p>
      </footer>
    </div>
  );
}

export default App;
