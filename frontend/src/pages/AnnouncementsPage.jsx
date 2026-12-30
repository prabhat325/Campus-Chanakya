import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

const CATEGORIES = [
  'All',
  'Examination',
  'Placement',
  'Internship',
  'Scholarship',
  'Events',
  'Academic Deadlines',
  'Administration',
];

export default function AnnouncementsPage() {
  const { user } = useAuth();
  const canPublish = user?.role === 'admin' || user?.role === 'professor';
  const isAdmin = user?.role === 'admin';

  const [notices, setNotices] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    title: '',
    summary: '',
    category: 'Administration',
    urgency: 'normal',
    deadline: '',
  });
  const [statusMsg, setStatusMsg] = useState('');

  const loadNotices = (cat = selectedCategory) => {
    setLoading(true);
    const qs = cat && cat !== 'All' ? `?category=${encodeURIComponent(cat)}` : '';
    apiRequest(`/announcements${qs}`)
      .then((data) => setNotices(Array.isArray(data) ? data : []))
      .catch(() => setNotices([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadNotices(selectedCategory);
  }, [selectedCategory]);

  const handlePublish = async (e) => {
    e.preventDefault();
    setStatusMsg('');
    try {
      await apiRequest('/announcements', {
        method: 'POST',
        body: JSON.stringify({
          ...form,
          deadline: form.deadline.trim() || null,
        }),
      });
      setForm({ title: '', summary: '', category: 'Administration', urgency: 'normal', deadline: '' });
      setStatusMsg('Notice published.');
      loadNotices(selectedCategory);
    } catch (err) {
      setStatusMsg(err.message || 'Could not publish notice.');
    }
  };

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/announcements/${id}`, { method: 'DELETE' });
      loadNotices(selectedCategory);
    } catch {
      // ignore
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-scroll dashboard-title-icon" aria-hidden="true" />
          <span>Official Announcements</span>
        </h1>
        <p className="dashboard-subtitle">Campus decrees, circulars, and academic deadlines</p>
      </header>

      <div style={{ display: 'flex', justifyContent: 'center', gap: '8px', flexWrap: 'wrap', marginBottom: '20px' }}>
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            type="button"
            className={selectedCategory === cat ? 'royal-btn' : 'status-pill'}
            style={{ cursor: 'pointer' }}
            onClick={() => setSelectedCategory(cat)}
          >
            {cat}
          </button>
        ))}
      </div>

      <div className={canPublish ? 'dashboard-main-grid' : undefined}>
        <section className="section-card">
          <h2 className="section-heading">Notice Board</h2>
          {loading ? (
            <p className="item-meta">Loading notices...</p>
          ) : notices.length === 0 ? (
            <p className="item-meta">No notices in this category.</p>
          ) : (
            notices.map((n) => (
              <div key={n.id} className="notice-item">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '10px' }}>
                  <span className="notice-tag">
                    {n.category} {n.urgency !== 'normal' ? `• ${n.urgency.toUpperCase()}` : ''}
                  </span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    {n.deadline && (
                      <span className="status-pill status-urgent">Due {n.deadline}</span>
                    )}
                    {isAdmin && (
                      <button
                        type="button"
                        className="status-pill status-urgent"
                        style={{ cursor: 'pointer' }}
                        onClick={() => handleDelete(n.id)}
                      >
                        Delete
                      </button>
                    )}
                  </div>
                </div>
                <div className="item-title" style={{ marginTop: '4px' }}>
                  {n.title}
                </div>
                <div className="item-meta" style={{ marginTop: '4px' }}>
                  {n.summary}
                </div>
                <div className="item-meta" style={{ marginTop: '6px', fontSize: '0.75rem' }}>
                  Issued by {n.posted_by}
                </div>
              </div>
            ))
          )}
        </section>

        {canPublish && (
          <aside className="section-card">
            <h2 className="section-heading">Publish Official Notice</h2>
            <form onSubmit={handlePublish} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <input
                type="text"
                required
                placeholder="Notice Title"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
              <textarea
                required
                rows={4}
                placeholder="Notice summary..."
                value={form.summary}
                onChange={(e) => setForm({ ...form, summary: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
              <select
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              >
                {CATEGORIES.filter((c) => c !== 'All').map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <select
                  value={form.urgency}
                  onChange={(e) => setForm({ ...form, urgency: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                >
                  <option value="normal">Normal</option>
                  <option value="high">High</option>
                  <option value="urgent">Urgent</option>
                </select>
                <input
                  type="date"
                  value={form.deadline}
                  onChange={(e) => setForm({ ...form, deadline: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
              </div>
              {statusMsg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{statusMsg}</p>}
              <button type="submit" className="royal-btn">
                Publish Notice
              </button>
            </form>
          </aside>
        )}
      </div>
    </div>
  );
}
