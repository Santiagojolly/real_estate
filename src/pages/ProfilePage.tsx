import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import PageWrapper from '../components/PageWrapper';
import { getStoredUser, apiSignOut } from '../api';
import './InnerPages.css';

export default function ProfilePage() {
  const navigate = useNavigate();
  const user = getStoredUser();
  const [name, setName] = useState(user?.fullName || '');
  const [email] = useState(user?.email || '');
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    const updated = { ...user, fullName: name };
    localStorage.setItem('user', JSON.stringify(updated));
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const handleLogout = () => {
    apiSignOut();
    navigate('/');
  };

  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="inner-page">
        <div className="container" style={{ maxWidth: '560px', paddingTop: '20px' }}>
          <h1 style={{ fontSize: '22px', fontWeight: 800, marginBottom: '4px' }}>👤 Profile</h1>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', marginBottom: '24px' }}>Manage your account settings</p>

          <div style={{ background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: 'var(--radius-lg)', padding: '28px' }}>
            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', fontSize: '13px', fontWeight: 600, marginBottom: '6px' }}>Full Name</label>
              <input
                type="text"
                value={name}
                onChange={e => setName(e.target.value)}
                style={{ width: '100%', padding: '11px 14px', borderRadius: 'var(--radius)', border: '1px solid var(--border)', fontSize: '14px' }}
              />
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', fontSize: '13px', fontWeight: 600, marginBottom: '6px' }}>Email</label>
              <input
                type="email"
                value={email}
                disabled
                style={{ width: '100%', padding: '11px 14px', borderRadius: 'var(--radius)', border: '1px solid var(--border)', fontSize: '14px', background: 'var(--bg-alt)', color: 'var(--text-muted)' }}
              />
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', fontSize: '13px', fontWeight: 600, marginBottom: '6px' }}>Workspace</label>
              <div style={{ padding: '11px 14px', borderRadius: 'var(--radius)', border: '1px solid var(--border)', background: 'var(--bg-alt)', fontSize: '14px', color: 'var(--text-muted)' }}>
                LAIS Kerala — Land Acquisition Intelligence
              </div>
            </div>

            <div style={{ display: 'flex', gap: '10px' }}>
              <button className="btn btn-primary" onClick={handleSave}>
                {saved ? '✓ Saved' : 'Save Changes'}
              </button>
              <button className="btn btn-outline" onClick={() => navigate('/dashboard')}>
                Back to Dashboard
              </button>
            </div>
          </div>

          <div style={{ marginTop: '20px', background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: 'var(--radius-lg)', padding: '20px' }}>
            <h3 style={{ fontSize: '14px', fontWeight: 700, marginBottom: '12px', color: 'var(--red)' }}>Danger Zone</h3>
            <button className="btn btn-outline" style={{ borderColor: 'var(--red)', color: 'var(--red)' }} onClick={handleLogout}>
              Sign Out
            </button>
          </div>
        </div>
      </main>
    </PageWrapper>
  );
}
