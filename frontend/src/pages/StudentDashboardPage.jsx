import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

const SAMPLE_ASSIGNMENTS = [
  {
    id: 1,
    day: '18',
    month: 'JAN',
    title: 'Advanced Neural Networks - Research Paper',
    meta: 'Artificial Intelligence • Dr. Kautilya Sharma',
    status: '2 DAYS LEFT',
    urgent: true,
  },
  {
    id: 2,
    day: '21',
    month: 'JAN',
    title: 'Database Sharding Logic - Lab 04',
    meta: 'System Design • Dr. Aryabhata Verma',
    status: 'OPEN',
    urgent: false,
  },
];

const SAMPLE_NOTICES = [
  {
    id: 1,
    tag: 'EXAMS',
    title: 'Mid-Semester Examination Schedule released.',
    time: 'Posted 2 hours ago',
  },
  {
    id: 2,
    tag: 'PLACEMENT',
    title: 'Pre-Placement Talk: Google Cloud Architecture Team',
    time: 'Posted Yesterday',
  },
  {
    id: 3,
    tag: 'CAMPUS',
    title: 'Code Crafters Annual Hackathon registration is now open.',
    time: 'Posted 3 days ago',
  },
];

export default function StudentDashboardPage() {
  const { user } = useAuth();
  const [slots, setSlots] = useState([]);
  const [prediction, setPrediction] = useState(null);
  const [simAttendance, setSimAttendance] = useState(85);
  const [simInternals, setSimInternals] = useState(30);
  const [simResult, setSimResult] = useState(null);
  const [simLoading, setSimLoading] = useState(false);

  useEffect(() => {
    apiRequest('/timetable')
      .then((data) => setSlots(Array.isArray(data) ? data : []))
      .catch(() => setSlots([]));
    apiRequest('/student/prediction')
      .then((data) => setPrediction(data))
      .catch(() => setPrediction(null));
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
          <div className="kpi-value">8.92</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Attendance</div>
          <div className="kpi-value">94%</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Attendance Status</div>
          <div className="kpi-value">24 / 28</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Pending Assignments</div>
          <div className="kpi-value">#{SAMPLE_ASSIGNMENTS.length}</div>
        </div>
      </section>

      <div className="dashboard-main-grid">
        <div className="dashboard-left-col">
          <section className="section-card">
            <h2 className="section-heading">Recent Assignments</h2>
            {SAMPLE_ASSIGNMENTS.map((item) => (
              <div key={item.id} className="assignment-row">
                <div className="assignment-left">
                  <div className="date-badge">
                    {item.day}
                    <small>{item.month}</small>
                  </div>
                  <div>
                    <div className="item-title">{item.title}</div>
                    <div className="item-meta">{item.meta}</div>
                  </div>
                </div>
                <span className={`status-pill ${item.urgent ? 'status-urgent' : 'status-open'}`}>
                  {item.status}
                </span>
              </div>
            ))}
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
                  <span className="status-pill status-open">
                    {prediction.model_name} v{prediction.model_version}
                  </span>
                </div>
                <p className="item-meta" style={{ marginBottom: '10px' }}>
                  {prediction.message}
                </p>
                {prediction.factors?.map((f) => (
                  <div key={f.feature} className="assignment-row" style={{ padding: '8px 0' }}>
                    <div>
                      <div className="item-title" style={{ fontSize: '0.88rem' }}>{f.label}</div>
                      <div className="item-meta">Current value: {f.value}</div>
                    </div>
                    <span className={`status-pill ${f.direction === 'positive' ? 'status-open' : 'status-urgent'}`}>
                      {f.impact >= 0 ? `+${f.impact}` : f.impact}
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
          {SAMPLE_NOTICES.map((notice) => (
            <div key={notice.id} className="notice-item">
              <div className="notice-tag">{notice.tag}</div>
              <div className="item-title">{notice.title}</div>
              <div className="item-meta">{notice.time}</div>
            </div>
          ))}
        </aside>
      </div>
    </div>
  );
}
