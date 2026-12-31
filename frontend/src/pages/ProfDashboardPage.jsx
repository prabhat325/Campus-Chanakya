import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

export default function ProfDashboardPage() {
  const { user } = useAuth();
  const [slots, setSlots] = useState([]);
  const [riskData, setRiskData] = useState(null);

  useEffect(() => {
    apiRequest('/timetable')
      .then((data) => setSlots(Array.isArray(data) ? data : []))
      .catch(() => setSlots([]));
    apiRequest('/professor/risk')
      .then((data) => setRiskData(data))
      .catch(() => setRiskData(null));
  }, []);

  const flaggedCount =
    riskData?.students?.filter((s) => s.risk_level === 'High' || s.risk_level === 'Medium').length ?? 0;

  const riskCounts = {
    Low: riskData?.students?.filter((s) => s.risk_level === 'Low').length ?? 0,
    Medium: riskData?.students?.filter((s) => s.risk_level === 'Medium').length ?? 0,
    High: riskData?.students?.filter((s) => s.risk_level === 'High').length ?? 0,
  };
  const totalRiskStudents = Math.max(1, riskCounts.Low + riskCounts.Medium + riskCounts.High);

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-chalkboard-user dashboard-title-icon" aria-hidden="true" />
          <span>Professor Dashboard</span>
          <i className="fa-solid fa-chalkboard-user dashboard-title-icon" aria-hidden="true" />
        </h1>
        <p className="dashboard-subtitle">Welcome back, {user?.name || 'Professor'}</p>
      </header>

      <section className="kpi-grid" aria-label="Faculty summary">
        <div className="kpi-card">
          <div className="kpi-label">Assigned Classes</div>
          <div className="kpi-value">{slots.length}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Active Assignments</div>
          <div className="kpi-value">4</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Pending Grading</div>
          <div className="kpi-value">18</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Students at Risk</div>
          <div className="kpi-value">{flaggedCount}</div>
        </div>
      </section>

      <div className="dashboard-main-grid">
        <section className="section-card">
          <h2 className="section-heading">Assigned Teaching Schedule</h2>
          {slots.length === 0 ? (
            <p className="item-meta">No classes assigned yet.</p>
          ) : (
            slots.map((slot) => (
              <div key={slot.id} className="schedule-slot">
                <div className="schedule-time">
                  {slot.day_of_week} • {slot.start_time} – {slot.end_time}
                </div>
                <div className="item-title">
                  {slot.subject_code} — {slot.subject_name}
                </div>
                <div className="item-meta">
                  {slot.branch} Sem {slot.semester} (Batch {slot.batch}) • Room {slot.room}
                </div>
              </div>
            ))
          )}
        </section>

        <aside className="section-card">
          <h2 className="section-heading">Academic Risk Support (Advisory)</h2>
          {riskData?.students?.length > 0 && (
            <div style={{ marginBottom: '14px' }}>
              <div style={{ display: 'flex', height: '10px', borderRadius: '999px', overflow: 'hidden', background: 'var(--muted)' }}>
                <div style={{ width: `${(riskCounts.Low / totalRiskStudents) * 100}%`, background: 'var(--public-notice)' }} />
                <div style={{ width: `${(riskCounts.Medium / totalRiskStudents) * 100}%`, background: 'var(--gold)' }} />
                <div style={{ width: `${(riskCounts.High / totalRiskStudents) * 100}%`, background: 'var(--decree)' }} />
              </div>
              <div className="item-meta" style={{ marginTop: '6px', display: 'flex', justifyContent: 'space-between' }}>
                <span>Low: {riskCounts.Low}</span>
                <span>Medium: {riskCounts.Medium}</span>
                <span>High: {riskCounts.High}</span>
              </div>
            </div>
          )}
          {!riskData?.students?.length ? (
            <p className="item-meta">No students enrolled in your assigned classes yet.</p>
          ) : (
            riskData.students.map((stu) => (
              <div key={stu.student_id} className="notice-item">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span className="notice-tag">{stu.reg_no}</span>
                  <span
                    className={`status-pill ${
                      stu.risk_level === 'High' || stu.risk_level === 'Medium'
                        ? 'status-urgent'
                        : 'status-open'
                    }`}
                  >
                    {stu.risk_level} Risk
                  </span>
                </div>
                <div className="item-title" style={{ marginTop: '4px' }}>
                  {stu.student_name}
                </div>
                <div className="item-meta">{stu.reasons.join(' • ')}</div>
              </div>
            ))
          )}
        </aside>
      </div>
    </div>
  );
}
