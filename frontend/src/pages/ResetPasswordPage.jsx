import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import FloatingEmbers from '../components/FloatingEmbers';
import { useAuth } from '../context/AuthContext';
import './LoginPage.css';

export default function ResetPasswordPage() {
  const { user, isAuthenticated, changePassword, loading, logout } = useAuth();
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  if (!isAuthenticated || !user) {
    return <Navigate to="/login" replace />;
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (newPassword.length < 8) {
      setError('New password must be at least 8 characters long.');
      return;
    }
    if (newPassword !== confirmPassword) {
      setError('New passwords do not match.');
      return;
    }

    try {
      await changePassword({ currentPassword, newPassword });
      navigate(`/${user.role}/profile`, { replace: true });
    } catch (err) {
      setError(err.message || 'Could not update password.');
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-vignette" />
      <FloatingEmbers count={16} color="var(--auth-primary)" />

      <div className="login-card">
        <div className="crown-glow">
          <i className="fa-solid fa-key" aria-hidden="true" />
        </div>
        <h1 className="auth-title">SET NEW PASSWORD</h1>
        <p className="auth-subtitle">
          {user.mustChangePassword
            ? 'First-time login requires changing your default password.'
            : 'Update your account password.'}
        </p>

        <form className="auth-form" onSubmit={handleSubmit}>
          <div className="auth-field">
            <label htmlFor="current-password">Current Password</label>
            <input
              id="current-password"
              type="password"
              required
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
            />
          </div>

          <div className="auth-field">
            <label htmlFor="new-password">New Password (min 8 chars)</label>
            <input
              id="new-password"
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
            />
          </div>

          <div className="auth-field">
            <label htmlFor="confirm-password">Confirm New Password</label>
            <input
              id="confirm-password"
              type="password"
              required
              minLength={8}
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
            />
          </div>

          {error && (
            <div className="auth-error" role="alert">
              {error}
            </div>
          )}

          <button type="submit" className="auth-submit" disabled={loading}>
            {loading ? 'UPDATING...' : 'UPDATE PASSWORD'}
          </button>

          <button
            type="button"
            className="role-tab"
            onClick={() => {
              logout();
              navigate('/login');
            }}
          >
            Back to Login
          </button>
        </form>
      </div>
    </div>
  );
}
