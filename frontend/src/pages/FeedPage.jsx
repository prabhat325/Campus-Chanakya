import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

const FEED_CATEGORIES = ['General', 'Academics', 'Campus Life', 'Placements', 'Events'];

export default function FeedPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === 'admin';

  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({ title: '', content: '', category: 'General' });
  const [msg, setMsg] = useState('');

  const loadFeed = () => {
    setLoading(true);
    apiRequest('/feed')
      .then((data) => setPosts(Array.isArray(data) ? data : []))
      .catch(() => setPosts([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadFeed();
  }, []);

  const handlePost = async (e) => {
    e.preventDefault();
    setMsg('');
    try {
      await apiRequest('/feed', {
        method: 'POST',
        body: JSON.stringify(form),
      });
      setForm({ title: '', content: '', category: 'General' });
      setMsg('Post published to Clean Feed.');
      loadFeed();
    } catch (err) {
      setMsg(err.message || 'Could not submit post.');
    }
  };

  const handleVote = async (postId, vote) => {
    try {
      const updated = await apiRequest(`/feed/${postId}/vote`, {
        method: 'POST',
        body: JSON.stringify({ vote }),
      });
      setPosts((prev) => prev.map((p) => (p.id === postId ? updated : p)));
    } catch {
      // ignore
    }
  };

  const handleDelete = async (postId) => {
    try {
      await apiRequest(`/feed/${postId}`, { method: 'DELETE' });
      setPosts((prev) => prev.filter((p) => p.id !== postId));
    } catch {
      // ignore
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-rss dashboard-title-icon" aria-hidden="true" />
          <span>Clean Feed</span>
        </h1>
        <p className="dashboard-subtitle">Anonymous campus discussions and community voting</p>
      </header>

      <div className="dashboard-main-grid">
        <section className="section-card">
          <h2 className="section-heading">Community Discussions</h2>
          {loading ? (
            <p className="item-meta">Loading discussions...</p>
          ) : posts.length === 0 ? (
            <p className="item-meta">No posts yet. Start the conversation!</p>
          ) : (
            posts.map((post) => (
              <article key={post.id} className="notice-item">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '10px' }}>
                  <span className="notice-tag">
                    {post.category} • {post.author_alias}
                  </span>
                  {isAdmin && (
                    <button
                      type="button"
                      className="status-pill status-urgent"
                      style={{ cursor: 'pointer' }}
                      onClick={() => handleDelete(post.id)}
                    >
                      Remove
                    </button>
                  )}
                </div>
                <h3 className="item-title" style={{ marginTop: '4px' }}>
                  {post.title}
                </h3>
                <p className="item-meta" style={{ marginTop: '4px', lineHeight: 1.5 }}>
                  {post.content}
                </p>
                <div style={{ display: 'flex', gap: '10px', marginTop: '10px' }}>
                  <button
                    type="button"
                    className="status-pill status-open"
                    style={{ cursor: 'pointer' }}
                    onClick={() => handleVote(post.id, 1)}
                  >
                    ▲ {post.upvotes}
                  </button>
                  <button
                    type="button"
                    className="status-pill status-urgent"
                    style={{ cursor: 'pointer' }}
                    onClick={() => handleVote(post.id, -1)}
                  >
                    ▼ {post.downvotes}
                  </button>
                </div>
              </article>
            ))
          )}
        </section>

        <aside className="section-card">
          <h2 className="section-heading">Create Anonymous Post</h2>
          <form onSubmit={handlePost} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <input
              type="text"
              required
              placeholder="Discussion Title"
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            />
            <select
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            >
              {FEED_CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
            <textarea
              required
              rows={4}
              placeholder="Share your thoughts respectfully..."
              value={form.content}
              onChange={(e) => setForm({ ...form, content: e.target.value })}
              style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
            />
            {msg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{msg}</p>}
            <button type="submit" className="royal-btn">
              Publish Anonymously
            </button>
          </form>
        </aside>
      </div>
    </div>
  );
}
