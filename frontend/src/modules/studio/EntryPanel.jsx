import { useEffect, useState } from 'react';
import api from '../../services/api';
import { errText } from './studioKit';

/* Studio: the code students type to enter, and the groups they choose from. */
export default function EntryPanel() {
  const [entry, setEntry] = useState(null);
  const [groups, setGroups] = useState([]);
  const [hours, setHours] = useState('3');
  const [newName, setNewName] = useState('');
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);
  const [big, setBig] = useState(false);

  const load = () => {
    api.get('/studio/entry/').then(r => setEntry(r.data)).catch(() => {});
    api.get('/studio/groups/').then(r => setGroups(r.data)).catch(() => {});
  };
  useEffect(load, []);

  const act = async fn => {
    setBusy(true); setMsg('');
    try { await fn(); } catch (e) { setMsg(errText(e)); } finally { setBusy(false); }
  };
  const newCode = () => act(async () => setEntry((await api.post('/studio/entry/new-code/', { hours })).data));
  const toggleRequired = () => act(async () => setEntry((await api.post('/studio/entry/', { code_required: !entry.code_required })).data));
  const addGroup = e => {
    e.preventDefault();
    act(async () => { await api.post('/studio/groups/', { name: newName }); setNewName(''); load(); });
  };
  const toggleGroup = g => act(async () => { await api.patch(`/studio/groups/${g.id}/`, { is_active: !g.is_active }); load(); });

  if (!entry) return null;
  const code = entry.code;
  const until = code ? new Date(code.expires_at).toLocaleString([], { weekday: 'short', hour: '2-digit', minute: '2-digit' }) : '';

  return (
    <div className="card" style={{ padding: 20, marginBottom: 22 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 16, flexWrap: 'wrap' }}>
        <div style={{ minWidth: 240, flex: 1 }}>
          <h3 style={{ fontSize: 16, marginBottom: 4 }}>Student entry</h3>
          <p className="text-muted" style={{ fontSize: 13, marginBottom: 12 }}>
            Students write their name, choose their group{entry.code_required ? ' and type this code' : ''}. No passwords.
          </p>
          {entry.code_required ? (
            code ? (
              <div style={{ display: 'flex', alignItems: 'center', gap: 14, flexWrap: 'wrap' }}>
                <button onClick={() => setBig(true)} title="Show on the projector" style={{
                  fontSize: 38, fontWeight: 800, letterSpacing: '0.18em', padding: '4px 14px', borderRadius: 10,
                  border: '2px solid var(--primary)', background: 'var(--primary-light)', color: 'var(--primary)', cursor: 'zoom-in',
                }}>{code.code}</button>
                <span className="text-muted" style={{ fontSize: 13 }}>works until {until}<br />click the code to show it big</span>
              </div>
            ) : <p style={{ fontSize: 14, color: 'var(--accent)', fontWeight: 600 }}>No code yet — students cannot enter. Make one below.</p>
          ) : <p style={{ fontSize: 14, color: 'var(--green)', fontWeight: 600 }}>Students enter without a code (practice mode).</p>}
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8, alignItems: 'flex-end' }}>
          {entry.code_required && (
            <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
              <select value={hours} onChange={e => setHours(e.target.value)} className="st-link-in" style={{ minWidth: 0, flex: 'none', width: 'auto' }}>
                <option value="2">for 2 hours</option>
                <option value="3">for 3 hours</option>
                <option value="12">for today</option>
                <option value="168">for 7 days</option>
              </select>
              <button className="btn btn-primary btn-sm" disabled={busy} onClick={newCode}>{code ? 'New code' : 'Make a code'}</button>
            </div>
          )}
          <label style={{ display: 'flex', gap: 6, alignItems: 'center', fontSize: 13, cursor: 'pointer' }}>
            <input type="checkbox" checked={entry.code_required} onChange={toggleRequired} disabled={busy} />
            Students need a code
          </label>
        </div>
      </div>

      <div style={{ borderTop: '1px solid var(--border)', marginTop: 16, paddingTop: 14 }}>
        <div style={{ fontWeight: 600, fontSize: 14, marginBottom: 8 }}>Groups</div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 10 }}>
          {groups.length === 0 && <span className="text-muted" style={{ fontSize: 13 }}>No groups yet. Without groups students only write their name.</span>}
          {groups.map(g => (
            <span key={g.id} className="st-chip" style={{
              display: 'inline-flex', alignItems: 'center', gap: 6, padding: '4px 10px', fontSize: 13,
              background: g.is_active ? 'var(--primary-light)' : 'var(--bg2)', color: g.is_active ? 'var(--primary)' : 'var(--text2)',
              textDecoration: g.is_active ? 'none' : 'line-through', marginLeft: 0,
            }}>
              {g.name} <span style={{ fontWeight: 400 }}>· {g.students}</span>
              <button onClick={() => toggleGroup(g)} disabled={busy} title={g.is_active ? 'Hide from the list' : 'Show again'}
                style={{ border: 'none', background: 'none', cursor: 'pointer', color: 'inherit', fontSize: 14, padding: 0 }}>
                {g.is_active ? '×' : '↺'}
              </button>
            </span>
          ))}
        </div>
        <form onSubmit={addGroup} style={{ display: 'flex', gap: 6, maxWidth: 360 }}>
          <input className="st-link-in" value={newName} onChange={e => setNewName(e.target.value)} placeholder='New group, e.g. "IELTS-1" or "11-A"' />
          <button className="btn btn-outline btn-sm" disabled={busy || !newName.trim()}>Add</button>
        </form>
        {msg && <p className="error" style={{ marginTop: 8, fontSize: 13 }}>{msg}</p>}
      </div>

      {big && code && (
        <div onClick={() => setBig(false)} style={{ position: 'fixed', inset: 0, zIndex: 600, background: '#111827', color: '#fff',
          display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', cursor: 'zoom-out' }}>
          <div style={{ fontSize: 'min(9vw, 64px)', opacity: 0.8, marginBottom: 10 }}>Code</div>
          <div style={{ fontSize: 'min(32vw, 280px)', fontWeight: 800, letterSpacing: '0.12em' }}>{code.code}</div>
          <div style={{ fontSize: 18, opacity: 0.7, marginTop: 14 }}>Click anywhere to close</div>
        </div>
      )}
    </div>
  );
}
