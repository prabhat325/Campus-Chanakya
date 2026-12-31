import { useEffect, useMemo, useState } from 'react';
import { apiRequest, getStoredToken } from '../api/client';
import AssignmentPdfModal from '../components/AssignmentPdfModal';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

export default function AssignmentsPage() {
  const { user } = useAuth();
  const isProf = user?.role === 'professor';

  const [assignments, setAssignments] = useState([]);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  // Student AI helper state
  const [activeHelpId, setActiveHelpId] = useState(null);
  const [helpMode, setHelpMode] = useState('plan');
  const [helpQuery, setHelpQuery] = useState('');
  const [helpResult, setHelpResult] = useState(null);
  const [helpLoading, setHelpLoading] = useState(false);

  // PDF viewer modal state
  const [activePdfAssignment, setActivePdfAssignment] = useState(null);

  // Student submit state
  const [activeSubmitId, setActiveSubmitId] = useState(null);
  const [submitNote, setSubmitNote] = useState('');
  const [submitFile, setSubmitFile] = useState(null);
  const [submitLoading, setSubmitLoading] = useState(false);

  // Professor submissions viewer state
  const [viewingSubsId, setViewingSubsId] = useState(null);
  const [submissionsList, setSubmissionsList] = useState([]);

  // Professor create form state
  const [form, setForm] = useState({
    title: '',
    description: '',
    subject_code: 'CS401',
    branch: 'CSE',
    semester: 4,
    due_date: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10),
  });
  const [formMsg, setFormMsg] = useState('');

  const loadAssignments = () => {
    setLoading(true);
    apiRequest('/assignments')
      .then((data) => setAssignments(Array.isArray(data) ? data : []))
      .catch(() => setAssignments([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadAssignments();
  }, []);

  const filtered = useMemo(() => {
    const today = new Date().toISOString().slice(0, 10);
    if (filter === 'submitted') return assignments.filter((a) => a.my_submitted);
    if (filter === 'overdue') return assignments.filter((a) => a.due_date < today && !a.my_submitted);
    if (filter === 'upcoming') return assignments.filter((a) => a.due_date >= today);
    return assignments;
  }, [assignments, filter]);

  const handleSubmitSolution = async (assignmentId) => {
    if (!submitFile && !submitNote.trim()) return;
    setSubmitLoading(true);
    try {
      const formData = new FormData();
      if (submitNote.trim()) {
        formData.append('submission_note', submitNote.trim());
      }
      if (submitFile) {
        formData.append('file', submitFile);
      }
      await apiRequest(`/assignments/${assignmentId}/submit`, {
        method: 'POST',
        body: formData,
      });
      setSubmitNote('');
      setSubmitFile(null);
      setActiveSubmitId(null);
      loadAssignments();
    } catch {
      // ignore
    } finally {
      setSubmitLoading(false);
    }
  };

  const handleDownloadSubmission = async (assignmentId, submissionId, fileName) => {
    const token = getStoredToken();
    const res = await fetch(
      `${API_BASE}/assignments/${assignmentId}/submissions/${submissionId}/download`,
      { headers: token ? { Authorization: `Bearer ${token}` } : {} }
    );
    if (!res.ok) return;
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = fileName || 'submission.pdf';
    link.click();
    URL.revokeObjectURL(url);
  };

  const handleViewSubmissions = async (assignmentId) => {
    if (viewingSubsId === assignmentId) {
      setViewingSubsId(null);
      return;
    }
    setViewingSubsId(assignmentId);
    try {
      const data = await apiRequest(`/assignments/${assignmentId}/submissions`);
      setSubmissionsList(Array.isArray(data) ? data : []);
    } catch {
      setSubmissionsList([]);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    setFormMsg('');
    try {
      await apiRequest('/assignments', {
        method: 'POST',
        body: JSON.stringify({ ...form, semester: Number(form.semester) }),
      });
      setForm({ ...form, title: '', description: '' });
      setFormMsg('Assignment published.');
      loadAssignments();
    } catch (err) {
      setFormMsg(err.message || 'Could not publish assignment.');
    }
  };

  const handleAskHelper = async (assignmentId) => {
    if (!helpQuery.trim()) return;
    setHelpLoading(true);
    setHelpResult(null);
    try {
      const res = await apiRequest(`/assignments/${assignmentId}/help`, {
        method: 'POST',
        body: JSON.stringify({ query: helpQuery.trim(), mode: helpMode }),
      });
      setHelpResult(res);
    } catch (err) {
      setHelpResult({ response: err.message || 'Helper unavailable.', source: 'error' });
    } finally {
      setHelpLoading(false);
    }
  };

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-book-open dashboard-title-icon" aria-hidden="true" />
          <span>{isProf ? 'Manage Assignments' : 'Assignments'}</span>
        </h1>
        <p className="dashboard-subtitle">
          {isProf
            ? 'Publish coursework and track class deadlines'
            : 'Track deadlines and use the AI Study Helper'}
        </p>
      </header>

      <div style={{ display: 'flex', justifyContent: 'center', gap: '10px', marginBottom: '20px' }}>
        {(isProf ? ['all', 'upcoming', 'overdue'] : ['all', 'upcoming', 'overdue', 'submitted']).map((tab) => (
          <button
            key={tab}
            type="button"
            className={filter === tab ? 'royal-btn' : 'status-pill'}
            style={{ cursor: 'pointer', textTransform: 'uppercase' }}
            onClick={() => setFilter(tab)}
          >
            {tab}
          </button>
        ))}
      </div>

      <div className={isProf ? 'dashboard-main-grid' : undefined}>
        <section className="section-card">
          <h2 className="section-heading">Coursework List</h2>
          {loading ? (
            <p className="item-meta">Loading assignments...</p>
          ) : filtered.length === 0 ? (
            <p className="item-meta">No assignments match this filter.</p>
          ) : (
            filtered.map((item) => {
              const isOverdue = item.due_date < new Date().toISOString().slice(0, 10);
              return (
                <div key={item.id} className="assignment-row" style={{ flexDirection: 'column', alignItems: 'stretch' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px' }}>
                    <div>
                      <div className="item-title">
                        [{item.subject_code}] {item.title}
                      </div>
                      <div className="item-meta">
                        {item.description} • Due {item.due_date}
                        {item.teacher_name ? ` • ${item.teacher_name}` : ''}
                      </div>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                      <button
                        type="button"
                        onClick={() => setActivePdfAssignment(item)}
                        title="Open 5-question assignment PDF"
                        className={`status-pill ${
                          item.my_submitted
                            ? item.my_is_late
                              ? 'status-urgent'
                              : 'status-open'
                            : isOverdue
                              ? 'status-urgent'
                              : 'status-open'
                        }`}
                        style={{ cursor: 'pointer' }}
                      >
                        {item.my_submitted
                          ? item.my_is_late
                            ? 'Submitted (Late)'
                            : 'Submitted'
                          : isOverdue
                            ? 'Overdue'
                            : 'Open'}
                      </button>
                      <button
                        type="button"
                        className="status-pill status-open"
                        style={{ cursor: 'pointer' }}
                        onClick={() => setActivePdfAssignment(item)}
                      >
                        View PDF
                      </button>
                      {!isProf ? (
                        <>
                          <button
                            type="button"
                            className="status-pill status-open"
                            style={{ cursor: 'pointer' }}
                            onClick={() => {
                              setActiveSubmitId(activeSubmitId === item.id ? null : item.id);
                              setActiveHelpId(null);
                            }}
                          >
                            {item.my_submitted ? 'Resubmit' : 'Submit'}
                          </button>
                          <button
                            type="button"
                            className="royal-btn"
                            style={{ padding: '5px 10px', fontSize: '0.75rem' }}
                            onClick={() => {
                              setActiveHelpId(activeHelpId === item.id ? null : item.id);
                              setActiveSubmitId(null);
                              setHelpResult(null);
                            }}
                          >
                            AI Helper
                          </button>
                        </>
                      ) : (
                        <button
                          type="button"
                          className="royal-btn"
                          style={{ padding: '5px 10px', fontSize: '0.75rem' }}
                          onClick={() => handleViewSubmissions(item.id)}
                        >
                          {viewingSubsId === item.id ? 'Hide Submissions' : 'Submissions'}
                        </button>
                      )}
                    </div>
                  </div>

                  {!isProf && activeSubmitId === item.id && (
                    <div
                      style={{
                        marginTop: '12px',
                        padding: '12px',
                        background: 'rgba(245, 240, 228, 0.8)',
                        border: '1px solid var(--border)',
                        borderRadius: '6px',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '8px',
                      }}
                    >
                      <label className="item-meta" style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                        <span>Choose file from computer (PDF, DOCX, ZIP, TXT, PY, IPYNB)</span>
                        <input
                          type="file"
                          accept=".pdf,.doc,.docx,.zip,.txt,.py,.ipynb,.md"
                          onChange={(e) => setSubmitFile(e.target.files?.[0] || null)}
                        />
                      </label>
                      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                        <input
                          type="text"
                          placeholder="Optional note or link..."
                          value={submitNote}
                          onChange={(e) => setSubmitNote(e.target.value)}
                          style={{
                            flex: 1,
                            minWidth: '220px',
                            padding: '6px 10px',
                            borderRadius: '4px',
                            border: '1px solid var(--border)',
                          }}
                        />
                        <button
                          type="button"
                          className="royal-btn"
                          style={{ padding: '6px 14px', fontSize: '0.8rem' }}
                          disabled={submitLoading || (!submitFile && !submitNote.trim())}
                          onClick={() => handleSubmitSolution(item.id)}
                        >
                          {submitLoading ? 'Submitting...' : 'Confirm Submit'}
                        </button>
                      </div>
                    </div>
                  )}

                  {isProf && viewingSubsId === item.id && (
                    <div
                      style={{
                        marginTop: '12px',
                        padding: '12px',
                        background: 'rgba(245, 240, 228, 0.8)',
                        border: '1px solid var(--border)',
                        borderRadius: '6px',
                      }}
                    >
                      {submissionsList.length === 0 ? (
                        <p className="item-meta">No student submissions yet.</p>
                      ) : (
                        submissionsList.map((sub) => (
                          <div
                            key={sub.id}
                            className="item-meta"
                            style={{
                              marginBottom: '6px',
                              display: 'flex',
                              justifyContent: 'space-between',
                              alignItems: 'center',
                              gap: '8px',
                              flexWrap: 'wrap',
                            }}
                          >
                            <span>
                              <strong>{sub.reg_no}</strong> ({sub.student_name}) — {sub.file_path} •{' '}
                              <span style={{ color: sub.is_late ? 'var(--decree)' : 'var(--public-notice)' }}>
                                {sub.is_late ? 'Late' : 'On Time'}
                              </span>
                            </span>
                            {sub.file_path && !sub.file_path.startsWith('http') && (
                              <button
                                type="button"
                                className="status-pill status-open"
                                style={{ cursor: 'pointer' }}
                                onClick={() => handleDownloadSubmission(item.id, sub.id, sub.file_path)}
                              >
                                Download File
                              </button>
                            )}
                          </div>
                        ))
                      )}
                    </div>
                  )}

                  {!isProf && activeHelpId === item.id && (
                    <div
                      style={{
                        marginTop: '12px',
                        padding: '12px',
                        background: 'rgba(245, 240, 228, 0.8)',
                        border: '1px solid var(--border)',
                        borderRadius: '6px',
                      }}
                    >
                      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '8px' }}>
                        <select
                          value={helpMode}
                          onChange={(e) => setHelpMode(e.target.value)}
                          style={{ padding: '6px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                        >
                          <option value="plan">Study Plan</option>
                          <option value="explain">Explain Concepts</option>
                        </select>
                        <input
                          type="text"
                          placeholder="Ask a question about this assignment..."
                          value={helpQuery}
                          onChange={(e) => setHelpQuery(e.target.value)}
                          style={{
                            flex: 1,
                            minWidth: '200px',
                            padding: '6px 10px',
                            borderRadius: '4px',
                            border: '1px solid var(--border)',
                          }}
                        />
                        <button
                          type="button"
                          className="royal-btn"
                          style={{ padding: '6px 14px', fontSize: '0.8rem' }}
                          disabled={helpLoading}
                          onClick={() => handleAskHelper(item.id)}
                        >
                          {helpLoading ? 'Thinking...' : 'Ask'}
                        </button>
                      </div>
                      {helpResult && (
                        <pre
                          style={{
                            whiteSpace: 'pre-wrap',
                            fontFamily: 'Lora, Georgia, serif',
                            fontSize: '0.86rem',
                            lineHeight: 1.5,
                          }}
                        >
                          {helpResult.response}
                        </pre>
                      )}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </section>

        {isProf && (
          <aside className="section-card">
            <h2 className="section-heading">Publish Assignment</h2>
            <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <input
                type="text"
                required
                placeholder="Assignment Title"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
              <textarea
                required
                rows={3}
                placeholder="Instructions & deliverables"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
              />
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <input
                  type="text"
                  required
                  placeholder="Subject Code"
                  value={form.subject_code}
                  onChange={(e) => setForm({ ...form, subject_code: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
                <input
                  type="text"
                  required
                  placeholder="Branch"
                  value={form.branch}
                  onChange={(e) => setForm({ ...form, branch: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <input
                  type="number"
                  min="1"
                  max="10"
                  required
                  value={form.semester}
                  onChange={(e) => setForm({ ...form, semester: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
                <input
                  type="date"
                  required
                  value={form.due_date}
                  onChange={(e) => setForm({ ...form, due_date: e.target.value })}
                  style={{ padding: '8px 10px', borderRadius: '4px', border: '1px solid var(--border)' }}
                />
              </div>
              {formMsg && <p className="item-meta" style={{ color: 'var(--primary)' }}>{formMsg}</p>}
              <button type="submit" className="royal-btn">
                Publish Assignment
              </button>
            </form>
          </aside>
        )}
      </div>

      <AssignmentPdfModal
        assignment={activePdfAssignment}
        onClose={() => setActivePdfAssignment(null)}
      />
    </div>
  );
}
