import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import AssignmentPdfModal from '../components/AssignmentPdfModal';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

export default function StudentDashboardPage() {
  const { user } = useAuth();
  const [slots, setSlots] = useState([]);
  const [prediction, setPrediction] = useState(null);
  const [resultsSummary, setResultsSummary] = useState(null);
  const [attendanceSummary, setAttendanceSummary] = useState(null);
  const [assignments, setAssignments] = useState([]);
  const [notices, setNotices] = useState([]);
  const [simAttendance, setSimAttendance] = useState(85);
  const [simInternals, setSimInternals] = useState(30);
  const [simResult, setSimResult] = useState(null);
  const [simLoading, setSimLoading] = useState(false);
  const [activePdfAssignment, setActivePdfAssignment] = useState(null);

  useEffect(() => {
    apiRequest('/timetable')
      .then((data) => setSlots(Array.isArray(data) ? data : []))
      .catch(() => setSlots([]));
    apiRequest('/student/prediction')
      .then((data) => setPrediction(data))
      .catch(() => setPrediction(null));
    apiRequest('/results/me')
      .then((data) => setResultsSummary(data))
      .catch(() => setResultsSummary(null));
    apiRequest('/attendance/me?target_pct=75')
      .then((data) => setAttendanceSummary(data?.overall || null))
      .catch(() => setAttendanceSummary(null));
    apiRequest('/assignments')
      .then((data) => setAssignments(Array.isArray(data) ? data : []))
      .catch(() => setAssignments([]));
    apiRequest('/announcements')
      .then((data) => setNotices(Array.isArray(data) ? data.slice(0, 4) : []))
      .catch(() => setNotices([]));
  }, []);

  const handleSimulate = async () => {
    setSimLoading(true);
    try {
      const res = await apiRequest('/student/prediction/simulate', {
        method: 'POST',
        body: JSON.stringify({
          attendance_pct: simAttendance,
          internal_marks_avg: simInternals,
          assignment_on_time_rate: 0.9,
        }),
      });
      setSimResult(res);
    } catch {
      // ignore
    } finally {
      setSimLoading(false);
    }
  };

  const pendingCount = assignments.filter((a) => !a.my_submitted).length;

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-landmark dashboard-title-icon" aria-hidden="true" />
          <span>Student Dashboard</span>
          <i className="fa-solid fa-landmark dashboard-title-icon" aria-hidden="true" />
        </h1>
        <p className="dashboard-subtitle">Welcome back, {user?.name || 'Scholar'}</p>
      </header>

      <section className="kpi-grid" aria-label="Academic summary">
        <div className="kpi-card">
          <div className="kpi-label">Cumulative Performance Index</div>
          <div className="kpi-value">
            {resultsSummary ? resultsSummary.cgpa.toFixed(2) : '—'}
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Attendance</div>
          <div className="kpi-value">
            {attendanceSummary ? `${Math.round(attendanceSummary.percentage)}%` : '—'}
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Attendance Status</div>
          <div className="kpi-value">
            {attendanceSummary
              ? `${attendanceSummary.present} / ${attendanceSummary.total}`
              : '—'}
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Pending Assignments</div>
          <div className="kpi-value">#{pendingCount}</div>
        </div>
      </section>

      <div className="dashboard-main-grid">
        <div className="dashboard-left-col">
          <section className="section-card">
            <h2 className="section-heading">Recent Assignments</h2>
            {assignments.length === 0 ? (
              <p className="item-meta">No assignments posted yet.</p>
            ) : (
              assignments.slice(0, 4).map((item) => {
                const due = new Date(`${item.due_date}T00:00:00`);
                const day = Number.isNaN(due.getTime()) ? '--' : String(due.getDate()).padStart(2, '0');
                const month = Number.isNaN(due.getTime())
                  ? ''
                  : due.toLocaleString('en-US', { month: 'short' }).toUpperCase();
                const isOverdue = !item.my_submitted && item.due_date < new Date().toISOString().slice(0, 10);
                return (
                  <div
                    key={item.id}
                    className="assignment-row"
                    style={{ cursor: 'pointer' }}
                    onClick={() => setActivePdfAssignment(item)}
                    title="Click to open 5-question assignment PDF"
                  >
                    <div className="assignment-left">
                      <div className="date-badge">
                        {day}
                        <small>{month}</small>
                      </div>
                      <div>
                        <div className="item-title">{item.title}</div>
                        <div className="item-meta">
                          {item.subject_code}
                          {item.teacher_name ? ` • ${item.teacher_name}` : ''}
                        </div>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setActivePdfAssignment(item);
                      }}
                      className={`status-pill ${
                        item.my_submitted
                          ? 'status-open'
                          : isOverdue
                            ? 'status-urgent'
                            : 'status-open'
                      }`}
                      style={{ cursor: 'pointer' }}
                    >
                      {item.my_submitted ? 'SUBMITTED' : isOverdue ? 'OVERDUE' : 'OPEN'}
                    </button>
                  </div>
                );
              })
            )}
          </section>

          <section className="section-card">
            <h2 className="section-heading">Advisory SGPA Forecast</h2>
            {!prediction || prediction.status === 'insufficient_data' ? (
              <p className="item-meta">
                {prediction?.message || 'Not enough academic data yet to forecast SGPA.'}
              </p>
            ) : (
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                  <span className="kpi-value" style={{ fontSize: '1.6rem' }}>
                    {prediction.predicted_sgpa}
                  </span>
                </div>
                <p className="item-meta" style={{ marginBottom: '10px' }}>
                  Advisory forecast &amp; top contributing factors (SGPA points vs. average baseline):
                </p>
                {prediction.factors?.map((f) => (
                  <div key={f.feature} className="assignment-row" style={{ padding: '8px 0' }}>
                    <div>
                      <div className="item-title" style={{ fontSize: '0.88rem' }}>{f.label}</div>
                      <div className="item-meta">Current value: {f.value}</div>
                    </div>
                    <span className={`status-pill ${f.direction === 'positive' ? 'status-open' : 'status-urgent'}`}>
                      {f.impact >= 0 ? `+${f.impact}` : f.impact} SGPA
                    </span>
                  </div>
                ))}
              </div>
            )}

            <div
              style={{
                marginTop: '14px',
                paddingTop: '12px',
                borderTop: '1px solid var(--border)',
              }}
            >
              <div className="kpi-label" style={{ marginBottom: '8px' }}>
                What-If SGPA Simulator
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '10px' }}>
                <label className="item-meta" style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <span>Attendance: {simAttendance}%</span>
                  <input
                    type="range"
                    min="40"
                    max="100"
                    value={simAttendance}
                    onChange={(e) => setSimAttendance(Number(e.target.value))}
                  />
                </label>
                <label className="item-meta" style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <span>Internals: {simInternals}/40</span>
                  <input
                    type="range"
                    min="8"
                    max="40"
                    value={simInternals}
                    onChange={(e) => setSimInternals(Number(e.target.value))}
                  />
                </label>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px' }}>
                <button
                  type="button"
                  className="royal-btn"
                  style={{ padding: '6px 14px', fontSize: '0.8rem' }}
                  disabled={simLoading}
                  onClick={handleSimulate}
                >
                  {simLoading ? 'Simulating...' : 'Simulate SGPA'}
                </button>
                {simResult && (
                  <span className="status-pill status-open">
                    Simulated SGPA: {simResult.predicted_sgpa}
                  </span>
                )}
              </div>
            </div>
          </section>

          <section className="section-card">
            <h2 className="section-heading">Today&apos;s Schedule</h2>
            {slots.length === 0 ? (
              <p className="item-meta">No classes scheduled yet.</p>
            ) : (
              slots.map((slot) => (
                <div key={slot.id} className="schedule-slot">
                  <div className="schedule-time">
                    {slot.start_time} – {slot.end_time} ({slot.day_of_week})
                  </div>
                  <div className="item-title">
                    {slot.subject_code} — {slot.subject_name}
                  </div>
                  <div className="item-meta">
                    Room {slot.room} {slot.teacher_name ? `• ${slot.teacher_name}` : ''}
                  </div>
                </div>
              ))
            )}
          </section>
        </div>

        <aside className="section-card">
          <h2 className="section-heading">Official Announcements</h2>
          {notices.length === 0 ? (
            <p className="item-meta">No announcements posted yet.</p>
          ) : (
            notices.map((notice) => (
              <div key={notice.id} className="notice-item">
                <div className="notice-tag">{notice.category}</div>
                <div className="item-title">{notice.title}</div>
                <div className="item-meta">Issued by {notice.posted_by}</div>
              </div>
            ))
          )}
        </aside>
      </div>

      <AssignmentPdfModal
        assignment={activePdfAssignment}
        onClose={() => setActivePdfAssignment(null)}
      />
    </div>
  );
}
