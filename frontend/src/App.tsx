import { useState, useEffect } from 'react';
import { useWebSocket } from './hooks/useWebSocket';
import Sidebar from './components/Sidebar';
import CameraStrip from './components/CameraStrip';
import SceneViewer from './components/SceneViewer';
import MetricsPanel from './components/MetricsPanel';
import { ViewToggle } from './components/ViewToggle';
import type { ViewMode } from './components/ViewToggle';
import { PipelineEditor } from './components/pipeline/PipelineEditor';
import { NodePalette } from './components/pipeline/NodePalette';
import { NodeInspector } from './components/pipeline/NodeInspector';
import { ApplyBar } from './components/pipeline/ApplyBar';
import { Minimap2D } from './components/Minimap2D';
import StartupSpawnPicker from './components/StartupSpawnPicker';
import WorkspaceHeader from './components/WorkspaceHeader';
import SimulationStatus from './components/SimulationStatus';
import CollapsiblePanel from './components/CollapsiblePanel';
import { usePipelineStore } from './stores/pipelineStore';
import { useSimulationStore } from './stores/simulationStore';
import { deserializeGraph } from './utils/pipelineSerializer';
import { NODE_DEFINITIONS } from './utils/nodeDefinitions';
import type { PipelineNode, PipelineEdge, PipelineConfig, RegistryNode } from './utils/pipelineTypes';

function InspectorWrapper({ collapsed, onToggle }: { collapsed: boolean; onToggle: () => void }) {
  const selectedNodeId = usePipelineStore((s) => s.selectedNodeId);
  if (!selectedNodeId) return null;
  return (
    <CollapsiblePanel title="Inspector" label="node inspector" side="right" className="pipeline-inspector-panel" collapsed={collapsed} onToggle={onToggle}>
      <NodeInspector />
    </CollapsiblePanel>
  );
}

/**
 * Root layout: CSS Grid with named areas.
 * "viewer sidebar" (top row, viewer takes ~70% width)
 * "cameras cameras" (bottom row, collapsible)
 */
export default function App() {
  // Establish WebSocket connection on mount
  useWebSocket();

  const [activeView, setActiveView] = useState<ViewMode>('pipeline');
  const [startupPipeline, setStartupPipeline] = useState<PipelineConfig | null>(null);
  const status = useSimulationStore((s) => s.status);
  const configuring = status.phase === 'configuring';
  const stopping = status.phase === 'stopping';
  const [paletteCollapsed, setPaletteCollapsed] = useState(false);
  const [inspectorCollapsed, setInspectorCollapsed] = useState(false);
  const [sessionCollapsed, setSessionCollapsed] = useState(false);
  const [registryNodes, setRegistryNodes] = useState<RegistryNode[]>([]);

  useEffect(() => {
    if (configuring) {
      setActiveView('pipeline');
      setStartupPipeline(null);
    }
  }, [configuring]);

  // Fetch node catalog and load default preset when switching to pipeline view
  useEffect(() => {
    if (activeView === 'pipeline') {
      fetch('/api/pipeline/node-catalog')
        .then((r) => r.json())
        .then((data) => {
          const regNodes = (data.nodes ?? [])
            .filter((n: Record<string, unknown>) => n.registryName)
            .map((n: Record<string, unknown>) => ({
              type: n.type as string,
              label: n.label as string,
              category: n.category as RegistryNode['category'],
              parameterSchema: n.parameterSchema as Record<string, unknown> | null,
              registryName: n.registryName as string,
              available: n.available !== false,
            }));
          setRegistryNodes(regNodes);
          // Phase 7 D-02: also populate pipelineStore for NodeInspector backend dropdown.
          usePipelineStore.getState().setAvailableRegistryNodes(regNodes);
          // Show the complete perception graph when its default detector is installed.
          const preset = regNodes.some((node: RegistryNode) => node.type === 'detector_yolov11' && node.available)
            ? 'perception_rgbd' : 'default_icp';
          if (usePipelineStore.getState().nodes.length === 0) {
            return fetch(`/api/pipeline/presets/${preset}`);
          }
          return null;
        })
          .then((r) => {
            if (r === null) return null;
            if (!r.ok) throw new Error(`preset fetch failed: ${r.status}`);
            return r.json();
          })
          .then((data) => {
            if (data?.nodes && data.edges && usePipelineStore.getState().nodes.length === 0) {
              const { nodes, edges } = deserializeGraph(
                { nodes: data.nodes, edges: data.edges },
                NODE_DEFINITIONS,
              );
              usePipelineStore.getState().loadPresetGraph(
                nodes as PipelineNode[],
                edges as PipelineEdge[],
                data.name ?? 'Default ICP',
              );
            }
          })
          .catch(() => {});
    }
  }, [activeView]);

  return (
    <div className={`app-container${configuring || stopping ? ' configuring' : sessionCollapsed ? ' sidebar-collapsed' : ''}`}>
      <WorkspaceHeader />
      <SimulationStatus />
      <StartupSpawnPicker pipeline={startupPipeline} onCancel={() => setStartupPipeline(null)} onStarted={() => {
        usePipelineStore.getState().markApplied();
        setStartupPipeline(null);
        setActiveView('3d');
      }} />
      <div className="viewer-area" id="scene-container" style={{ position: 'relative' }}>
        <ViewToggle activeView={configuring || stopping ? 'pipeline' : activeView} onViewChange={setActiveView} configuring={configuring || stopping} setupMessage={status.message} />
        <div style={{ width: '100%', height: 'calc(100% - 34px)', display: !configuring && !stopping && activeView === '3d' ? 'block' : 'none', position: 'relative' }}>
          {!configuring && !stopping && <><SceneViewer /><Minimap2D /></>}
        </div>
        <div style={{ width: '100%', height: 'calc(100% - 34px)', display: configuring || stopping || activeView === 'pipeline' ? 'flex' : 'none', flexDirection: 'column' }}>
          <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
            <CollapsiblePanel title="Nodes" label="node palette" side="left" className="pipeline-palette-panel" collapsed={paletteCollapsed} onToggle={() => setPaletteCollapsed(c => !c)}>
              <NodePalette registryNodes={registryNodes} />
            </CollapsiblePanel>
            <div style={{ flex: 1, minWidth: 0, position: 'relative' }}>
              <PipelineEditor />
            </div>
            <InspectorWrapper collapsed={inspectorCollapsed} onToggle={() => setInspectorCollapsed(c => !c)} />
          </div>
          <ApplyBar onConfigureStart={configuring ? setStartupPipeline : undefined} transitioning={['stopping', 'loading', 'stopped', 'error'].includes(status.phase)} />
        </div>
      </div>
      {!configuring && !stopping && <>
        <CollapsiblePanel title="Session controls" label="session sidebar" side="right" className="sidebar-area"
          collapsed={sessionCollapsed} onToggle={() => setSessionCollapsed(c => !c)}>
          <Sidebar />
        </CollapsiblePanel>
        <div className="metrics-area"><MetricsPanel /></div>
        <div className="camera-strip-area"><CameraStrip /></div>
      </>}
    </div>
  );
}
