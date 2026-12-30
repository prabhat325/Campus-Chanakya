import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import './Dashboard.css';
import './Timetable.css';

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

export default function TimetablePage({ title = 'Weekly Timetable' }) {
  const [slots, setSlots] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest('/timetable')
      .then((data) => setSlots(Array.isArray(data) ? data : []))
      .catch(() => setSlots([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-calendar-days dashboard-title-icon" aria-hidden="true" />
          <span>{title}</span>
        </h1>
        <p className="dashboard-subtitle">Color-coded lectures, laboratories, and breaks</p>
      </header>

      <div className="timetable-legend">
        <span className="legend-chip">
          <span className="legend-dot" style={{ background: 'var(--primary)' }} />
          Lecture
        </span>
        <span className="legend-chip">
          <span className="legend-dot" style={{ background: 'var(--gold)' }} />
          Laboratory
        </span>
        <span className="legend-chip">
          <span className="legend-dot" style={{ background: 'var(--public-notice)' }} />
          Break
        </span>
      </div>

      {loading ? (
        <div className="section-card" style={{ textAlign: 'center' }}>
          Loading timetable...
        </div>
      ) : (
        <div className="timetable-grid">
          {DAYS.map((day) => {
            const daySlots = slots.filter(
              (s) => s.day_of_week.toLowerCase() === day.toLowerCase()
            );
            return (
              <section key={day} className="day-column">
                <h2 className="day-heading">{day}</h2>
                {daySlots.length === 0 ? (
                  <p className="tt-meta" style={{ textAlign: 'center' }}>
                    No classes scheduled
                  </p>
                ) : (
                  daySlots.map((slot) => (
                    <div key={slot.id} className={`tt-slot-card tt-slot-${slot.slot_type}`}>
                      <div className="tt-time">
                        {slot.start_time} – {slot.end_time}
                      </div>
                      <div className="tt-subject">
                        {slot.subject_code} — {slot.subject_name}
                      </div>
                      <div className="tt-meta">
                        Room {slot.room}
                        {slot.teacher_name ? ` • ${slot.teacher_name}` : ''}
                      </div>
                    </div>
                  ))
                )}
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
