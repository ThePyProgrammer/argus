import {
  ReactFlow,
  ReactFlowProvider,
  MiniMap,
  Background,
  BackgroundVariant,
  useReactFlow,
} from '@xyflow/react';
import type { Connection, IsValidConnection } from '@xyflow/react';
import type { PipelineEdge } from '../../utils/pipelineTypes';
import '@xyflow/react/dist/style.css';
import { useCallback, useEffect, useRef } from 'react';

import { nodeTypes } from './PipelineNode';
import { edgeTypes } from './EdgeAnimated';
import { usePipelineStore } from '../../stores/pipelineStore';

/**
 * Inner editor component (must be inside ReactFlowProvider to use useReactFlow).
 */
function PipelineEditorInner() {
  const nodes = usePipelineStore((s) => s.nodes);
  const edges = usePipelineStore((s) => s.edges);
  const onNodesChange = usePipelineStore((s) => s.onNodesChange);
  const onEdgesChange = usePipelineStore((s) => s.onEdgesChange);
  const onConnect = usePipelineStore((s) => s.onConnect);
  const addNode = usePipelineStore((s) => s.addNode);
  const selectNode = usePipelineStore((s) => s.selectNode);

  // Connection validation: read from store getState to avoid stale closure (Pitfall 4)
  const isValidConnection: IsValidConnection<PipelineEdge> = useCallback((connection: Connection | PipelineEdge) => {
    const currentNodes = usePipelineStore.getState().nodes;
    const sourceNode = currentNodes.find((n) => n.id === connection.source);
    const targetNode = currentNodes.find((n) => n.id === connection.target);
    if (!sourceNode || !targetNode) return false;

    const sourcePort = sourceNode.data.outputs.find(
      (p) => p.id === connection.sourceHandle,
    );
    const targetPort = targetNode.data.inputs.find(
      (p) => p.id === connection.targetHandle,
    );
    if (!sourcePort || !targetPort) return false;

    return sourcePort.dataType === targetPort.dataType;
  }, []);

  // Drag-and-drop from palette (Pattern 3 from RESEARCH.md)
  const { screenToFlowPosition, fitView } = useReactFlow();
  const canvas = useRef<HTMLDivElement>(null);

  // Keep the full graph in view when a surrounding panel changes the canvas width.
  useEffect(() => {
    const element = canvas.current;
    if (!element) return;
    let width = element.clientWidth;
    let frame = 0;
    const observer = new ResizeObserver(() => {
      const nextWidth = element.clientWidth;
      if (nextWidth > 0 && nextWidth !== width) {
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(() => { void fitView({ padding: 0.15 }); });
      }
      width = nextWidth;
    });
    observer.observe(element);
    return () => {
      observer.disconnect();
      cancelAnimationFrame(frame);
    };
  }, [fitView]);

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault();
      const rawData = event.dataTransfer.getData('application/pipeline-node');
      if (!rawData) return;
      const { defKey, registryName, registrySchema } = JSON.parse(rawData);
      const position = screenToFlowPosition({
        x: event.clientX,
        y: event.clientY,
      });
      addNode(defKey, position, registryName, registrySchema);
    },
    [screenToFlowPosition, addNode],
  );

  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
  }, []);

  // Click canvas to deselect node
  const onPaneClick = useCallback(() => {
    selectNode(null);
  }, [selectNode]);

  return (
    <div
      ref={canvas}
      className="pipeline-canvas"
      style={{ width: '100%', height: '100%', background: 'var(--surface-inset)' }}
      onDrop={onDrop}
      onDragOver={onDragOver}
    >
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        nodeTypes={nodeTypes}
        edgeTypes={edgeTypes}
        isValidConnection={isValidConnection}
        defaultEdgeOptions={{ type: 'animated' }}
        onPaneClick={onPaneClick}
        fitView
        minZoom={0.1}
        proOptions={{ hideAttribution: true }}
      >
        <MiniMap
          style={{
            width: 160,
            height: 120,
            bottom: 16,
            right: 16,
            backgroundColor: 'var(--surface-inset)',
            border: '1px solid rgba(255, 255, 255, 0.1)',
            borderRadius: 8,
            boxShadow: '0 4px 16px rgba(0, 0, 0, 0.5)',
          }}
          nodeStrokeWidth={3}
          nodeColor="var(--surface-raised)"
          maskColor="rgba(10, 10, 20, 0.7)"
          pannable
          zoomable
        />
        <Background variant={BackgroundVariant.Dots} color="var(--surface)" gap={20} />
      </ReactFlow>
    </div>
  );
}

/**
 * Root React Flow canvas wrapper.
 * Wraps inner editor in ReactFlowProvider as required by @xyflow/react.
 */
export function PipelineEditor() {
  return (
    <ReactFlowProvider>
      <PipelineEditorInner />
    </ReactFlowProvider>
  );
}
