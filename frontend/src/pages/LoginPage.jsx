import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import FloatingEmbers from '../components/FloatingEmbers';
import { useAuth } from '../context/AuthContext';
import './LoginPage.css';

const ROLE_OPTIONS = [
  { id: 'student', label: 'Student', placeholder: 'Reg No or Email (e.g. 2024CSE001)' },
  { id: 'professor', label: 'Professor', placeholder: 'Emp ID or Email (e.g. PROF001)' },
  { id: 'admin', label: 'Admin', placeholder: 'Username or Email' },
];

export default function LoginPage() {
  const [role, setRole] = useState('student');
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const { login, loading } = useAuth();
  const navigate = useNavigate();

  const currentRole = ROLE_OPTIONS.find((r) => r.id === role);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const user = await login({ identifier: identifier.trim(), password, role });
      if (user.mustChangePassword) {
        navigate('/reset-password', { replace: true });
        return;
      }
      navigate(`/${user.role}/profile`, { replace: true });
    } catch (err) {
      setError(err.message || 'Login failed. Please check your credentials.');
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-vignette" />
      <FloatingEmbers count={22} color="var(--auth-primary)" />

      <div className="login-card">
        <div className="crown-glow">
          <i className="fa-solid fa-crown" aria-hidden="true" />
        </div>
        <h1 className="auth-title">CAMPUS CHANAKYA</h1>
        <p className="auth-subtitle">Intelligent Campus Management Portal</p>

        <div className="role-tabs" role="tablist" aria-label="Select portal role">
          {ROLE_OPTIONS.map((opt) => (
            <button
              key={opt.id}
              type="button"
              role="tab"
              aria-selected={role === opt.id}
              className={`role-tab ${role === opt.id ? 'active' : ''}`}
              onClick={() => {
                setRole(opt.id);
                setError('');
              }}
            >
              {opt.label}
            </button>
          ))}
        </div>

        <form className="auth-form" onSubmit={handleSubmit}>
          <div className="auth-field">
            <label htmlFor="identifier">Identifier</label>
            <input
              id="identifier"
              type="text"
              required
              autoComplete="username"
              placeholder={currentRole.placeholder}
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
            />
          </div>

          <div className="auth-field">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              required
              autoComplete="current-password"
              placeholder="Enter your password"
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
            {loading ? 'VERIFYING...' : 'ENTER PORTAL'}
          </button>
        </form>
      </div>
    </div>
  );
}
