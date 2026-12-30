import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import './Dashboard.css';

export default function AdminProfessorsPage() {
  const [professors, setProfessors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    emp_id: '',
    name: '',
    email: '',
    password: 'Professor!2026',
    department: 'CSE',
  });
  const [msg, setMsg] = useState('');

  const loadProfessors = () => {
    setLoading(true);
    apiRequest('/admin/professors')
      .then((data) => setProfessors(Array.isArray(data) ? data : []))
      .catch(() => setProfessors([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadProfessors();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setMsg('');
    try {
      await apiRequest('/admin/professors', {
        method: 'POST',
        body: JSON.stringify(form),
      });
      setForm({ ...form, emp_id: '', name: '', email: '' });
      setMsg('Professor account created.');
      loadProfessors();
    } catch (err) {
      setMsg(err.message || 'Could not create professor.');
    }
  };

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/admin/professors/${id}`, { method: 'DELETE' });
      loadProfessors();
    } catch {
      // ignore
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-chalkboard-user dashboard-title-icon" aria-hidden="true" />
          <span>Faculty Management</span>
        </h1>
        <p className="dashboard-subtitle">Manage professor accounts and departments</p>
      </header>

      <div className="dashboard-main-grid">
        <section className="section-card">
          <h2 className="section-heading">Faculty Directory ({professors.length})</h2>
          {loading ? (
            <p className="item-meta">Loading faculty...</p>
          ) : professors.length === 0 ? (
            <p className="item-meta">No professors added yet.</p>
          ) : (
            professors.map((p) => (
              <div key={p.id} className="assignment-row">
                <div>
                  <div className="item-title">
                    {p.emp_id} — {p.name}
                  </div>
                  <div className="item-meta">
                    {p.email} • Department of {p.department}
                  </div>
                </div>
                <button
                  type="button"
                  className="status-pill status-urgent"
                  style={{ cursor: 'pointer' }}
                  onClick={() => handleDelete(p.id)}
                >
                  Remove
                </button>
              </div>
            ))
          )}
        </section>

        <aside className="section-card">
          <h2 className="section-heading">Add Faculty Member</h2>
          <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <input
              type="text"
              required
              placeholder="Employee ID (e.g. PROF003)"
              value={form.emp_id}
              onChange={(e) => setForm({ ...form, emp_id: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            />
            <input
              type="text"
              required
              placeholder="Full Name"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            />
            <input
              type="email"
              required
              placeholder="Email"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            />
            <input
              type="password"
              required
              minLength={8}
              placeholder="Initial Password (min 8 chars)"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            />
            <input
              type="text"
              required
              placeholder="Department (e.g. CSE)"
              value={form.department}
              onChange={(e) => setForm({ ...form, department: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            />
            {msg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{msg}</p>}
            <button type="submit" className="royal-btn">
              Add Faculty
            </button>
          </form>
        </aside>
      </div>
    </div>
  );
}
