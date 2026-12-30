import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import './Dashboard.css';

export default function StudentAttendancePage() {
  const [targetPct, setTargetPct] = useState(75);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    apiRequest(`/attendance/me?target_pct=${targetPct}`)
      .then((res) => setData(res))
      .catch(() => setData(null))
      .finally(() => setLoading(false));
  }, [targetPct]);

  const overall = data?.overall;

  return (
    <div>
      <header className="dashboard-header">
        <h1 className="dashboard-title">
          <i className="fa-solid fa-circle-check dashboard-title-icon" aria-hidden="true" />
          <span>Attendance &amp; Bunk Advisor</span>
        </h1>
        <p className="dashboard-subtitle">
          Track subject-wise attendance and permissible bunks
        </p>
      </header>

      <section className="section-card" style={{ marginBottom: '20px' }}>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '14px',
          }}
        >
          <div>
            <div className="kpi-label" style={{ marginBottom: '4px' }}>
              Target Attendance Threshold
            </div>
            <div className="item-meta">
              Adjust your target percentage to compute safe bunks or recovery classes.
            </div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <input
              type="range"
              min="50"
              max="95"
              step="5"
              value={targetPct}
              onChange={(e) => setTargetPct(Number(e.target.value))}
              aria-label="Target attendance percentage"
            />
            <span className="kpi-value" style={{ fontSize: '1.35rem' }}>
              {targetPct}%
            </span>
          </div>
        </div>
      </section>

      {loading ? (
        <div className="section-card" style={{ textAlign: 'center' }}>
          Loading attendance records...
        </div>
      ) : (
        <>
          <section className="kpi-grid" aria-label="Overall attendance">
            <div className="kpi-card">
              <div className="kpi-label">Overall Percentage</div>
              <div className="kpi-value">{overall?.percentage ?? 0}%</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Classes Attended</div>
              <div className="kpi-value">
                {overall?.present ?? 0} / {overall?.total ?? 0}
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Safe Bunks</div>
              <div className="kpi-value">{overall?.safe_bunks ?? 0}</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Classes to Recover</div>
              <div className="kpi-value">{overall?.classes_needed ?? 0}</div>
            </div>
          </section>

          <section className="section-card">
            <h2 className="section-heading">Subject-Wise Breakdown</h2>
            {!data?.subjects?.length ? (
              <p className="item-meta">No attendance logs recorded yet.</p>
            ) : (
              data.subjects.map((subj) => (
                <div key={subj.subject_code} className="assignment-row">
                  <div>
                    <div className="item-title">
                      {subj.subject_code} — {subj.subject_name}
                    </div>
                    <div className="item-meta">
                      Attended {subj.present} / {subj.total} • {subj.status}
                    </div>
                  </div>
                  <span
                    className={`status-pill ${
                      subj.percentage >= targetPct ? 'status-open' : 'status-urgent'
                    }`}
                  >
                    {subj.percentage}%
                  </span>
                </div>
              ))
            )}
          </section>
        </>
      )}
    </div>
  );
}
