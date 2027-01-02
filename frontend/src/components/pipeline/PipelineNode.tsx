import { Position } from '@xyflow/react';
import type { NodeProps } from '@xyflow/react';
import { PortHandle } from './PortHandle';
import { usePipelineStore } from '../../stores/pipelineStore';
import type { PipelineNodeData } from '../../utils/pipelineTypes';

// Status badge colors
const STATUS_COLORS: Record<string, string> = {
  idle: '#666666',
  processing: 'var(--success)',
  error: 'var(--danger)',
  initializing: 'var(--accent)',
};

// Pulsing animation for initializing status via CSS keyframes
const pulseKeyframes = `
@keyframes pipeline-node-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}
`;

// Inject keyframes once
let stylesInjected = false;
function injectStyles() {
  if (stylesInjected || typeof document === 'undefined') return;
  const style = document.createElement('style');
  style.textContent = pulseKeyframes;
  document.head.appendChild(style);
  stylesInjected = true;
}

/**
 * Custom React Flow node component.
 * Renders colored header, typed port handles, inline primary params, and status badge.
 */
function PipelineNodeComponent({ data, selected, id }: NodeProps) {
  injectStyles();

  const nodeData = data as unknown as PipelineNodeData;
  const nodeStatuses = usePipelineStore((s) => s.nodeStatuses);
  const selectNode = usePipelineStore((s) => s.selectNode);

  const status = (nodeStatuses[id] ?? nodeData.status) as string;
  const statusColor = STATUS_COLORS[status] ?? STATUS_COLORS.idle;
  const isInitializing = status === 'initializing';

  // Extract primary params from schema (max 3)
  const primaryParams: Array<{ key: string; schema: Record<string, unknown>; value: unknown }> = [];
  if (nodeData.parameterSchema) {
    const props = (nodeData.parameterSchema as Record<string, unknown>).properties as
      | Record<string, Record<string, unknown>>
      | undefined;
    if (props) {
      for (const [key, schemaProp] of Object.entries(props)) {
        if (schemaProp.primary === true && primaryParams.length < 3) {
          primaryParams.push({ key, schema: schemaProp, value: nodeData.paramValues[key] });
        }
      }
    }
  }

  const handleClick = () => {
    selectNode(id);
  };

  return (
    <div
      className="pipeline-node-card"
      onClick={handleClick}
      style={{
        background: selected ? 'var(--accent-wash)' : 'var(--surface-raised)',
        border: selected ? '2px solid var(--accent)' : '1px solid var(--line)',
        borderRadius: '8px',
        minWidth: '220px',
        maxWidth: '320px',
        position: 'relative',
        cursor: 'pointer',
      }}
    >
      {/* Header bar */}
      <div
        style={{
          background: nodeData.headerColor,
          minHeight: '28px',
          padding: '5px 8px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          borderRadius: '6px 6px 0 0',
        }}
      >
        <span style={{ fontSize: '11px', fontWeight: 600, color: '#ffffff', lineHeight: 1.35, marginRight: 8, overflowWrap: 'anywhere' }}>
          {nodeData.label}
        </span>
        <span
          aria-live="polite"
          aria-label={`Status: ${status}`}
          style={{
            width: '8px',
            height: '8px',
            borderRadius: '50%',
            background: statusColor,
            display: 'inline-block',
            flexShrink: 0,
            animation: isInitializing ? 'pipeline-node-pulse 1.5s ease-in-out infinite' : undefined,
          }}
        />
      </div>

      {/* Node body */}
      <div className="pipeline-node-body">
        {Array.from({ length: Math.max(nodeData.inputs.length, nodeData.outputs.length) }, (_, index) => {
          const input = nodeData.inputs[index];
          const output = nodeData.outputs[index];
          return (
            <div className="pipeline-port-row" key={index}>
              {input ? <PortHandle port={input} type="target" position={Position.Left} /> : <span />}
              {output ? <PortHandle port={output} type="source" position={Position.Right} /> : <span />}
            </div>
          );
        })}

        {/* Inline primary params */}
        {primaryParams.length > 0 && (
          <div className="pipeline-node-params">
            {primaryParams.map(({ key, schema, value }) => {
              const liveTunable = schema.live_tunable === true;
              const numValue = typeof value === 'number' ? value : Number(schema.default ?? 0);
              const isBool = schema.type === 'boolean';

              return (
                <div
                  key={key}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                    marginBottom: '4px',
                  }}
                >
                  <span style={{ fontSize: '11px', fontWeight: 600, color: 'var(--muted)', minWidth: '60px' }}>
                    {key}
                  </span>
                  <span style={{ fontSize: '9px', color: liveTunable ? 'var(--accent)' : 'var(--muted)' }} title={liveTunable ? 'Changes apply live' : 'Requires restart'}>
                    {liveTunable ? 'Live' : 'Restart'}
                  </span>
                  {isBool ? (
                    <div
                      style={{
                        width: '28px',
                        height: '14px',
                        borderRadius: '7px',
                        background: value ? 'var(--success)' : 'var(--line-strong)',
                        position: 'relative',
                      }}
                    >
                      <div
                        style={{
                          width: '10px',
                          height: '10px',
                          borderRadius: '50%',
                          background: '#fff',
                          position: 'absolute',
                          top: '2px',
                          left: value ? '16px' : '2px',
                          transition: 'left 0.15s',
                        }}
                      />
                    </div>
                  ) : (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '4px', flex: 1 }}>
                      <div
                        style={{
                          flex: 1,
                          height: '4px',
                          background: 'var(--line-strong)',
                          borderRadius: '2px',
                          position: 'relative',
                          minWidth: '60px',
                        }}
                      >
                        <div
                          style={{
                            position: 'absolute',
                            left: 0,
                            top: 0,
                            height: '4px',
                            borderRadius: '2px',
                            background: 'var(--button-primary)',
                            width: `${Math.min(100, Math.max(0, ((numValue - Number(schema.minimum ?? 0)) / (Number(schema.maximum ?? 1) - Number(schema.minimum ?? 0))) * 100))}%`,
                          }}
                        />
                      </div>
                      <span style={{ fontSize: '10px', color: 'var(--muted)', minWidth: '30px', textAlign: 'right' }}>
                        {typeof numValue === 'number' ? numValue.toFixed(numValue % 1 === 0 ? 0 : 2) : numValue}
                      </span>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}

      </div>
    </div>
  );
}

// CRITICAL: nodeTypes defined at MODULE scope (not inside a component) to prevent remount -- Pitfall 1
export const nodeTypes = { pipeline: PipelineNodeComponent };

export { PipelineNodeComponent };
