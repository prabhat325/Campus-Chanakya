import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

const PORTAL_CARDS = [
  { title: 'Student Management', desc: 'Enroll students, update batches, reset passwords.', to: '/admin/students', icon: 'fa-user-graduate' },
  { title: 'Faculty Management', desc: 'Manage professor accounts and departments.', to: '/admin/professors', icon: 'fa-chalkboard-user' },
  { title: 'Timetable Management', desc: 'Create, inspect, and optimise class schedules.', to: '/admin/timetable', icon: 'fa-calendar-days' },
  { title: 'Notice Management', desc: 'Publish official circulars and OCR notices.', to: '/admin/announcements', icon: 'fa-scroll' },
  { title: 'Feed Moderation', desc: 'Review flagged posts and community safety.', to: '/admin/feed', icon: 'fa-shield-halved' },
];

export default function AdminDashboardPage() {
  const { user } = useAuth();

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-crown dashboard-title-icon" aria-hidden="true" />
          <span>Admin Command Center</span>
          <i className="fa-solid fa-crown dashboard-title-icon" aria-hidden="true" />
        </h1>
        <p className="dashboard-subtitle">Welcome back, {user?.name || 'Administrator'}</p>
      </header>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
          gap: '18px',
        }}
      >
        {PORTAL_CARDS.map((card) => (
          <Link
            key={card.to}
            to={card.to}
            className="section-card"
            style={{ textDecoration: 'none', color: 'inherit', display: 'block' }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '10px' }}>
              <i
                className={`fa-solid ${card.icon}`}
                style={{ fontSize: '1.25rem', color: 'var(--gold)' }}
                aria-hidden="true"
              />
              <h2 className="font-royal" style={{ fontSize: '1.05rem', color: 'var(--primary)' }}>
                {card.title}
              </h2>
            </div>
            <p className="item-meta">{card.desc}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
