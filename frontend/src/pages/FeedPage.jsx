import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

const FEED_CATEGORIES = ['General', 'Academics', 'Campus Life', 'Placements', 'Events'];

export default function FeedPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === 'admin';

  const [posts, setPosts] = useState([]);
  const [modQueue, setModQueue] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({ title: '', content: '', category: 'General' });
  const [msg, setMsg] = useState('');

  const loadFeed = () => {
    setLoading(true);
    apiRequest('/feed')
      .then((data) => setPosts(Array.isArray(data) ? data : []))
      .catch(() => setPosts([]))
      .finally(() => setLoading(false));
    if (isAdmin) {
      apiRequest('/admin/moderation')
        .then((data) => setModQueue(Array.isArray(data) ? data : []))
        .catch(() => setModQueue([]));
    }
  };

  useEffect(() => {
    loadFeed();
  }, [isAdmin]);

  const handlePost = async (e) => {
    e.preventDefault();
    setMsg('');
    try {
      const created = await apiRequest('/feed', {
        method: 'POST',
        body: JSON.stringify(form),
      });
      setForm({ title: '', content: '', category: 'General' });
      if (created.moderation_status === 'held') {
        setMsg('Post held for admin moderation review.');
      } else if (created.moderation_status === 'rejected') {
        setMsg('Post rejected by safety filter.');
      } else {
        setMsg('Post published to Clean Feed.');
      }
      loadFeed();
    } catch (err) {
      setMsg(err.message || 'Could not submit post.');
    }
  };

  const handleModerationDecision = async (reviewId, decision) => {
    try {
      await apiRequest(`/admin/moderation/${reviewId}`, {
        method: 'PUT',
        body: JSON.stringify({ decision }),
      });
      loadFeed();
    } catch {
      // ignore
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
          {isAdmin && (
            <div style={{ marginBottom: '22px' }}>
              {(() => {
                const pendingMod = modQueue.filter((item) => item.admin_decision === 'pending');
                return (
                  <>
                    <h2 className="section-heading">Moderation Review Queue ({pendingMod.length})</h2>
                    {pendingMod.length === 0 ? (
                      <p className="item-meta">No pending flagged posts in the queue.</p>
                    ) : (
                      pendingMod.map((item) => (
                  <div key={item.id} className="notice-item">
                    <div className="notice-tag">
                      {item.admin_decision.toUpperCase()} • {Math.round(item.confidence * 100)}%
                    </div>
                    <div className="item-title">{item.post_title}</div>
                    <div className="item-meta">{item.post_content}</div>
                    {item.labels?.length > 0 && (
                      <div className="item-meta" style={{ color: 'var(--decree)', marginTop: '4px' }}>
                        Flags: {item.labels.join(', ')}
                      </div>
                    )}
                    {item.admin_decision === 'pending' && (
                      <div style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
                        <button
                          type="button"
                          className="status-pill status-open"
                          style={{ cursor: 'pointer' }}
                          onClick={() => handleModerationDecision(item.id, 'approved')}
                        >
                          Approve
                        </button>
                        <button
                          type="button"
                          className="status-pill status-urgent"
                          style={{ cursor: 'pointer' }}
                          onClick={() => handleModerationDecision(item.id, 'rejected')}
                        >
                          Reject
                        </button>
                      </div>
                    )}
                  </div>
                ))
              )}
                  </>
                );
              })()}
            </div>
          )}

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
