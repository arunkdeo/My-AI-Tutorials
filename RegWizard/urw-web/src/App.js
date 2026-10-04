import React, { useState, useEffect } from 'react';
import { Routes, Route, Link } from 'react-router-dom';
import AdminDashboard from './AdminDashboard';
import 'bootstrap/dist/css/bootstrap.min.css';

// --- USER REGISTRATION WIZARD COMPONENT ---
function RegistrationWizard() {
  const [tempThreadId] = useState(() => 'thread_' + Math.random().toString(36).substring(7));
  const [currentStep, setCurrentStep] = useState('account');
  const [errors, setErrors] = useState([]);
  
  const [formData, setFormData] = useState({
    emailId: '', password: '', prefix: '', firstName: '', middleName: '',
    lastName: '', dob: '', gender: '', birthMark: '',
    address1: '', address2: '', city: '', state: '', zip: '', phone: ''
  });

  const [maxDate, setMaxDate] = useState('');

  useEffect(() => {
    const today = new Date().toISOString().split('T')[0];
    setMaxDate(today);
  }, []);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleNext = async (stepName) => {
    const activeThreadId = formData.emailId.trim() !== '' ? formData.emailId.trim() : tempThreadId;

    let stepPayload = {};
    if (stepName === 'account') {
      stepPayload = { emailId: formData.emailId, password: formData.password };
    } else if (stepName === 'personal') {
      stepPayload = {
        prefix: formData.prefix, firstName: formData.firstName, middleName: formData.middleName,
        lastName: formData.lastName, dob: formData.dob, gender: formData.gender, birthMark: formData.birthMark
      };
    } else if (stepName === 'contact') {
      stepPayload = {
        address1: formData.address1, address2: formData.address2, city: formData.city,
        state: formData.state, zip: formData.zip, phone: formData.phone
      };
    } else if (stepName === 'review') {
      stepPayload = { ...formData };
    }

    try {
      const response = await fetch('http://localhost:8080/urw/api/registration/step', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          threadId: activeThreadId,
          step: stepName,
          data: stepPayload
        })
      });

      if (!response.ok) {
        setErrors([`Backend HTTP ${response.status}: Ensure Spring Boot and Python FastAPI are active.`]);
        return;
      }

      const result = await response.json();

      if (result.errors && result.errors.length > 0) {
        setErrors(result.errors);
      } else {
        setErrors([]);
        if (result.status === 'pending_admin_approval' || result.status === 'completed') {
          setCurrentStep('pending_admin_approval');
        } else if (result.step) {
          setCurrentStep(result.step);
        }
      }
    } catch (err) {
      console.error(err);
      setErrors(['Server connection error. Ensure Spring Boot is running on port 8080.']);
    }
  };

  return (
    <div className="card shadow border-0">
      <div className="card-header bg-primary text-white p-3">
        <h4 className="mb-0 text-center">User Registration Wizard</h4>
      </div>
      <div className="card-body p-4">

        {errors.length > 0 && (
          <div className="alert alert-danger" role="alert">
            <h6 className="alert-heading fw-bold">Validation Errors:</h6>
            <ul className="mb-0 ps-3">
              {errors.map((err, index) => <li key={index}>{err}</li>)}
            </ul>
          </div>
        )}

        {/* STEP 1: ACCOUNT */}
        {currentStep === 'account' && (
          <div>
            <h5 className="mb-3 text-primary border-bottom pb-2">Step 1: Account Details</h5>
            <div className="mb-3">
              <label className="form-label fw-bold">Email Id *</label>
              <input type="email" name="emailId" className="form-control" placeholder="name@example.com" value={formData.emailId} onChange={handleChange} />
            </div>
            <div className="mb-4">
              <label className="form-label fw-bold">Password *</label>
              <input type="password" name="password" className="form-control" placeholder="Enter password" value={formData.password} onChange={handleChange} />
            </div>
            <button className="btn btn-primary w-100 py-2 fw-bold" onClick={() => handleNext('account')}>Next: Personal Details</button>
          </div>
        )}

        {/* STEP 2: PERSONAL */}
        {currentStep === 'personal' && (
          <div>
            <h5 className="mb-3 text-primary border-bottom pb-2">Step 2: Personal Details</h5>
            <div className="row">
              <div className="col-md-4 mb-3">
                <label className="form-label fw-bold">Prefix *</label>
                <select name="prefix" className="form-select" value={formData.prefix} onChange={handleChange}>
                  <option value="">Select</option>
                  <option value="Mr.">Mr.</option>
                  <option value="Miss.">Miss.</option>
                  <option value="Dr.">Dr.</option>
                  <option value="Prof.">Prof.</option>
                  <option value="Mrs.">Mrs.</option>
                </select>
              </div>
              <div className="col-md-8 mb-3">
                <label className="form-label fw-bold">First Name *</label>
                <input type="text" name="firstName" className="form-control" value={formData.firstName} onChange={handleChange} />
              </div>
            </div>
            <div className="row">
              <div className="col-md-6 mb-3">
                <label className="form-label fw-bold">Middle Name</label>
                <input type="text" name="middleName" className="form-control" value={formData.middleName} onChange={handleChange} />
              </div>
              <div className="col-md-6 mb-3">
                <label className="form-label fw-bold">Last Name *</label>
                <input type="text" name="lastName" className="form-control" value={formData.lastName} onChange={handleChange} />
              </div>
            </div>
            <div className="row">
              <div className="col-md-6 mb-3">
                <label className="form-label fw-bold">Date Of Birth *</label>
                <input type="date" name="dob" className="form-control" max={maxDate} value={formData.dob} onChange={handleChange} />
              </div>
              <div className="col-md-6 mb-3">
                <label className="form-label fw-bold">Gender *</label>
                <select name="gender" className="form-select" value={formData.gender} onChange={handleChange}>
                  <option value="">Select</option>
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Trans Gender">Trans Gender</option>
                </select>
              </div>
            </div>
            <div className="mb-4">
              <label className="form-label fw-bold">Birth Mark</label>
              <input type="text" name="birthMark" className="form-control" value={formData.birthMark} onChange={handleChange} />
            </div>
            <button className="btn btn-primary w-100 py-2 fw-bold" onClick={() => handleNext('personal')}>Next: Contact Details</button>
          </div>
        )}

        {/* STEP 3: CONTACT */}
        {currentStep === 'contact' && (
          <div>
            <h5 className="mb-3 text-primary border-bottom pb-2">Step 3: Contact Details</h5>
            <div className="mb-3">
              <label className="form-label fw-bold">Address 1 *</label>
              <input type="text" name="address1" className="form-control" value={formData.address1} onChange={handleChange} />
            </div>
            <div className="mb-3">
              <label className="form-label fw-bold">Address 2</label>
              <input type="text" name="address2" className="form-control" value={formData.address2} onChange={handleChange} />
            </div>
            <div className="row">
              <div className="col-md-6 mb-3">
                <label className="form-label fw-bold">City *</label>
                <input type="text" name="city" className="form-control" value={formData.city} onChange={handleChange} />
              </div>
              <div className="col-md-6 mb-3">
                <label className="form-label fw-bold">State *</label>
                <input type="text" name="state" className="form-control" value={formData.state} onChange={handleChange} />
              </div>
            </div>
            <div className="row mb-4">
              <div className="col-md-6 mb-3">
                <label className="form-label fw-bold">Zip *</label>
                <input type="text" name="zip" className="form-control" value={formData.zip} onChange={handleChange} />
              </div>
              <div className="col-md-6 mb-3">
                <label className="form-label fw-bold">Phone *</label>
                <input type="text" name="phone" className="form-control" value={formData.phone} onChange={handleChange} />
              </div>
            </div>
            <button className="btn btn-primary w-100 py-2 fw-bold" onClick={() => handleNext('contact')}>Review Application</button>
          </div>
        )}

        {/* STEP 4: REVIEW */}
        {currentStep === 'review' && (
          <div>
            <h5 className="mb-3 text-primary border-bottom pb-2">Step 4: Review Your Details</h5>
            <div className="table-responsive mb-4">
              <table className="table table-bordered table-striped">
                <tbody>
                  {Object.entries(formData).map(([key, value]) => (
                    <tr key={key}>
                      <td className="fw-bold text-capitalize text-secondary" style={{ width: '40%' }}>
                        {key.replace(/([A-Z])/g, ' $1')}
                      </td>
                      <td>{key === 'password' ? '••••••••' : value || <em className="text-muted">Not provided</em>}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <button className="btn btn-success w-100 py-2 fs-5 fw-bold" onClick={() => handleNext('review')}>Review and Submit</button>
          </div>
        )}

        {/* SUCCESS SCREEN */}
        {currentStep === 'pending_admin_approval' && (
          <div className="text-center py-5">
            <div className="rounded-circle bg-success text-white d-inline-flex align-items-center justify-content-center mb-3" style={{ width: '90px', height: '90px', fontSize: '3.5rem' }}>
              ✓
            </div>
            <h3 className="text-success fw-bold">Submission Successful!</h3>
            <p className="text-muted fs-5 mt-2">
              Your registration is awaiting admin approval.
            </p>
          </div>
        )}

      </div>
    </div>
  );
}

// --- MAIN APP WRAPPER WITH NAVIGATION ---
export default function App() {
  return (
    <div>
      <nav className="navbar navbar-expand navbar-dark bg-dark mb-4">
        <div className="container">
          <span className="navbar-brand mb-0 h1">Registration System</span>
          <div className="navbar-nav ms-auto">
            <Link className="nav-link" to="/">Registration Wizard</Link>
            <Link className="nav-link active fw-bold text-warning" to="/admin">Admin Console</Link>
          </div>
        </div>
      </nav>

      <div className="container" style={{ maxWidth: '650px' }}>
        <Routes>
          <Route path="/" element={<RegistrationWizard />} />
          <Route path="/admin" element={<AdminDashboard />} />
        </Routes>
      </div>
    </div>
  );
}