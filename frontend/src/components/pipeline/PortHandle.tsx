import { Handle, Position } from '@xyflow/react';
import type { PortDef } from '../../utils/pipelineTypes';
import { PORT_COLORS, PORT_SHAPES } from '../../utils/nodeDefinitions';

interface PortHandleProps {
  port: PortDef;
  type: 'source' | 'target';
  position: Position;
}

/**
 * Custom React Flow Handle with typed socket visuals.
 * Colors and shapes per data type (see UI-SPEC port data type table).
 */
export function PortHandle({ port, type, position }: PortHandleProps) {
  const color = PORT_COLORS[port.dataType];
  const shape = PORT_SHAPES[port.dataType];

  const isDiamond = shape === 'diamond';
  const isSquare = shape === 'square';

  const size = isDiamond ? 10 : 12;
  const borderRadius = isDiamond ? '2px' : isSquare ? '2px' : '50%';
  const isInput = type === 'target';
  const transform = isDiamond
    ? `translate(${isInput ? '-50%' : '50%'}, -50%) rotate(45deg)`
    : undefined;

  return (
    <div className={`pipeline-port ${isInput ? 'pipeline-port-input' : 'pipeline-port-output'}`}>
      <Handle
        type={type}
        position={position}
        id={port.id}
        style={{
          background: color,
          width: `${size}px`,
          height: `${size}px`,
          borderRadius,
          transform,
          border: '2px solid var(--surface-inset)',
          top: '50%',
          position: 'absolute',
        }}
      />
      <span className="pipeline-port-label">{port.label}</span>
    </div>
  );
}
