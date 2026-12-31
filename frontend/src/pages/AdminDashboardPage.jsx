import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

const PORTAL_CARDS = [
  { title: 'Student Management', desc: 'Enroll students, update batches, reset passwords.', to: '/admin/students', icon: 'fa-user-graduate' },
  { title: 'Faculty Management', desc: 'Manage professor accounts and departments.', to: '/admin/professors', icon: 'fa-chalkboard-user' },
  { title: 'Timetable Management', desc: 'Create, inspect, and optimise class schedules.', to: '/admin/timetable', icon: 'fa-calendar-days' },
  { title: 'Notice Management', desc: 'Publish official circulars and OCR notices.', to: '/admin/announcements', icon: 'fa-scroll' },
  { title: 'Feed Moderation', desc: 'Review flagged posts and community safety.', to: '/admin/feed', icon: 'fa-shield-halved' },
];

export default function AdminDashboardPage() {
  const { user } = useAuth();
  const [supportQueue, setSupportQueue] = useState([]);
  const [supportFeedback, setSupportFeedback] = useState('');

  const loadSupportQueue = () => {
    apiRequest('/admin/support-requests')
      .then((data) => setSupportQueue(Array.isArray(data) ? data : []))
      .catch(() => setSupportQueue([]));
  };

  useEffect(() => {
    loadSupportQueue();
  }, []);

  const handleResolve = async (id, resetPassword) => {
    setSupportFeedback('');
    try {
      const res = await apiRequest(`/admin/support-requests/${id}/resolve`, {
        method: 'POST',
        body: JSON.stringify({ reset_password: resetPassword }),
      });
      setSupportFeedback(res.message || 'Resolved.');
      loadSupportQueue();
    } catch (err) {
      setSupportFeedback(err.message || 'Could not resolve request.');
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-crown dashboard-title-icon" aria-hidden="true" />
          <span>Admin Command Center</span>
          <i className="fa-solid fa-crown dashboard-title-icon" aria-hidden="true" />
        </h1>
        <p className="dashboard-subtitle">Welcome back, {user?.name || 'Administrator'}</p>
      </header>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
          gap: '18px',
          marginBottom: '24px',
        }}
      >
        {PORTAL_CARDS.map((card) => (
          <Link
            key={card.to}
            to={card.to}
            className="section-card"
            style={{ textDecoration: 'none', color: 'inherit', display: 'block' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '10px' }}>
              <i
                className={`fa-solid ${card.icon}`}
                style={{ fontSize: '1.25rem', color: 'var(--gold)' }}
                aria-hidden="true"
              />
              <h2 className="font-royal" style={{ fontSize: '1.05rem', color: 'var(--primary)' }}>
                {card.title}
              </h2>
            </div>
            <p className="item-meta">{card.desc}</p>
          </Link>
        ))}
      </div>

      <section className="section-card">
        {(() => {
          const pendingSupport = supportQueue.filter((req) => req.status === 'pending');
          return (
            <>
              <h2 className="section-heading">Login &amp; Password Support Queue ({pendingSupport.length})</h2>
              {supportFeedback && (
                <p className="item-meta" style={{ color: 'var(--primary)', marginBottom: '10px' }}>
                  {supportFeedback}
                </p>
              )}
              {pendingSupport.length === 0 ? (
                <p className="item-meta">No pending login or password recovery requests.</p>
              ) : (
                pendingSupport.map((req) => (
                  <div key={req.id} className="assignment-row">
                    <div>
                      <div className="item-title">
                        {req.identifier_or_email} •{' '}
                        <span style={{ fontSize: '0.8rem', color: 'var(--gold)' }}>
                          {req.request_type === 'forgot_id' ? 'Forgot ID' : 'Password Reset'}
                        </span>
                      </div>
                      <div className="item-meta">
                        {req.message || 'No additional note'} • Status: {req.status.toUpperCase()}
                      </div>
                    </div>
                    <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                      <button
                        type="button"
                        className="royal-btn"
                        style={{ padding: '6px 12px', fontSize: '0.78rem' }}
                        onClick={() => handleResolve(req.id, true)}
                      >
                        Reset Password &amp; Resolve
                      </button>
                      <button
                        type="button"
                        className="status-pill status-open"
                        style={{ cursor: 'pointer' }}
                        onClick={() => handleResolve(req.id, false)}
                      >
                        Mark Resolved
                      </button>
                    </div>
                  </div>
                ))
              )}
            </>
          );
        })()}
      </section>
    </div>
  );
}
