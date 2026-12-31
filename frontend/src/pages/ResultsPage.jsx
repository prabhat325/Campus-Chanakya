import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

export default function ResultsPage() {
  const { user } = useAuth();
  const isProf = user?.role === 'professor';

  const [studentData, setStudentData] = useState(null);
  const [classRows, setClassRows] = useState([]);
  const [loading, setLoading] = useState(true);

  // Professor form state
  const [form, setForm] = useState({
    student_id: 1,
    semester: 4,
    subject_code: 'CS401',
    subject_name: 'Machine Learning',
    internal_marks: 34,
    external_marks: 52,
    credits: 4,
  });
  const [msg, setMsg] = useState('');

  const loadResults = () => {
    setLoading(true);
    const endpoint = isProf ? '/results/class' : '/results/me';
    apiRequest(endpoint)
      .then((res) => {
        if (isProf) {
          setClassRows(Array.isArray(res) ? res : []);
        } else {
          setStudentData(res);
        }
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadResults();
  }, [isProf]);

  const handleSubmitMarks = async (e) => {
    e.preventDefault();
    setMsg('');
    try {
      await apiRequest('/results', {
        method: 'POST',
        body: JSON.stringify({
          semester: Number(form.semester),
          subject_code: form.subject_code.trim(),
          subject_name: form.subject_name.trim(),
          items: [
            {
              student_id: Number(form.student_id),
              internal_marks: Number(form.internal_marks),
              external_marks: Number(form.external_marks),
              credits: Number(form.credits),
            },
          ],
        }),
      });
      setMsg('Marks recorded and grade calculated.');
      loadResults();
    } catch (err) {
      setMsg(err.message || 'Could not save marks.');
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-chart-column dashboard-title-icon" aria-hidden="true" />
          <span>{isProf ? 'Examination Marks Entry' : 'Examination Results & Transcript'}</span>
        </h1>
        <p className="dashboard-subtitle">
          {isProf
            ? 'Enter internal and external marks with automated 10-point grading'
            : 'Semester-wise SGPA, CGPA, and subject grades'}
        </p>
      </header>

      {!isProf && (
        <>
          <section className="kpi-grid" style={{ gridTemplateColumns: 'repeat(3, minmax(0, 1fr))' }}>
            <div className="kpi-card">
              <div className="kpi-label">Cumulative GPA (CGPA)</div>
              <div className="kpi-value">{studentData?.cgpa ?? '0.00'}</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Total Credits Earned</div>
              <div className="kpi-value">{studentData?.total_credits ?? 0}</div>
            </div>
            <div className="kpi-card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <button type="button" className="royal-btn" onClick={() => window.print()}>
                Print / Export PDF
              </button>
            </div>
          </section>

          {loading ? (
            <div className="section-card">Loading transcript...</div>
          ) : !studentData?.semesters?.length ? (
            <div className="section-card">
              <p className="item-meta">No examination results published yet.</p>
            </div>
          ) : (
            <>
              <section className="section-card" style={{ marginBottom: '18px' }}>
                <h2 className="section-heading">SGPA Progression</h2>
                <div style={{ display: 'flex', alignItems: 'flex-end', gap: '20px', height: '130px', padding: '8px 12px' }}>
                  {studentData.semesters.map((sem) => {
                    const barHeight = Math.max(18, Math.round((sem.sgpa / 10) * 95));
                    return (
                      <div key={`bar-${sem.semester}`} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', flex: 1 }}>
                        <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--primary)', marginBottom: '4px' }}>
                          {sem.sgpa}
                        </span>
                        <div
                          style={{
                            width: '100%',
                            maxWidth: '56px',
                            height: `${barHeight}px`,
                            background: 'linear-gradient(180deg, var(--gold), var(--primary))',
                            borderRadius: '4px 4px 0 0',
                          }}
                        />
                        <span className="item-meta" style={{ marginTop: '6px' }}>
                          Sem {sem.semester}
                        </span>
                      </div>
                    );
                  })}
                </div>
              </section>

              {studentData.semesters.map((sem) => (
              <section key={sem.semester} className="section-card" style={{ marginBottom: '18px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                  <h2 className="section-heading" style={{ borderBottom: 'none', marginBottom: 0, paddingBottom: 0 }}>
                    Semester {sem.semester}
                  </h2>
                  <span className="status-pill status-open">SGPA: {sem.sgpa}</span>
                </div>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--border)', textAlign: 'left' }}>
                      <th style={{ padding: '8px 6px' }}>Code</th>
                      <th style={{ padding: '8px 6px' }}>Subject</th>
                      <th style={{ padding: '8px 6px' }}>Internal</th>
                      <th style={{ padding: '8px 6px' }}>External</th>
                      <th style={{ padding: '8px 6px' }}>Total</th>
                      <th style={{ padding: '8px 6px' }}>Grade</th>
                      <th style={{ padding: '8px 6px' }}>Credits</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sem.subjects.map((sub) => (
                      <tr key={sub.id} style={{ borderBottom: '1px solid rgba(180,160,130,0.3)' }}>
                        <td style={{ padding: '8px 6px', fontWeight: 600 }}>{sub.subject_code}</td>
                        <td style={{ padding: '8px 6px' }}>{sub.subject_name}</td>
                        <td style={{ padding: '8px 6px' }}>{sub.internal_marks}</td>
                        <td style={{ padding: '8px 6px' }}>{sub.external_marks}</td>
                        <td style={{ padding: '8px 6px' }}>{sub.total_marks}</td>
                        <td style={{ padding: '8px 6px', fontWeight: 700, color: 'var(--primary)' }}>
                          {sub.grade} ({sub.grade_points})
                        </td>
                        <td style={{ padding: '8px 6px' }}>{sub.credits}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </section>
            ))}
            </>
          )}
        </>
      )}

      {isProf && (
        <div className="dashboard-main-grid">
          <section className="section-card">
            <h2 className="section-heading">Recorded Class Results</h2>
            {loading ? (
              <p className="item-meta">Loading results...</p>
            ) : classRows.length === 0 ? (
              <p className="item-meta">No marks entered yet.</p>
            ) : (
              classRows.map((r) => (
                <div key={r.id} className="assignment-row">
                  <div>
                    <div className="item-title">
                      {r.reg_no} — {r.student_name}
                    </div>
                    <div className="item-meta">
                      Sem {r.semester} • {r.subject_code} ({r.subject_name}) • Total: {r.total_marks}/100
                    </div>
                  </div>
                  <span className="status-pill status-open">
                    {r.grade} ({r.grade_points})
                  </span>
                </div>
              ))
            )}
          </section>

          <aside className="section-card">
            <h2 className="section-heading">Enter Student Marks</h2>
            <form onSubmit={handleSubmitMarks} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <input
                  type="number"
                  min="1"
                  required
                  placeholder="Student ID"
                  value={form.student_id}
                  onChange={(e) => setForm({ ...form, student_id: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
                <input
                  type="number"
                  min="1"
                  max="10"
                  required
                  placeholder="Semester"
                  value={form.semester}
                  onChange={(e) => setForm({ ...form, semester: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
              </div>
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
                placeholder="Subject Name"
                value={form.subject_name}
                onChange={(e) => setForm({ ...form, subject_name: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '8px' }}>
                <input
                  type="number"
                  min="0"
                  max="40"
                  required
                  placeholder="Internal (0-40)"
                  value={form.internal_marks}
                  onChange={(e) => setForm({ ...form, internal_marks: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
                <input
                  type="number"
                  min="0"
                  max="60"
                  required
                  placeholder="External (0-60)"
                  value={form.external_marks}
                  onChange={(e) => setForm({ ...form, external_marks: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
                <input
                  type="number"
                  min="1"
                  max="6"
                  required
                  placeholder="Credits"
                  value={form.credits}
                  onChange={(e) => setForm({ ...form, credits: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
              </div>
              {msg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{msg}</p>}
              <button type="submit" className="royal-btn">
                Save Marks
              </button>
            </form>
          </aside>
        </div>
      )}
    </div>
  );
}
