import { useEffect, useMemo, useState } from 'react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

export default function AssignmentsPage() {
  const { user } = useAuth();
  const isProf = user?.role === 'professor';

  const [assignments, setAssignments] = useState([]);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  // Student AI helper state
  const [activeHelpId, setActiveHelpId] = useState(null);
  const [helpMode, setHelpMode] = useState('plan');
  const [helpQuery, setHelpQuery] = useState('');
  const [helpResult, setHelpResult] = useState(null);
  const [helpLoading, setHelpLoading] = useState(false);

  // Professor create form state
  const [form, setForm] = useState({
    title: '',
    description: '',
    subject_code: 'CS401',
    branch: 'CSE',
    semester: 4,
    due_date: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10),
  });
  const [formMsg, setFormMsg] = useState('');

  const loadAssignments = () => {
    setLoading(true);
    apiRequest('/assignments')
      .then((data) => setAssignments(Array.isArray(data) ? data : []))
      .catch(() => setAssignments([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadAssignments();
  }, []);

  const filtered = useMemo(() => {
    const today = new Date().toISOString().slice(0, 10);
    if (filter === 'overdue') return assignments.filter((a) => a.due_date < today);
    if (filter === 'upcoming') return assignments.filter((a) => a.due_date >= today);
    return assignments;
  }, [assignments, filter]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setFormMsg('');
    try {
      await apiRequest('/assignments', {
        method: 'POST',
        body: JSON.stringify({ ...form, semester: Number(form.semester) }),
      });
      setForm({ ...form, title: '', description: '' });
      setFormMsg('Assignment published.');
      loadAssignments();
    } catch (err) {
      setFormMsg(err.message || 'Could not publish assignment.');
    }
  };

  const handleAskHelper = async (assignmentId) => {
    if (!helpQuery.trim()) return;
    setHelpLoading(true);
    setHelpResult(null);
    try {
      const res = await apiRequest(`/assignments/${assignmentId}/help`, {
        method: 'POST',
        body: JSON.stringify({ query: helpQuery.trim(), mode: helpMode }),
      });
      setHelpResult(res);
    } catch (err) {
      setHelpResult({ response: err.message || 'Helper unavailable.', source: 'error' });
    } finally {
      setHelpLoading(false);
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-book-open dashboard-title-icon" aria-hidden="true" />
          <span>{isProf ? 'Manage Assignments' : 'Assignments'}</span>
        </h1>
        <p className="dashboard-subtitle">
          {isProf
            ? 'Publish coursework and track class deadlines'
            : 'Track deadlines and use the AI Study Helper'}
        </p>
      </header>

      <div style={{ display: 'flex', justifyContent: 'center', gap: '10px', marginBottom: '20px' }}>
        {['all', 'upcoming', 'overdue'].map((tab) => (
          <button
            key={tab}
            type="button"
            className={filter === tab ? 'royal-btn' : 'status-pill'}
            style={{ cursor: 'pointer', textTransform: 'uppercase' }}
            onClick={() => setFilter(tab)}
          >
            {tab}
          </button>
        ))}
      </div>

      <div className={isProf ? 'dashboard-main-grid' : undefined}>
        <section className="section-card">
          <h2 className="section-heading">Coursework List</h2>
          {loading ? (
            <p className="item-meta">Loading assignments...</p>
          ) : filtered.length === 0 ? (
            <p className="item-meta">No assignments match this filter.</p>
          ) : (
            filtered.map((item) => {
              const isOverdue = item.due_date < new Date().toISOString().slice(0, 10);
              return (
                <div key={item.id} className="assignment-row" style={{ flexDirection: 'column', alignItems: 'stretch' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px' }}>
                    <div>
                      <div className="item-title">
                        [{item.subject_code}] {item.title}
                      </div>
                      <div className="item-meta">
                        {item.description} • Due {item.due_date}
                        {item.teacher_name ? ` • ${item.teacher_name}` : ''}
                      </div>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span className={`status-pill ${isOverdue ? 'status-urgent' : 'status-open'}`}>
                        {isOverdue ? 'Overdue' : 'Open'}
                      </span>
                      {!isProf && (
                        <button
                          type="button"
                          className="royal-btn"
                          style={{ padding: '5px 10px', fontSize: '0.75rem' }}
                          onClick={() => {
                            setActiveHelpId(activeHelpId === item.id ? null : item.id);
                            setHelpResult(null);
                          }}
                        >
                          AI Helper
                        </button>
                      )}
                    </div>
                  </div>

                  {!isProf && activeHelpId === item.id && (
                    <div
                      style={{
                        marginTop: '12px',
                        padding: '12px',
                        background: 'rgba(245, 240, 228, 0.8)',
                        border: '1px solid var(--border)',
                        borderRadius: '6px',
                      }}
                    >
                      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '8px' }}>
                        <select
                          value={helpMode}
                          onChange={(e) => setHelpMode(e.target.value)}
                          style={{ padding: '6px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                        >
                          <option value="plan">Study Plan</option>
                          <option value="explain">Explain Concepts</option>
                        </select>
                        <input
                          type="text"
                          placeholder="Ask a question about this assignment..."
                          value={helpQuery}
                          onChange={(e) => setHelpQuery(e.target.value)}
                          style={{
                            flex: 1,
                            minWidth: '200px',
                            padding: '6px 10px',
                            borderRadius: '4px',
                            border: '1px solid var(--border)',
                          }}
                        />
                        <button
                          type="button"
                          className="royal-btn"
                          style={{ padding: '6px 14px', fontSize: '0.8rem' }}
                          disabled={helpLoading}
                          onClick={() => handleAskHelper(item.id)}
                        >
                          {helpLoading ? 'Thinking...' : 'Ask'}
                        </button>
                      </div>
                      {helpResult && (
                        <pre
                          style={{
                            whiteSpace: 'pre-wrap',
                            fontFamily: 'Lora, Georgia, serif',
                            fontSize: '0.86rem',
                            lineHeight: 1.5,
                          }}
                        >
                          {helpResult.response}
                        </pre>
                      )}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </section>

        {isProf && (
          <aside className="section-card">
            <h2 className="section-heading">Publish Assignment</h2>
            <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <input
                type="text"
                required
                placeholder="Assignment Title"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
              <textarea
                required
                rows={3}
                placeholder="Instructions & deliverables"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <input
                  type="text"
                  required
                  placeholder="Subject Code"
                  value={form.subject_code}
                  onChange={(e) => setForm({ ...form, subject_code: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
                <input
                  type="text"
                  required
                  placeholder="Branch"
                  value={form.branch}
                  onChange={(e) => setForm({ ...form, branch: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <input
                  type="number"
                  min="1"
                  max="10"
                  required
                  value={form.semester}
                  onChange={(e) => setForm({ ...form, semester: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
                <input
                  type="date"
                  required
                  value={form.due_date}
                  onChange={(e) => setForm({ ...form, due_date: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
              </div>
              {formMsg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{formMsg}</p>}
              <button type="submit" className="royal-btn">
                Publish Assignment
              </button>
            </form>
          </aside>
        )}
      </div>
    </div>
  );
}
