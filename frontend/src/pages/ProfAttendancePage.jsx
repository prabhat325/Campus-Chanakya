import { useEffect, useState } from 'react';
import { apiRequest, getStoredToken } from '../api/client';
import './Dashboard.css';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

export default function ProfAttendancePage() {
  const [slots, setSlots] = useState([]);
  const [report, setReport] = useState([]);
  const [selectedSlotId, setSelectedSlotId] = useState('');
  const [date, setDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [statuses, setStatuses] = useState({});
  const [message, setMessage] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const loadData = () => {
    Promise.all([apiRequest('/timetable'), apiRequest('/attendance/report')])
      .then(([ttData, repData]) => {
        const slotList = Array.isArray(ttData) ? ttData : [];
        const repList = Array.isArray(repData) ? repData : [];
        setSlots(slotList);
        setReport(repList);
        if (slotList.length > 0 && !selectedSlotId) {
          setSelectedSlotId(String(slotList[0].id));
        }
        const initial = {};
        repList.forEach((row) => {
          initial[row.student_id] = 'present';
        });
        setStatuses(initial);
      })
      .catch(() => {});
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleToggle = (studentId, value) => {
    setStatuses((prev) => ({ ...prev, [studentId]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedSlotId) return;
    setSubmitting(true);
    setMessage('');
    try {
      const uniqueStudentIds = [...new Set(report.map((r) => r.student_id))];
      const records = uniqueStudentIds.map((id) => ({
        student_id: id,
        status: statuses[id] || 'present',
      }));
      await apiRequest('/attendance/mark', {
        method: 'POST',
        body: JSON.stringify({
          timetable_id: Number(selectedSlotId),
          date,
          records,
        }),
      });
      setMessage('Attendance saved successfully.');
      loadData();
    } catch (err) {
      setMessage(err.message || 'Failed to save attendance.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleExportCsv = async () => {
    const token = getStoredToken();
    const res = await fetch(`${API_BASE}/attendance/export`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) return;
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'attendance_report.csv';
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-clipboard-check dashboard-title-icon" aria-hidden="true" />
          <span>Class Attendance &amp; Reports</span>
        </h1>
        <p className="dashboard-subtitle">Mark daily attendance and export class reports</p>
      </header>

      <div className="dashboard-main-grid">
        <section className="section-card">
          <h2 className="section-heading">Mark Attendance</h2>
          <form onSubmit={handleSubmit}>
            <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginBottom: '16px' }}>
              <select
                value={selectedSlotId}
                onChange={(e) => setSelectedSlotId(e.target.value)}
                style={{ padding: '8px 12px', borderRadius: '5px', border: '1px solid var(--border)', flex: 1 }}
              >
                {slots.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.subject_code} — {s.subject_name} ({s.day_of_week} {s.start_time})
                  </option>
                ))}
              </select>
              <input
                type="date"
                value={date}
                onChange={(e) => setDate(e.target.value)}
                style={{ padding: '8px 12px', borderRadius: '5px', border: '1px solid var(--border)' }}
              />
            </div>

            {report.length === 0 ? (
              <p className="item-meta">No students enrolled in your assigned classes yet.</p>
            ) : (
              report.map((row) => (
                <div key={`${row.student_id}-${row.subject_code}`} className="assignment-row">
                  <div>
                    <div className="item-title">{row.student_name}</div>
                    <div className="item-meta">
                      {row.reg_no} • {row.present}/{row.total} ({row.percentage}%)
                    </div>
                  </div>
                  <div style={{ display: 'flex', gap: '8px' }}>
                    <button
                      type="button"
                      className={`status-pill ${
                        (statuses[row.student_id] || 'present') === 'present' ? 'status-open' : ''
                      }`}
                      style={{ cursor: 'pointer' }}
                      onClick={() => handleToggle(row.student_id, 'present')}
                    >
                      Present
                    </button>
                    <button
                      type="button"
                      className={`status-pill ${
                        statuses[row.student_id] === 'absent' ? 'status-urgent' : ''
                      }`}
                      style={{ cursor: 'pointer' }}
                      onClick={() => handleToggle(row.student_id, 'absent')}
                    >
                      Absent
                    </button>
                  </div>
                </div>
              ))
            )}

            {message && (
              <p style={{ marginTop: '12px', fontSize: '0.88rem', color: 'var(--primary)' }}>
                {message}
              </p>
            )}

            <div style={{ marginTop: '16px', display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
              <button type="submit" className="royal-btn" disabled={submitting || !slots.length}>
                {submitting ? 'Saving...' : 'Save Attendance'}
              </button>
              <button type="button" className="royal-btn" onClick={handleExportCsv}>
                Export CSV
              </button>
            </div>
          </form>
        </section>

        <aside className="section-card">
          <h2 className="section-heading">Class Summary</h2>
          {report.length === 0 ? (
            <p className="item-meta">No attendance summary available.</p>
          ) : (
            report.map((row) => (
              <div key={`summary-${row.student_id}-${row.subject_code}`} className="notice-item">
                <div className="notice-tag">{row.reg_no}</div>
                <div className="item-title">{row.student_name}</div>
                <div className="item-meta">
                  {row.subject_code}: {row.present} / {row.total} ({row.percentage}%)
                </div>
              </div>
            ))
          )}
        </aside>
      </div>
    </div>
  );
}
