import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import FloatingEmbers from '../components/FloatingEmbers';
import { useAuth } from '../context/AuthContext';
import './LoginPage.css';

export default function LoginPage() {
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [showForgotHint, setShowForgotHint] = useState(false);
  const { login, loading } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const user = await login({ identifier: identifier.trim(), password });
      if (user.mustChangePassword) {
        navigate('/reset-password', { replace: true });
        return;
      }
      navigate(`/${user.role}/profile`, { replace: true });
    } catch (err) {
      setError(err.message || 'Invalid login ID or password.');
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-vignette" />
      <FloatingEmbers count={22} color="var(--auth-primary)" />

      <div className="login-card">
        <h1 className="auth-title">
          CAMPUS
          <br />
          CHANAKYA
        </h1>
        <p className="auth-subtitle">Secure Academic Gateway</p>

        <form className="auth-form" onSubmit={handleSubmit}>
          <div className="auth-field">
            <label htmlFor="identifier">LOGIN ID</label>
            <input
              id="identifier"
              type="text"
              required
              autoComplete="username"
              placeholder="e.g. student.2025334"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
            />
          </div>

          <div className="auth-field">
            <label htmlFor="password">PASSWORD</label>
            <input
              id="password"
              type="password"
              required
              autoComplete="current-password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>

          {error && (
            <div className="auth-error" role="alert">
              {error}
            </div>
          )}

          <button type="submit" className="auth-submit" disabled={loading}>
            {loading ? 'Initializing...' : 'Initialize Portal'}
          </button>
        </form>

        <button
          type="button"
          className="forgot-link"
          onClick={() => setShowForgotHint((prev) => !prev)}
        >
          Forgot id?
        </button>

        {showForgotHint && (
          <p className="forgot-hint">
            Contact your department administrator to recover your Login ID or reset your password.
          </p>
        )}

        <div className="demo-bar" aria-label="Quick demo credentials">
          <span className="demo-label">Demo Fill:</span>
          <button
            type="button"
            className="demo-chip"
            onClick={() => {
              setIdentifier('2024CSE001');
              setPassword('Student!2026');
              setError('');
            }}
          >
            Student
          </button>
          <button
            type="button"
            className="demo-chip"
            onClick={() => {
              setIdentifier('PROF001');
              setPassword('Professor!2026');
              setError('');
            }}
          >
            Professor
          </button>
          <button
            type="button"
            className="demo-chip"
            onClick={() => {
              setIdentifier('admin');
              setPassword('ChanakyaAdmin!2026');
              setError('');
            }}
          >
            Admin
          </button>
        </div>
      </div>
    </div>
  );
}
