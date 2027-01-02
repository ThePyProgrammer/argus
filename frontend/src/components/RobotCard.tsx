import type { RobotInfo } from '../stores/robotStore';
import { useControlStore } from '../stores/controlStore';
import { robotColor } from '../utils/palette';

interface RobotCardProps {
  robot: RobotInfo;
}

const CONTROLLER_HEALTH_BOOLEAN_KEYS = [
  'policy_loaded',
  'action_shape_valid',
  'nan_guard_ok',
] as const;

function controllerHealthLabel(controllerHealth: RobotInfo['controllerHealth']): string {
  if (controllerHealth?.policy_loaded === false) {
    return 'no policy';
  }

  const message = controllerHealth?.message;
  const trimmedMessage = typeof message === 'string' ? message.trim() : '';
  const hasKnownFailure = CONTROLLER_HEALTH_BOOLEAN_KEYS.some(
    (key) => controllerHealth?.[key] === false,
  );

  if (hasKnownFailure) {
    return trimmedMessage !== '' && trimmedMessage !== 'ok'
      ? trimmedMessage
      : 'degraded';
  }

  return 'ok';
}

export default function RobotCard({ robot }: RobotCardProps) {
  const color = robotColor(robot.colorIndex);
  const placingRobot = useControlStore((s) => s.placingRobot);
  const setPlacingRobot = useControlStore((s) => s.setPlacingRobot);

  const handleClick = () => {
    window.dispatchEvent(
      new CustomEvent('focus-robot', { detail: { robotId: robot.id } }),
    );
  };

  return (
    <div
      className="robot-card"
      onClick={handleClick}
      style={{
        padding: '8px 9px',
        marginBottom: '6px',
        background: 'var(--surface-raised)',
        borderRadius: '4px',
        cursor: 'pointer',
        borderLeft: `3px solid ${color}`,
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <span
          style={{
            width: '10px',
            height: '10px',
            borderRadius: '50%',
            background: 'var(--success)',
            display: 'inline-block',
            flexShrink: 0,
          }}
        />
        <span style={{ fontWeight: 600, fontSize: '12px' }}>{robot.id}</span>
        <span
          style={{
            marginLeft: 'auto',
            fontSize: '12px',
            color: 'var(--muted)',
            textTransform: 'capitalize',
          }}
        >
          {robot.action}
        </span>
      </div>
      <div style={{
        display: 'flex', justifyContent: 'space-between', marginTop: '6px',
        fontSize: '11px', color: 'var(--muted)',
      }}>
        <span>{robot.platformMetadata?.display_name ?? robot.platform}</span>
        <span style={{
          color: robot.disabled ? 'var(--danger)' : 'var(--success)',
          textTransform: 'capitalize',
          fontWeight: 600,
        }}>
          {robot.runtimeState}
        </span>
      </div>
      {robot.fallReason !== 'none' && (
        <div style={{ marginTop: '4px', fontSize: '11px', color: 'var(--warning)' }}>
          Fall: {robot.fallReason}
        </div>
      )}
      <div style={{
        display: 'flex', justifyContent: 'space-between', marginTop: '4px',
        fontSize: '11px', color: 'var(--muted)',
      }}>
        <span>
          Controller: {controllerHealthLabel(robot.controllerHealth)}
        </span>
        <span>Near misses: {robot.nearMissCount}</span>
      </div>
      <div style={{ marginTop: '4px', fontSize: '11px', color: robot.collisionCount > 0 ? 'var(--danger)' : 'var(--muted)' }}>
        Collisions: {robot.collisionCount}
      </div>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          marginTop: '6px',
          fontSize: '12px',
          color: 'var(--muted)',
        }}
      >
        <span>Coverage: {robot.coveragePct.toFixed(1)}%</span>
        <span>Voxels: {robot.voxelCount.toLocaleString()}</span>
      </div>
      {robot.motionFrozen && <div style={{ fontSize: 11, marginTop: 6, color: 'var(--muted)' }}>Stationary mode enabled</div>}
      {robot.navigationError && <div role="status" style={{ fontSize: 11, marginTop: 6, color: 'var(--danger)' }} title={robot.navigationError}>
        Autonomous navigation stopped · {robot.navigationError === 'pose_uncertainty_unavailable' ? 'pose/map uncertainty unavailable' : robot.navigationError.replace(/_/g, ' ')}
      </div>}
      {/* Scene description from VLM */}
      {robot.sceneDescription && (
        <div style={{
          marginTop: '6px', padding: '4px 6px', background: 'var(--surface-inset)',
          borderRadius: '4px', fontSize: '11px', color: 'var(--muted)',
          fontStyle: 'italic', lineHeight: '1.3',
        }}>
          🔍 {robot.sceneDescription}
        </div>
      )}

      {/* YOLO detections (Phase 2: detections_3d envelope) */}
      {(robot.detections_3d?.items.length ?? 0) > 0 && (
        <div style={{
          marginTop: '4px', fontSize: '11px', color: 'var(--muted)',
          display: 'flex', flexWrap: 'wrap', gap: '3px',
        }}>
          {(robot.detections_3d?.items ?? []).slice(0, 8).map((det, i) => (
            <span key={i} style={{
              padding: '1px 5px', background: 'var(--line)', borderRadius: '3px',
              fontSize: '10px',
            }}>
              {det.class_name} {(det.score * 100).toFixed(0)}%
            </span>
          ))}
          {(robot.detections_3d?.items.length ?? 0) > 8 && (
            <span style={{ fontSize: '10px', color: 'var(--muted)' }}>
              +{(robot.detections_3d?.items.length ?? 0) - 8} more
            </span>
          )}
        </div>
      )}

      <button
        onClick={(e) => {
          e.stopPropagation();
          setPlacingRobot(placingRobot === robot.id ? null : robot.id);
        }}
        style={{
          marginTop: '6px',
          padding: '4px 10px',
          width: '100%',
          border: placingRobot === robot.id ? '1px solid #ff9800' : '1px solid var(--muted)',
          borderRadius: '4px',
          cursor: 'pointer',
          fontSize: '11px',
          fontWeight: 600,
          background: placingRobot === robot.id ? '#4a2800' : 'var(--surface)',
          color: placingRobot === robot.id ? '#ff9800' : 'var(--muted)',
        }}
      >
        {placingRobot === robot.id ? 'Cancel — Click scene to place' : 'Send To...'}
      </button>
    </div>
  );
}
