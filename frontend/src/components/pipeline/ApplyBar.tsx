import { useEffect, useMemo, useState } from 'react';
import { usePipelineStore } from '../../stores/pipelineStore';

import { ConfirmModal } from '../ConfirmModal';
import { RestartOverlay } from '../RestartOverlay';
import { PresetSelector } from './PresetSelector';
import type { PipelineConfig } from '../../utils/pipelineTypes';
import { validateGraph } from '../../utils/pipelineValidation';

interface HotApplyToastState {
  visible: boolean;
  changed: string[];
}

export function ApplyBar({ onConfigureStart, transitioning = false }: { onConfigureStart?: (pipeline: PipelineConfig) => void; transitioning?: boolean } = {}) {
  const isDirty = usePipelineStore((s) => s.isDirty);
  const nodes = usePipelineStore((s) => s.nodes);
  const edges = usePipelineStore((s) => s.edges);
  const validationErrors = useMemo(() => validateGraph(nodes, edges), [nodes, edges]);
  const isValid = validationErrors.length === 0;
  const isApplying = usePipelineStore((s) => s.isApplying);
  const hasNodes = nodes.length > 0;
  const disabled = transitioning || isApplying || !isValid || !hasNodes || (!onConfigureStart && !isDirty);

  const [showConfirm, setShowConfirm] = useState(false);
  const [showErrors, setShowErrors] = useState(false);
  const [applyError, setApplyError] = useState<string | null>(null);
  const [hotToast, setHotToast] = useState<HotApplyToastState>({ visible: false, changed: [] });

  // Auto-dismiss toast after 3000ms (UI-SPEC Lifetime 3000ms + 200ms fade).
  useEffect(() => {
    if (!hotToast.visible) return;
    const timeoutId = window.setTimeout(() => {
      setHotToast((prev) => ({ ...prev, visible: false }));
    }, 3000);
    return () => window.clearTimeout(timeoutId);
  }, [hotToast.visible]);

  function handleApplyClick() {
    usePipelineStore.getState().validate();
    const store = usePipelineStore.getState();
    if (!store.isValid) {
      setShowErrors(true);
      return;
    }
    if (onConfigureStart) onConfigureStart(store.serializeForApply());
    else setShowConfirm(true);
  }

  function handleConfirmApply() {
    setShowConfirm(false);
    setApplyError(null);
    const store = usePipelineStore.getState();
    store.setIsApplying(true);
    const config = store.serializeForApply();

    fetch('/api/pipeline/apply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ nodes: config.nodes, edges: config.edges }),
    })
      .then((res) => {
        if (!res.ok) throw new Error(`Apply failed: ${res.status}`);
        return res.json();
      })
      .then((body) => {
        usePipelineStore.getState().markApplied();
        if (body && body.status === 'hot-applied') {
          // Phase 7 DET-PIPELINE-05 — no restart happened; clear isApplying now
          // (Pitfall 5: no slam_restart_complete WS will fire).
          usePipelineStore.getState().setIsApplying(false);
          const changed = Array.isArray(body.changed) ? (body.changed as string[]) : [];
          setHotToast({ visible: true, changed });
        }
        // status === 'restarting': isApplying cleared by slam_restart_complete WS handler
        // in useWebSocket.ts (existing behavior preserved).
      })
      .catch((err) => {
        setApplyError(err.message ?? 'Pipeline apply failed');
        usePipelineStore.getState().setIsApplying(false);
      });
  }

  const containerStyle: React.CSSProperties = {
    height: 48,
    background: 'var(--surface)',
    borderTop: '1px solid var(--line)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: '0 16px',
    position: 'relative',
  };

  const errorListStyle: React.CSSProperties = {
    position: 'absolute',
    bottom: '100%',
    right: 16,
    background: 'var(--surface-raised)',
    border: '1px solid var(--danger)',
    padding: 8,
    borderRadius: 4,
    marginBottom: 4,
    maxWidth: 400,
    maxHeight: 200,
    overflowY: 'auto',
    zIndex: 50,
  };

  // Hot-apply toast — UI-SPEC Hot-Apply Toast Pixel Spec.
  const hotToastStyle: React.CSSProperties = {
    position: 'absolute',
    bottom: '100%',
    left: 16,
    background: 'var(--accent-wash)',
    border: '1px solid var(--success)',
    borderRadius: 4,
    padding: '8px 12px',
    marginBottom: 4,
    minWidth: 240,
    maxWidth: 480,
    zIndex: 50,
    display: 'flex',
    flexDirection: 'column',
    gap: 2,
    cursor: 'pointer',
  };

  return (
    <div style={containerStyle}>
      {/* Left side: preset + modified indicator */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
        <PresetSelector />
        {isDirty && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
            <div
              style={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                background: '#ff9800',
              }}
            />
            <span style={{ fontSize: 11, color: '#ff9800' }}>Modified</span>
          </div>
        )}
      </div>

      {/* Right side: validation + apply */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
        {/* Validation status */}
        {!hasNodes ? (
          <span style={{ fontSize: 11, color: 'var(--muted)' }}>Choose a pipeline</span>
        ) : isValid ? (
          <span style={{ fontSize: 11, color: 'var(--success)' }}>Pipeline valid</span>
        ) : (
          <button
            type="button"
            className="pipeline-validation-error"
            aria-expanded={showErrors}
            onClick={() => setShowErrors(!showErrors)}
          >
            {validationErrors.length} validation error{validationErrors.length !== 1 ? 's' : ''}
          </button>
        )}

        {/* Apply error inline */}
        {applyError && (
          <span style={{ fontSize: 11, color: 'var(--danger)' }}>{applyError}</span>
        )}

        {/* Apply button */}
        <button
          className="pipeline-primary-action"
          onClick={handleApplyClick}
          disabled={disabled}
        >
          {onConfigureStart ? 'Choose scene & start' : 'Apply Pipeline'}
        </button>
      </div>

      {/* Error list popup */}
      {showErrors && validationErrors.length > 0 && (
        <div style={errorListStyle}>
          {validationErrors.map((err, i) => (
            <div key={i} style={{ fontSize: 11, color: 'var(--danger)', marginBottom: 4 }}>
              {err.nodeId && (
                <span style={{ color: 'var(--muted)', marginRight: 4 }}>[{err.nodeId}]</span>
              )}
              {err.message}
            </div>
          ))}
        </div>
      )}

      {/* Hot-apply success toast — Phase 7 DET-PIPELINE-05 */}
      {hotToast.visible && (
        <div
          style={hotToastStyle}
          role="status"
          aria-live="polite"
          onClick={() => setHotToast((p) => ({ ...p, visible: false }))}
        >
          <div style={{
            fontSize: 11,
            fontWeight: 600,
            color: 'var(--accent)',
            lineHeight: 1.4,
            display: 'flex',
            alignItems: 'center',
          }}>
            <span style={{ color: 'var(--success)', marginRight: 6, fontSize: 12 }}>{'\u2713'}</span>
            Pipeline updated in place
          </div>
          {hotToast.changed.length > 0 && (
            <div style={{
              fontSize: 10,
              fontWeight: 400,
              color: 'var(--muted)',
              lineHeight: 1.4,
              marginTop: 2,
            }}>
              {hotToast.changed.join(' \u00b7 ')}
            </div>
          )}
        </div>
      )}

      {/* Confirm modal */}
      {showConfirm && (
        <ConfirmModal
          heading="Apply Pipeline"
          body="Apply pipeline configuration? This will restart the simulation."
          confirmLabel="Apply"
          cancelLabel="Cancel"
          onConfirm={handleConfirmApply}
          onCancel={() => setShowConfirm(false)}
        />
      )}

      {/* Restart overlay */}
      {isApplying && <RestartOverlay subsystem="slam" name="pipeline configuration" />}
    </div>
  );
}
