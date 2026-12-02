import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';

/*
 * Students: first name, last name, group and the code the teacher writes on the board.
 * No registration and no password — the same name + group always opens the same account.
 * Teachers and admins: username + password ("I am a teacher").
 */

const remembered = () => { try { return localStorage.getItem('entry-group') || ''; } catch { return ''; } };

export default function Login() {
  const [mode, setMode] = useState('student');
  const [info, setInfo] = useState(null);            // { groups, code_required }
  const [s, setS] = useState({ first_name: '', last_name: '', group: remembered(), code: '' });
  const [t, setT] = useState({ username: '', password: '' });
  const [errors, setErrors] = useState({});
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();
  const params = new URLSearchParams(window.location.search);

  useEffect(() => {
    api.get('/users/entry/').then(r => {
      setInfo(r.data);
      // a remembered group that no longer exists is dropped
      setS(v => ({ ...v, group: r.data.groups.some(g => String(g.id) === v.group) ? v.group : '' }));
    }).catch(() => setInfo({ groups: [], code_required: true, failed: true }));
  }, []);

  const done = data => {
    login(data.user, data.token);
    const next = params.get('next');
    navigate(next && next.startsWith('/') && !next.startsWith('//') ? next : '/');
  };

  const enterStudent = async e => {
    e.preventDefault();
    setLoading(true); setError(''); setErrors({});
    try {
      const { data } = await api.post('/users/student-login/', s);
      try { localStorage.setItem('entry-group', s.group); } catch { /* ignore */ }
      done(data);
    } catch (err) {
      const d = err.response?.data;
      setErrors(d?.errors || {});
      setError(d?.errors ? '' : d?.error || 'Could not sign in. Check the internet connection.');
    } finally { setLoading(false); }
  };

  const enterTeacher = async e => {
    e.preventDefault();
    setLoading(true); setError('');
    try {
      const { data } = await api.post('/users/login/', t);
      done(data);
    } catch (err) {
      setError(err.response?.data?.error || 'Incorrect username or password');
    } finally { setLoading(false); }
  };

  const field = (name, label, props = {}) => (
    <div className="form-group">
      <label>{label}</label>
      <input value={s[name]} onChange={e => setS({ ...s, [name]: e.target.value })} {...props}
        style={errors[name] ? { borderColor: 'var(--accent)' } : undefined} />
      {errors[name] && <p className="error" style={{ marginTop: 4, fontSize: 12.5 }}>{errors[name]}</p>}
    </div>
  );

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 20 }}>
      <div style={{ width: '100%', maxWidth: 420 }}>
        <div style={{ textAlign: 'center', marginBottom: 26 }}>
          <img src="/al-jabr-logo.png" alt="AL-JABR" width="88" height="88"
            style={{ width: 88, height: 88, objectFit: 'contain', marginBottom: 10 }} />
          <div style={{ fontSize: 22, fontWeight: 700, color: 'var(--primary)' }}>AL-JABR IELTS Mock</div>
          <div style={{ fontSize: 14, color: 'var(--text2)', marginTop: 4 }}>
            {mode === 'student' ? 'Write your name and choose your group to start' : 'Teacher and admin sign in'}
          </div>
        </div>

        <div className="card" style={{ padding: 28 }}>
          {params.get('expired') && !error && (
            <p className="text-muted" style={{ marginBottom: 12 }}>You were signed out. Please sign in again to continue.</p>
          )}

          {mode === 'student' ? (
            <form onSubmit={enterStudent} noValidate>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                {field('first_name', 'First name', { placeholder: 'Ali', autoFocus: true, autoComplete: 'off' })}
                {field('last_name', 'Last name', { placeholder: 'Valiyev', autoComplete: 'off' })}
              </div>
              {info && info.groups.length > 0 && (
                <div className="form-group">
                  <label>Group / class</label>
                  <select value={s.group} onChange={e => setS({ ...s, group: e.target.value })}
                    style={errors.group ? { borderColor: 'var(--accent)' } : undefined}>
                    <option value="">Choose your group…</option>
                    {info.groups.map(g => <option key={g.id} value={g.id}>{g.name}</option>)}
                  </select>
                  {errors.group && <p className="error" style={{ marginTop: 4, fontSize: 12.5 }}>{errors.group}</p>}
                </div>
              )}
              {(!info || info.code_required) && field('code', 'Code from your teacher', {
                placeholder: '4 digits on the board', inputMode: 'numeric', maxLength: 8, autoComplete: 'off',
              })}
              {error && <p className="error" style={{ marginBottom: 12 }}>{error}</p>}
              <button type="submit" className="btn btn-primary" style={{ width: '100%', justifyContent: 'center', padding: 11 }} disabled={loading || !info}>
                {loading ? 'Signing in…' : 'Start'}
              </button>
              <p className="text-muted" style={{ marginTop: 14, fontSize: 12.5, textAlign: 'center' }}>
                Use the same name and group every time — your results are kept together.
              </p>
            </form>
          ) : (
            <form onSubmit={enterTeacher}>
              <div className="form-group">
                <label>Username</label>
                <input value={t.username} onChange={e => setT({ ...t, username: e.target.value })} placeholder="Enter username" required autoFocus />
              </div>
              <div className="form-group">
                <label>Password</label>
                <input type="password" value={t.password} onChange={e => setT({ ...t, password: e.target.value })} placeholder="••••••••" required />
              </div>
              {error && <p className="error" style={{ marginBottom: 12 }}>{error}</p>}
              <button type="submit" className="btn btn-primary" style={{ width: '100%', justifyContent: 'center', padding: 11 }} disabled={loading}>
                {loading ? 'Signing in…' : 'Sign in'}
              </button>
            </form>
          )}

          <p style={{ marginTop: 18, fontSize: 13, textAlign: 'center' }}>
            <button type="button" className="btn btn-ghost btn-sm" style={{ color: 'var(--primary)' }}
              onClick={() => { setMode(mode === 'student' ? 'teacher' : 'student'); setError(''); setErrors({}); }}>
              {mode === 'student' ? 'I am a teacher (sign in with a password)' : '← Back to student sign in'}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}
