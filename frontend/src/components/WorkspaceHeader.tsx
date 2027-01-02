import { useRobotStore } from '../stores/robotStore';
import { useControlStore } from '../stores/controlStore';
import { useSimulationStore } from '../stores/simulationStore';
import { useState } from 'react';
import { ConfirmModal } from './ConfirmModal';

export default function WorkspaceHeader() {
  const count = useRobotStore((s) => s.robots.size);
  const connected = useControlStore((s) => s.connected);
  const phase = useSimulationStore((s) => s.status.phase);
  const loading = ['loading', 'configuring', 'selecting', 'stopping'].includes(phase);
  const openRestart = useControlStore((s) => s.setRestartPickerOpen);
  const [confirmNew, setConfirmNew] = useState(false);
  const [requesting, setRequesting] = useState(false);
  const [error, setError] = useState('');

  async function configureNewSimulation() {
    setConfirmNew(false);
    setRequesting(true);
    setError('');
    try {
      const response = await fetch('/api/spawn/new', { method: 'POST' });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Could not configure a new simulation');
      useSimulationStore.getState().apply(data.status);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not configure a new simulation');
    } finally {
      setRequesting(false);
    }
  }
  return <header className="workspace-header">
    <span className="brand-word">ARGUS</span>
    <div className="workspace-session">
      {['ready', 'stopped', 'error', 'stopping'].includes(phase) && <button className="session-new-button" disabled={!connected || requesting || phase === 'stopping'} onClick={() => phase === 'ready' ? setConfirmNew(true) : void configureNewSimulation()}>New simulation</button>}
      <button className="quiet-button" disabled={!connected || loading || phase === 'stopped' || phase === 'error'} onClick={() => openRestart(true)}>Restart</button>
      {error && <span role="alert" style={{ color: 'var(--danger)' }}>{error}</span>}
      <span>{count} {count === 1 ? 'robot' : 'robots'}</span>
      <div className="connection-pill" role="status"><span className={`status-dot${connected ? ' connected' : ''}`} />{connected ? 'Connected' : 'Connecting'}</div>
    </div>
    {confirmNew && <ConfirmModal heading="Configure a new simulation?" body="This ends the current run and opens the pipeline editor with your previous configuration available to edit." confirmLabel="Stop & configure" cancelLabel="Cancel" onConfirm={configureNewSimulation} onCancel={() => setConfirmNew(false)} />}
  </header>;
}
