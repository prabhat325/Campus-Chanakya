import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import './Dashboard.css';

export default function AdminStudentsPage() {
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    reg_no: '',
    name: '',
    email: '',
    password: 'Student!2026',
    branch: 'CSE',
    semester: 4,
    batch: 'A',
  });
  const [msg, setMsg] = useState('');

  const loadStudents = () => {
    setLoading(true);
    apiRequest('/admin/students')
      .then((data) => setStudents(Array.isArray(data) ? data : []))
      .catch(() => setStudents([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadStudents();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setMsg('');
    try {
      await apiRequest('/admin/students', {
        method: 'POST',
        body: JSON.stringify({ ...form, semester: Number(form.semester) }),
      });
      setForm({ ...form, reg_no: '', name: '', email: '' });
      setMsg('Student enrolled (forced password change enabled).');
      loadStudents();
    } catch (err) {
      setMsg(err.message || 'Could not enroll student.');
    }
  };

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/admin/students/${id}`, { method: 'DELETE' });
      loadStudents();
    } catch {
      // ignore
    }
  };

  const handleBulkCsv = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setMsg('');
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await apiRequest('/admin/students/bulk-csv', {
        method: 'POST',
        body: formData,
      });
      setMsg(`CSV import complete: ${res.inserted} enrolled, ${res.skipped} skipped.`);
      loadStudents();
    } catch (err) {
      setMsg(err.message || 'CSV upload failed.');
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-user-graduate dashboard-title-icon" aria-hidden="true" />
          <span>Student Management</span>
        </h1>
        <p className="dashboard-subtitle">Enroll students and manage academic batches</p>
      </header>

      <div className="dashboard-main-grid">
        <section className="section-card">
          <h2 className="section-heading">Enrolled Students ({students.length})</h2>
          {loading ? (
            <p className="item-meta">Loading students...</p>
          ) : students.length === 0 ? (
            <p className="item-meta">No students enrolled yet.</p>
          ) : (
            students.map((s) => (
              <div key={s.id} className="assignment-row">
                <div>
                  <div className="item-title">
                    {s.reg_no} — {s.name}
                  </div>
                  <div className="item-meta">
                    {s.email} • {s.branch} Sem {s.semester} (Batch {s.batch})
                  </div>
                </div>
                <button
                  type="button"
                  className="status-pill status-urgent"
                  style={{ cursor: 'pointer' }}
                  onClick={() => handleDelete(s.id)}
                >
                  Remove
                </button>
              </div>
            ))
          )}
        </section>

        <aside className="section-card">
          <div style={{ marginBottom: '18px', paddingBottom: '14px', borderBottom: '1px solid var(--border)' }}>
            <h2 className="section-heading">Bulk CSV Import</h2>
            <p className="item-meta" style={{ marginBottom: '8px' }}>
              Columns: <code>reg_no,name,email,branch,semester,batch</code>
            </p>
            <input type="file" accept=".csv" onChange={handleBulkCsv} style={{ fontSize: '0.82rem' }} />
          </div>

          <h2 className="section-heading">Enroll Student</h2>
          <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <input
              type="text"
              required
              placeholder="Registration No (e.g. 2024CSE010)"
              value={form.reg_no}
              onChange={(e) => setForm({ ...form, reg_no: e.target.value })}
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
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '8px' }}>
              <input
                type="text"
                required
                placeholder="Branch"
                value={form.branch}
                onChange={(e) => setForm({ ...form, branch: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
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
                type="text"
                required
                placeholder="Batch"
                value={form.batch}
                onChange={(e) => setForm({ ...form, batch: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
            </div>
            {msg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{msg}</p>}
            <button type="submit" className="royal-btn">
              Enroll Student
            </button>
          </form>
        </aside>
      </div>
    </div>
  );
}
