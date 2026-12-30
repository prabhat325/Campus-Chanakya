import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

export default function ProfDashboardPage() {
  const { user } = useAuth();
  const [slots, setSlots] = useState([]);

  useEffect(() => {
    apiRequest('/timetable')
      .then((data) => setSlots(Array.isArray(data) ? data : []))
      .catch(() => setSlots([]));
  }, []);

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
          <div className="kpi-value">—</div>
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
          <h2 className="section-heading">Department Notices</h2>
          <div className="notice-item">
            <div className="notice-tag">FACULTY</div>
            <div className="item-title">Submit internal assessment marks before Friday.</div>
            <div className="item-meta">Academic Office</div>
          </div>
          <div className="notice-item">
            <div className="notice-tag">EXAMS</div>
            <div className="item-title">Mid-semester question paper moderation window open.</div>
            <div className="item-meta">Examination Cell</div>
          </div>
        </aside>
      </div>
    </div>
  );
}
