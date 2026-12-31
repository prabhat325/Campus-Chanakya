import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiRequest } from '../api/client';
import FloatingEmbers from '../components/FloatingEmbers';
import { useAuth } from '../context/AuthContext';
import './LoginPage.css';

export default function LoginPage() {
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [showForgotHint, setShowForgotHint] = useState(false);
  const [supportIdentifier, setSupportIdentifier] = useState('');
  const [supportType, setSupportType] = useState('password_reset');
  const [supportMsg, setSupportMsg] = useState('');
  const [supportStatus, setSupportStatus] = useState('');
  const [supportSending, setSupportSending] = useState(false);
  const { login, loading } = useAuth();
  const navigate = useNavigate();

  const handleSupportSubmit = async (e) => {
    e.preventDefault();
    if (!supportIdentifier.trim()) return;
    setSupportSending(true);
    setSupportStatus('');
    try {
      const res = await apiRequest('/auth/support-request', {
        method: 'POST',
        body: JSON.stringify({
          identifier_or_email: supportIdentifier.trim(),
          request_type: supportType,
          message: supportMsg.trim(),
        }),
      });
      setSupportStatus(res.message || 'Request sent to administrator.');
      setSupportIdentifier('');
      setSupportMsg('');
    } catch (err) {
      setSupportStatus(err.message || 'Could not send request.');
    } finally {
      setSupportSending(false);
    }
  };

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
          onClick={() => {
            setShowForgotHint((prev) => !prev);
            setSupportStatus('');
          }}
        >
          Forgot id or password? Contact Admin
        </button>

        {showForgotHint && (
          <form
            onSubmit={handleSupportSubmit}
            style={{
              marginTop: '14px',
              padding: '12px',
              borderRadius: '4px',
              border: '1px solid var(--auth-border-gold)',
              background: 'rgba(12, 10, 7, 0.75)',
              display: 'flex',
              flexDirection: 'column',
              gap: '8px',
              textAlign: 'left',
            }}
          >
            <select
              value={supportType}
              onChange={(e) => setSupportType(e.target.value)}
              style={{
                padding: '7px 10px',
                background: 'rgba(12, 10, 7, 0.9)',
                border: '1px solid var(--auth-border-gold)',
                borderRadius: '4px',
                color: 'var(--auth-text-main)',
                fontSize: '0.82rem',
              }}
            >
              <option value="password_reset">Forgot Password (Request Reset)</option>
              <option value="forgot_id">Forgot Login ID</option>
            </select>
            <input
              type="text"
              required
              placeholder="Your Email or Reg/Emp ID"
              value={supportIdentifier}
              onChange={(e) => setSupportIdentifier(e.target.value)}
              style={{
                padding: '8px 10px',
                background: 'rgba(12, 10, 7, 0.9)',
                border: '1px solid var(--auth-border-gold)',
                borderRadius: '4px',
                color: 'var(--auth-text-main)',
                fontSize: '0.84rem',
              }}
            />
            <input
              type="text"
              placeholder="Optional note for Admin"
              value={supportMsg}
              onChange={(e) => setSupportMsg(e.target.value)}
              style={{
                padding: '8px 10px',
                background: 'rgba(12, 10, 7, 0.9)',
                border: '1px solid var(--auth-border-gold)',
                borderRadius: '4px',
                color: 'var(--auth-text-main)',
                fontSize: '0.84rem',
              }}
            />
            <button type="submit" className="demo-chip" disabled={supportSending} style={{ padding: '7px 10px' }}>
              {supportSending ? 'Sending...' : 'Send Request to Admin'}
            </button>
            {supportStatus && (
              <p className="forgot-hint" style={{ color: 'var(--auth-primary)', marginTop: 0 }}>
                {supportStatus}
              </p>
            )}
          </form>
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
