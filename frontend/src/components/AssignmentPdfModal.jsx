import { useEffect, useState } from 'react';
import { getStoredToken } from '../api/client';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

export default function AssignmentPdfModal({ assignment, onClose }) {
  const [pdfUrl, setPdfUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!assignment) {
      setPdfUrl(null);
      setError('');
      return undefined;
    }

    let cancelled = false;
    let objectUrl = null;
    setLoading(true);
    setError('');

    const token = getStoredToken();
    fetch(`${API_BASE}/assignments/${assignment.id}/pdf`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
      .then(async (res) => {
        if (!res.ok) {
          throw new Error(`Could not load assignment PDF (${res.status}).`);
        }
        return res.blob();
      })
      .then((blob) => {
        if (cancelled) return;
        objectUrl = URL.createObjectURL(blob);
        setPdfUrl(objectUrl);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err.message || 'Unable to load assignment PDF.');
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [assignment]);

  if (!assignment) return null;

  const downloadFilename = `${assignment.subject_code || 'assignment'}_${assignment.id}.pdf`;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={`Assignment PDF: ${assignment.title}`}
      onClick={onClose}
      style={{
        position: 'fixed',
        inset: 0,
        background: 'rgba(20, 12, 8, 0.72)',
        zIndex: 1000,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px',
      }}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        style={{
          width: 'min(920px, 96vw)',
          height: 'min(86vh, 820px)',
          background: '#fbf7ee',
          border: '1px solid #d4b98c',
          borderRadius: '10px',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          boxShadow: '0 20px 50px rgba(0,0,0,0.35)',
        }}
      >
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            gap: '12px',
            padding: '12px 16px',
            borderBottom: '1px solid #e2d3b5',
            background: '#f4ebd8',
          }}
        >
          <div>
            <div className="item-title" style={{ margin: 0 }}>
              [{assignment.subject_code}] {assignment.title}
            </div>
            <div className="item-meta">
              5 Questions • Due {assignment.due_date}
              {assignment.teacher_name ? ` • ${assignment.teacher_name}` : ''}
            </div>
          </div>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center', flexWrap: 'wrap' }}>
            {pdfUrl && (
              <>
                <a
                  href={pdfUrl}
                  download={downloadFilename}
                  className="royal-btn"
                  style={{ padding: '6px 12px', fontSize: '0.78rem', textDecoration: 'none' }}
                >
                  Download PDF
                </a>
                <a
                  href={pdfUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="status-pill status-open"
                  style={{ cursor: 'pointer', textDecoration: 'none' }}
                >
                  New Tab
                </a>
              </>
            )}
            <button
              type="button"
              className="status-pill status-urgent"
              style={{ cursor: 'pointer' }}
              onClick={onClose}
            >
              Close
            </button>
          </div>
        </div>

        <div style={{ flex: 1, background: '#e9e2d0', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          {loading && <p className="item-meta">Generating 5-question PDF...</p>}
          {!loading && error && <p className="item-meta" style={{ color: '#8c2d19' }}>{error}</p>}
          {!loading && !error && pdfUrl && (
            <iframe
              src={pdfUrl}
              title={`Assignment ${assignment.id} PDF`}
              style={{ width: '100%', height: '100%', border: 'none' }}
            />
          )}
        </div>
      </div>
    </div>
  );
}
