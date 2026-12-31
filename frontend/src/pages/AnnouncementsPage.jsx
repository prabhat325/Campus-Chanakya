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
  const [analysisInfo, setAnalysisInfo] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);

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

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setAnalyzing(true);
    setStatusMsg('');
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await apiRequest('/announcements/upload', {
        method: 'POST',
        body: formData,
      });
      setForm((prev) => ({
        ...prev,
        title: prev.title || file.name.replace(/\.[^.]+$/, ''),
        summary: res.extracted_text || prev.summary,
        category: res.category || prev.category,
        urgency: res.urgency || prev.urgency,
        deadline: res.deadline || prev.deadline,
      }));
      setAnalysisInfo(res);
      setStatusMsg(`Extracted via ${res.extractor}. Review fields and publish.`);
    } catch (err) {
      setStatusMsg(err.message || 'File upload failed.');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleAnalyze = async () => {
    const draft = `${form.title} ${form.summary}`.trim();
    if (draft.length < 5) {
      setStatusMsg('Enter a title or summary first to auto-analyze.');
      return;
    }
    setAnalyzing(true);
    setStatusMsg('');
    try {
      const res = await apiRequest('/announcements/analyze', {
        method: 'POST',
        body: JSON.stringify({ text: draft }),
      });
      setForm((prev) => ({
        ...prev,
        category: res.category || prev.category,
        urgency: res.urgency || prev.urgency,
        deadline: res.deadline || prev.deadline,
      }));
      setAnalysisInfo(res);
    } catch (err) {
      setStatusMsg(err.message || 'Auto-analysis failed.');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleCategoryCorrection = async (id, newCategory) => {
    try {
      const updated = await apiRequest(`/announcements/${id}`, {
        method: 'PUT',
        body: JSON.stringify({ category: newCategory }),
      });
      setNotices((prev) => prev.map((n) => (n.id === id ? updated : n)));
    } catch {
      // ignore
    }
  };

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
      setAnalysisInfo(null);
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
                      <>
                        <select
                          aria-label={`Correct category for ${n.title}`}
                          value={n.category}
                          onChange={(e) => handleCategoryCorrection(n.id, e.target.value)}
                          style={{ padding: '3px 6px', borderRadius: '4px', border: '1px solid var(--border)', fontSize: '0.75rem' }}
                        >
                          {CATEGORIES.filter((c) => c !== 'All').map((c) => (
                            <option key={c} value={c}>
                              {c}
                            </option>
                          ))}
                        </select>
                        <button
                          type="button"
                          className="status-pill status-urgent"
                          style={{ cursor: 'pointer' }}
                          onClick={() => handleDelete(n.id)}
                        >
                          Delete
                        </button>
                      </>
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
              <label className="item-meta" style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                <span>Upload Notice File (PDF, Image, or TXT for OCR &amp; Auto-Fill)</span>
                <input
                  type="file"
                  accept=".txt,.md,.pdf,.png,.jpg,.jpeg,.webp"
                  onChange={handleFileUpload}
                  style={{ fontSize: '0.8rem' }}
                />
              </label>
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
              {analysisInfo && (
                <div
                  style={{
                    padding: '8px 10px',
                    borderRadius: '4px',
                    border: '1px solid var(--gold)',
                    background: 'rgba(245, 240, 228, 0.85)',
                    fontSize: '0.8rem',
                  }}
                >
                  <div>
                    Detected: <strong>{analysisInfo.category}</strong> ({Math.round(analysisInfo.confidence * 100)}%)
                  </div>
                  {analysisInfo.duplicates?.length > 0 && (
                    <div style={{ color: 'var(--decree)', marginTop: '4px' }}>
                      Possible duplicate of #{analysisInfo.duplicates[0].id}: &ldquo;
                      {analysisInfo.duplicates[0].title}&rdquo; (
                      {Math.round(analysisInfo.duplicates[0].similarity * 100)}% match)
                    </div>
                  )}
                </div>
              )}
              {statusMsg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{statusMsg}</p>}
              <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                <button
                  type="button"
                  className="status-pill status-open"
                  style={{ cursor: 'pointer', padding: '8px 12px' }}
                  disabled={analyzing}
                  onClick={handleAnalyze}
                >
                  {analyzing ? 'Analyzing...' : 'Auto-Analyze Draft'}
                </button>
                <button type="submit" className="royal-btn" style={{ flex: 1 }}>
                  Publish Notice
                </button>
              </div>
            </form>
          </aside>
        )}
      </div>
    </div>
  );
}
