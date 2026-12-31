import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import './Dashboard.css';

const CATEGORIES = ['All', 'Technical', 'Cultural', 'Sports', 'Literary'];

export default function ClubsPage() {
  const [clubs, setClubs] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [category, setCategory] = useState('All');
  const [selectedClub, setSelectedClub] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const qs = category !== 'All' ? `?category=${encodeURIComponent(category)}` : '';
    apiRequest(`/clubs${qs}`)
      .then((data) => setClubs(Array.isArray(data) ? data : []))
      .catch(() => setClubs([]))
      .finally(() => setLoading(false));
  }, [category]);

  useEffect(() => {
    apiRequest('/student/recommendations?top_k=4')
      .then((data) => setRecommendations(Array.isArray(data?.items) ? data.items : []))
      .catch(() => setRecommendations([]));
  }, []);

  const handleExploreClub = (club) => {
    setSelectedClub(club);
    apiRequest('/interactions', {
      method: 'POST',
      body: JSON.stringify({ item_type: 'club', item_id: club.id, action: 'click' }),
    }).catch(() => {});
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-users dashboard-title-icon" aria-hidden="true" />
          <span>Clubs &amp; Committees</span>
        </h1>
        <p className="dashboard-subtitle">
          Explore technical, cultural, literary, and sports societies
        </p>
      </header>

      <div style={{ display: 'flex', justifyContent: 'center', gap: '8px', flexWrap: 'wrap', marginBottom: '22px' }}>
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            type="button"
            className={category === cat ? 'royal-btn' : 'status-pill'}
            style={{ cursor: 'pointer' }}
            onClick={() => setCategory(cat)}
          >
            {cat}
          </button>
        ))}
      </div>

      {recommendations.length > 0 && (
        <section className="section-card" style={{ marginBottom: '22px' }}>
          <h2 className="section-heading">Recommended For You</h2>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
              gap: '12px',
            }}
          >
            {recommendations.map((rec) => (
              <div key={`${rec.item_type}-${rec.item_id}`} className="schedule-slot" style={{ marginBottom: 0 }}>
                <div className="schedule-time">{rec.item_type.toUpperCase()} • {rec.category}</div>
                <div className="item-title" style={{ fontSize: '0.92rem' }}>{rec.title}</div>
                <div className="item-meta">{rec.reason}</div>
              </div>
            ))}
          </div>
        </section>
      )}

      {selectedClub && (
        <section className="section-card" style={{ marginBottom: '20px', borderColor: 'var(--gold)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
            <span className="notice-tag">{selectedClub.category}</span>
            <button
              type="button"
              className="status-pill status-urgent"
              style={{ cursor: 'pointer' }}
              onClick={() => setSelectedClub(null)}
            >
              Close
            </button>
          </div>
          <h2 className="font-royal" style={{ color: 'var(--primary)', marginBottom: '6px' }}>
            {selectedClub.name}
          </h2>
          <p className="item-meta" style={{ marginBottom: '10px' }}>
            {selectedClub.description}
          </p>
          <p className="item-meta">
            <strong>Coordinator:</strong> {selectedClub.lead_name} • <strong>Schedule:</strong>{' '}
            {selectedClub.meeting_schedule}
          </p>
        </section>
      )}

      {loading ? (
        <div className="section-card" style={{ textAlign: 'center' }}>
          Loading clubs...
        </div>
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(270px, 1fr))',
            gap: '18px',
          }}
        >
          {clubs.map((club) => (
            <article key={club.id} className="section-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: '12px' }}>
              <div>
                <div className="notice-tag">{club.category}</div>
                <h2 className="font-royal" style={{ fontSize: '1.1rem', color: 'var(--primary)', marginBottom: '6px' }}>
                  {club.name}
                </h2>
                <p className="item-meta">{club.tagline}</p>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '10px' }}>
                  {club.tags?.map((tag) => (
                    <span key={tag} className="status-pill" style={{ border: '1px solid var(--border)' }}>
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
              <button
                type="button"
                className="royal-btn"
                onClick={() => handleExploreClub(club)}
              >
                Explore Club
              </button>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
