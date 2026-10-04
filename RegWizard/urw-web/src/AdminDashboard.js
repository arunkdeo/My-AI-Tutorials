import React, { useState } from 'react';

export default function AdminDashboard() {
  const [threadIdInput, setThreadIdInput] = useState('');
  const [userData, setUserData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState(null);

  // 1. Fetch registration data for review
  const handleFetch = async (e) => {
    e.preventDefault();
    if (!threadIdInput.trim()) {
      setStatusMessage({ type: 'danger', text: 'Please enter a valid Thread ID or Email.' });
      return;
    }

    setLoading(true);
    setStatusMessage(null);
    setUserData(null);

    try {
      const response = await fetch(`http://localhost:8080/urw/api/registration/${threadIdInput.trim()}`);
      if (response.ok) {
        const data = await response.json();
        setUserData(data);
      } else {
        setStatusMessage({ type: 'warning', text: `No registration record found for "${threadIdInput}".` });
      }
    } catch (err) {
      console.error(err);
      setStatusMessage({ type: 'danger', text: 'Error connecting to Spring Boot server.' });
    } finally {
      setLoading(false);
    }
  };

  // 2. Approve registration after review
  const handleApprove = async () => {
    if (!userData || !userData.threadId) return;

    try {
      const response = await fetch(`http://localhost:8080/urw/api/registration/approve/${userData.threadId}`, {
        method: 'POST'
      });

      if (response.ok) {
        setStatusMessage({ type: 'success', text: `Registration for "${userData.emailId || userData.threadId}" has been APPROVED!` });
        setUserData({ ...userData, status: 'APPROVED' });
      } else {
        setStatusMessage({ type: 'danger', text: 'Approval failed on workflow server.' });
      }
    } catch (err) {
      console.error(err);
      setStatusMessage({ type: 'danger', text: 'Error executing approval request.' });
    }
  };

  return (
    <div className="card shadow border-0">
      <div className="card-header bg-dark text-white p-3">
        <h4 className="mb-0 text-center">Admin Review & Approval Console</h4>
      </div>
      <div className="card-body p-4">

        {statusMessage && (
          <div className={`alert alert-${statusMessage.type}`} role="alert">
            {statusMessage.text}
          </div>
        )}

        {/* SEARCH FORM */}
        <form onSubmit={handleFetch} className="mb-4">
          <label className="form-label fw-bold">Find User Registration (Thread ID / Email)</label>
          <div className="input-group">
            <input
              type="text"
              className="form-control"
              placeholder="e.g., test@example.com"
              value={threadIdInput}
              onChange={(e) => setThreadIdInput(e.target.value)}
            />
            <button type="submit" className="btn btn-primary fw-bold" disabled={loading}>
              {loading ? 'Searching...' : 'Fetch Details'}
            </button>
          </div>
        </form>

        {/* REVIEW DATA DISPLAY */}
        {userData && (
          <div>
            <div className="d-flex justify-content-between align-items-center mb-3 border-bottom pb-2">
              <h5 className="mb-0 text-primary">Registration Details Review</h5>
              <span className={`badge fs-6 ${userData.status === 'APPROVED' ? 'bg-success' : 'bg-warning text-dark'}`}>
                Status: {userData.status}
              </span>
            </div>

            <div className="table-responsive mb-4">
              <table className="table table-bordered table-striped">
                <tbody>
                  {Object.entries(userData).map(([key, value]) => (
                    <tr key={key}>
                      <td className="fw-bold text-capitalize text-secondary" style={{ width: '35%' }}>
                        {key.replace(/([A-Z])/g, ' $1')}
                      </td>
                      <td>
                        {key === 'password' ? '••••••••' : value || <em className="text-muted">N/A</em>}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* APPROVAL ACTION */}
            {userData.status !== 'APPROVED' ? (
              <button className="btn btn-success w-100 py-2 fw-bold fs-5" onClick={handleApprove}>
                Approve Registration
              </button>
            ) : (
              <div className="alert alert-success text-center fw-bold mb-0">
                ✓ Registration Already Approved
              </div>
            )}
          </div>
        )}

      </div>
    </div>
  );
}
