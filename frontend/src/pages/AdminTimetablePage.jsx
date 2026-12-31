import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import './Dashboard.css';

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

export default function AdminTimetablePage() {
  const [slots, setSlots] = useState([]);
  const [professors, setProfessors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    day_of_week: 'Monday',
    start_time: '10:00',
    end_time: '11:00',
    subject_code: '',
    subject_name: '',
    slot_type: 'lecture',
    room: 'LH-102',
    branch: 'CSE',
    semester: 4,
    batch: 'A',
    teacher_id: '',
  });
  const [msg, setMsg] = useState('');
  const [draftResult, setDraftResult] = useState(null);
  const [optimizing, setOptimizing] = useState(false);

  const handleGenerateDraft = async () => {
    setOptimizing(true);
    setMsg('');
    try {
      const sampleCourses = [
        {
          subject_code: 'CS401',
          subject_name: 'Machine Learning',
          slot_type: 'lecture',
          branch: form.branch,
          semester: Number(form.semester),
          batch: form.batch,
          teacher_id: professors[0]?.id ?? null,
        },
        {
          subject_code: 'CS402',
          subject_name: 'Operating Systems',
          slot_type: 'lecture',
          branch: form.branch,
          semester: Number(form.semester),
          batch: form.batch,
          teacher_id: professors[1]?.id ?? professors[0]?.id ?? null,
        },
        {
          subject_code: 'CS405L',
          subject_name: 'ML & Systems Lab',
          slot_type: 'lab',
          branch: form.branch,
          semester: Number(form.semester),
          batch: form.batch,
          teacher_id: professors[0]?.id ?? null,
        },
      ];
      const res = await apiRequest('/admin/timetable/generate', {
        method: 'POST',
        body: JSON.stringify({ courses: sampleCourses, generations: 60 }),
      });
      setDraftResult(res);
    } catch (err) {
      setMsg(err.message || 'Could not generate draft timetable.');
    } finally {
      setOptimizing(false);
    }
  };

  const handleApproveDraft = async () => {
    if (!draftResult?.draft?.length) return;
    try {
      await apiRequest('/admin/timetable/approve', {
        method: 'POST',
        body: JSON.stringify({ slots: draftResult.draft, replace_existing: false }),
      });
      setDraftResult(null);
      setMsg('Draft timetable approved and published!');
      loadAll();
    } catch (err) {
      setMsg(err.message || 'Could not approve draft.');
    }
  };

  const loadAll = () => {
    setLoading(true);
    Promise.all([apiRequest('/timetable'), apiRequest('/admin/professors')])
      .then(([tt, profs]) => {
        setSlots(Array.isArray(tt) ? tt : []);
        setProfessors(Array.isArray(profs) ? profs : []);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setMsg('');
    try {
      await apiRequest('/timetable', {
        method: 'POST',
        body: JSON.stringify({
          ...form,
          semester: Number(form.semester),
          teacher_id: form.teacher_id ? Number(form.teacher_id) : null,
        }),
      });
      setForm({ ...form, subject_code: '', subject_name: '' });
      setMsg('Timetable slot added.');
      loadAll();
    } catch (err) {
      setMsg(err.message || 'Could not add slot.');
    }
  };

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/timetable/${id}`, { method: 'DELETE' });
      loadAll();
    } catch {
      // ignore
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-calendar-days dashboard-title-icon" aria-hidden="true" />
          <span>Timetable Management</span>
        </h1>
        <p className="dashboard-subtitle">Manage class schedules, rooms, and faculty assignments</p>
      </header>

      <div className="dashboard-main-grid">
        <section className="section-card">
          <h2 className="section-heading">Scheduled Slots ({slots.length})</h2>
          {loading ? (
            <p className="item-meta">Loading timetable...</p>
          ) : slots.length === 0 ? (
            <p className="item-meta">No timetable slots configured.</p>
          ) : (
            slots.map((s) => (
              <div key={s.id} className="assignment-row">
                <div>
                  <div className="item-title">
                    {s.day_of_week} {s.start_time}–{s.end_time} • {s.subject_code} ({s.subject_name})
                  </div>
                  <div className="item-meta">
                    {s.branch} Sem {s.semester} Batch {s.batch} • Room {s.room} •{' '}
                    {s.slot_type.toUpperCase()}
                    {s.teacher_name ? ` • ${s.teacher_name}` : ''}
                  </div>
                </div>
                <button
                  type="button"
                  className="status-pill status-urgent"
                  style={{ cursor: 'pointer' }}
                  onClick={() => handleDelete(s.id)}
                >
                  Delete
                </button>
              </div>
            ))
          )}
        </section>

        <aside className="section-card">
          <div style={{ marginBottom: '22px' }}>
            <h2 className="section-heading">AI Timetable Optimiser (F7)</h2>
            <p className="item-meta" style={{ marginBottom: '10px' }}>
              Generate a clash-free draft schedule using the Genetic Algorithm, then review and approve.
            </p>
            <button
              type="button"
              className="royal-btn"
              style={{ width: '100%' }}
              disabled={optimizing}
              onClick={handleGenerateDraft}
            >
              {optimizing ? 'Optimising...' : 'Generate Draft Timetable'}
            </button>

            {draftResult && (
              <div
                style={{
                  marginTop: '12px',
                  padding: '10px',
                  border: '1px solid var(--gold)',
                  borderRadius: '6px',
                  background: 'rgba(245, 240, 228, 0.85)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                  <span className="notice-tag">
                    Draft ({draftResult.draft.length} slots)
                  </span>
                  <span className={`status-pill ${draftResult.clashes === 0 ? 'status-open' : 'status-urgent'}`}>
                    {draftResult.clashes} Clashes
                  </span>
                </div>
                {draftResult.draft.map((slot, idx) => (
                  <div key={idx} className="item-meta" style={{ marginBottom: '4px' }}>
                    {slot.day_of_week} {slot.start_time} • {slot.subject_code} ({slot.room})
                  </div>
                ))}
                <button
                  type="button"
                  className="royal-btn"
                  style={{ width: '100%', marginTop: '10px' }}
                  onClick={handleApproveDraft}
                >
                  Approve &amp; Publish Draft
                </button>
              </div>
            )}
          </div>

          <h2 className="section-heading">Add Timetable Slot</h2>
          <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <select
              value={form.day_of_week}
              onChange={(e) => setForm({ ...form, day_of_week: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            >
              {DAYS.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
              <input
                type="text"
                required
                placeholder="Start (09:00)"
                value={form.start_time}
                onChange={(e) => setForm({ ...form, start_time: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
              <input
                type="text"
                required
                placeholder="End (10:00)"
                value={form.end_time}
                onChange={(e) => setForm({ ...form, end_time: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '8px' }}>
              <input
                type="text"
                required
                placeholder="Code"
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
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
              <select
                value={form.slot_type}
                onChange={(e) => setForm({ ...form, slot_type: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              >
                <option value="lecture">Lecture</option>
                <option value="lab">Lab</option>
                <option value="break">Break</option>
              </select>
              <input
                type="text"
                required
                placeholder="Room"
                value={form.room}
                onChange={(e) => setForm({ ...form, room: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
            </div>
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
            <select
              value={form.teacher_id}
              onChange={(e) => setForm({ ...form, teacher_id: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            >
              <option value="">Unassigned Faculty</option>
              {professors.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.emp_id} — {p.name}
                </option>
              ))}
            </select>
            {msg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{msg}</p>}
            <button type="submit" className="royal-btn">
              Add Slot
            </button>
          </form>
        </aside>
      </div>
    </div>
  );
}
