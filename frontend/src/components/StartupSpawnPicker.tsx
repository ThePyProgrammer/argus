import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { buildSceneGeometry } from '../utils/sceneGeometry';
import { OKABE_ITO } from '../utils/palette';
import { useControlStore } from '../stores/controlStore';
import { useSimulationStore } from '../stores/simulationStore';
import { useRobotStore } from '../stores/robotStore';
import type { PipelineConfig } from '../utils/pipelineTypes';
import CollapsiblePanel from './CollapsiblePanel';

type Point = [number, number];
interface SimulationSetup {
  robot_count: number;
  platform: 'go2' | 'agibot_x2';
  x2_model_dir: string;
  x2_controller: string | null;
  boot_phase_steps: number;
  max_steps: number;
  voxel_resolution: number;
  rescan_distance: number;
}
interface SpawnSetup {
  awaiting_selection: boolean;
  requires_pipeline?: boolean;
  freeze_motion?: boolean;
  simulation?: SimulationSetup | null;
  footprint_radius?: number;
  scenes?: { id: string; name: string; description: string; source: string }[];
  scene: string;
  robot_ids: string[];
  defaults: Record<string, Point>;
}

export function SpawnMap({ sceneName, positions, robotIds, onPick, footprintRadius = .35 }: {
  sceneName: string; positions: Record<string, Point>; robotIds: string[];
  onPick: (point: Point) => void;
  footprintRadius?: number;
}) {
  const container = useRef<HTMLDivElement>(null);
  const onPickRef = useRef(onPick);
  onPickRef.current = onPick;
  const markers = useRef<THREE.Group | null>(null);
  const redraw = useRef(() => {});
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!container.current) return;
    const host = container.current;
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true });
    } catch {
      setError('Map rendering is unavailable. You can still use the default positions.');
      setLoading(false);
      return;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    host.appendChild(renderer.domElement);
    renderer.domElement.style.display = 'block';
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#101625');
    const camera = new THREE.OrthographicCamera(-10, 10, 10, -10, 0.1, 200);
    camera.up.set(0, 0, -1);
    camera.position.set(0, 40, 0);
    camera.lookAt(0, 0, 0);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableRotate = false;
    controls.enableDamping = false;
    controls.minZoom = 0.5;
    controls.maxZoom = 8;
    controls.mouseButtons.LEFT = null;
    const markerGroup = new THREE.Group();
    scene.add(markerGroup);
    markers.current = markerGroup;
    const selectable: THREE.Object3D[] = [];
    let cancelled = false;
    let span = 20;
    const render = () => renderer.render(scene, camera);
    redraw.current = render;
    const resize = () => {
      const width = host.clientWidth || 640;
      const height = host.clientHeight || 480;
      const aspect = width / height;
      camera.left = -span * aspect / 2;
      camera.right = span * aspect / 2;
      camera.top = span / 2;
      camera.bottom = -span / 2;
      camera.updateProjectionMatrix();
      renderer.setSize(width, height);
      render();
    };
    const fit = (object: THREE.Object3D) => {
      const bounds = new THREE.Box3().setFromObject(object);
      const center = bounds.getCenter(new THREE.Vector3());
      const size = bounds.getSize(new THREE.Vector3());
      const aspect = (host.clientWidth || 640) / (host.clientHeight || 480);
      span = Math.max(size.z, size.x / aspect, 5) * 1.15;
      camera.position.set(center.x, Math.max(bounds.max.y + 30, 40), center.z);
      controls.target.set(center.x, 0, center.z);
      controls.update();
      resize();
      setLoading(false);
    };
    if (sceneName === 'office') {
      new GLTFLoader().load('/scene.glb', (gltf) => {
        if (cancelled) return;
        gltf.scene.traverse((object) => {
          if (!(object instanceof THREE.Mesh)) return;
          if (/_convex_|ceiling/i.test(object.name)) {
            object.visible = false;
            return;
          }
          const floor = /Floor_002/i.test(object.name);
          object.userData.spawnFloor = floor;
          object.material = new THREE.MeshBasicMaterial({
            color: floor ? '#26354c' : /Walls/i.test(object.name) ? '#a2b2c9' : '#60738c',
            side: THREE.DoubleSide,
          });
          selectable.push(object);
        });
        scene.add(gltf.scene);
        fit(gltf.scene);
      }, undefined, () => {
        if (cancelled) return;
        setLoading(false);
        setError('Could not load the office map. Use default positions or reload to retry.');
      });
    } else {
      fetch(`/api/spawn/geometry/${encodeURIComponent(sceneName)}`)
        .then(async response => { if (!response.ok) throw new Error('Could not load scene map'); return response.json(); })
        .then(data => {
          if (cancelled) return;
          const object = buildSceneGeometry(data);
          object.traverse(child => { if (child instanceof THREE.Mesh) selectable.push(child); });
          scene.add(object);
          fit(object);
        }).catch(() => { if (!cancelled) { setLoading(false); setError('Could not load this map. Choose another scene or retry.'); } });
    }
    const click = (event: MouseEvent) => {
      const rect = renderer.domElement.getBoundingClientRect();
      const ray = new THREE.Raycaster();
      ray.setFromCamera(new THREE.Vector2(
        2 * (event.clientX - rect.left) / rect.width - 1,
        1 - 2 * (event.clientY - rect.top) / rect.height,
      ), camera);
      const hit = ray.intersectObjects(selectable, false)[0];
      if (!hit || !hit.object.userData.spawnFloor) {
        setError('Choose open floor, away from walls and furniture.');
        return;
      }
      setError('');
      // Viewer Y-up (x, z, -y) -> MuJoCo Z-up (x, y, z).
      onPickRef.current([Number(hit.point.x.toFixed(3)), Number((-hit.point.z).toFixed(3))]);
    };
    renderer.domElement.addEventListener('click', click);
    controls.addEventListener('change', render);
    const observer = new ResizeObserver(resize);
    observer.observe(host);
    resize();
    return () => {
      cancelled = true;
      observer.disconnect();
      controls.dispose();
      renderer.domElement.removeEventListener('click', click);
      scene.traverse((object) => {
        if (object instanceof THREE.Mesh || object instanceof THREE.LineSegments) {
          object.geometry.dispose();
          const materials = Array.isArray(object.material) ? object.material : [object.material];
          materials.forEach((material) => material.dispose());
        }
      });
      renderer.dispose();
      renderer.domElement.remove();
      markers.current = null;
      redraw.current = () => {};
    };
  }, [sceneName]);

  useEffect(() => {
    const group = markers.current;
    if (!group) return;
    for (const child of [...group.children]) {
      if (child instanceof THREE.Mesh) {
        child.geometry.dispose();
        (child.material as THREE.Material).dispose();
      }
      group.remove(child);
    }
    robotIds.forEach((id, index) => {
      const point = positions[id];
      if (!point) return;
      const marker = new THREE.Mesh(new THREE.CircleGeometry(footprintRadius, 32), new THREE.MeshBasicMaterial({
        color: OKABE_ITO[index % 8], depthTest: false,
      }));
      marker.rotation.x = -Math.PI / 2;
      marker.position.set(point[0], 10, -point[1]);
      marker.renderOrder = 10;
      group.add(marker);
    });
    redraw.current();
  }, [positions, robotIds, footprintRadius]);

  return <div style={{ position: 'relative', minHeight: 300, height: 'min(52vh, 560px)' }}>
    <div ref={container} style={{ position: 'absolute', inset: 0, cursor: 'crosshair' }} />
    {(loading || error) && <div className="spawn-map-status" role="status" style={{ position: 'absolute', bottom: 12, left: 12, right: 12, background: '#101625dd', padding: 10, pointerEvents: 'none' }}>{error || 'Loading overhead map…'}</div>}
  </div>;
}

export default function StartupSpawnPicker({ pipeline = null, onCancel, onStarted }: {
  pipeline?: PipelineConfig | null;
  onCancel?: () => void;
  onStarted?: () => void;
} = {}) {
  const restarting = useControlStore((s) => s.restartPickerOpen);
  const setRestartPickerOpen = useControlStore((s) => s.setRestartPickerOpen);
  const [setup, setSetup] = useState<SpawnSetup | null>(null);
  const [positions, setPositions] = useState<Record<string, Point>>({});
  const [active, setActive] = useState('');
  const [changingScene, setChangingScene] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const [freezeMotion, setFreezeMotion] = useState(false);
  const [libraryCollapsed, setLibraryCollapsed] = useState(false);
  const [simulation, setSimulation] = useState<SimulationSetup | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    setSetup(null);
    setSimulation(null);
    setPositions({});
    setError('');
    fetch(restarting ? '/api/spawn/restart' : '/api/spawn', { signal: controller.signal }).then(async (response) => {
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Could not load spawn selection');
      return data;
    }).then((data) => {
      if (controller.signal.aborted) return;
      if ((data?.awaiting_selection && (!data.requires_pipeline || pipeline)) || restarting) {
        setSetup(data);
        setActive(data.robot_ids[0]);
        if (pipeline) {
          setFreezeMotion(data.freeze_motion ?? false);
          setPositions(data.defaults);
          setSimulation(data.simulation ?? null);
        }
      }
    }).catch((err) => {
      if (!controller.signal.aborted && (restarting || pipeline)) setError(err instanceof Error ? err.message : 'Could not load spawn selection');
    });
    return () => controller.abort();
  }, [restarting, pipeline]);
  const cancel = () => { setSetup(null); setRestartPickerOpen(false); onCancel?.(); };
  if (!setup) return restarting || pipeline ? <div className="spawn-picker" role="dialog" aria-modal="true" aria-label="Scene placement" style={{ position: 'fixed', inset: 0, zIndex: 1000, display: 'grid', placeItems: 'center' }}>
    <section style={{ padding: 20 }}><p role="status">{error || 'Loading spawn selection...'}</p><button onClick={cancel}>Cancel</button></section>
  </div> : null;
  const layoutChanged = simulation !== null && (simulation.robot_count !== setup.simulation?.robot_count || simulation.platform !== setup.simulation?.platform);
  const invalidSettings = simulation !== null && (
    !Number.isInteger(simulation.robot_count) || simulation.robot_count < 1 || simulation.robot_count > 26 ||
    !Number.isInteger(simulation.boot_phase_steps) || simulation.boot_phase_steps < 0 ||
    !Number.isInteger(simulation.max_steps) || simulation.max_steps < 0 ||
    !Number.isFinite(simulation.voxel_resolution) || simulation.voxel_resolution <= 0 ||
    !Number.isFinite(simulation.rescan_distance) || simulation.rescan_distance <= 0
  );
  const updateSimulation = <K extends keyof SimulationSetup>(key: K, value: SimulationSetup[K]) => {
    setSimulation(current => current ? { ...current, [key]: value } : current);
  };
  const pick = (point: Point) => {
    if (pending || changingScene || layoutChanged) return;
    const next = { ...positions, [active]: point };
    setPositions(next);
    const remaining = setup.robot_ids.find((id) => !next[id]);
    if (remaining) setActive(remaining);
  };
  const changeScene = async (scene: string) => {
    setChangingScene(true);
    setError('');
    try {
      const response = simulation && pipeline
        ? await fetch('/api/spawn/preview', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ scene, simulation }) })
        : await fetch(`${restarting ? '/api/spawn/restart' : '/api/spawn'}?scene=${encodeURIComponent(scene)}`);
      const data = await response.json();
      if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Check the simulation settings and try again');
      setSetup(data);
      setPositions(pipeline ? data.defaults : {});
      setActive(data.robot_ids[0]);
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not select scene'); }
    finally { setChangingScene(false); }
  };
  const confirm = async (chosen: Record<string, Point>) => {
    setPending(true);
    setError('');
    try {
      const response = await fetch(restarting ? '/api/spawn/restart' : '/api/spawn', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ positions: chosen, scene: setup.scene, ...(pipeline ? { pipeline, freeze_motion: freezeMotion, ...(simulation ? { simulation } : {}) } : {}) }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Could not confirm spawn positions');
      if (data.status) useSimulationStore.getState().apply(data.status);
      if (restarting) {
        useRobotStore.getState().setCloudFull([], []);
        useControlStore.getState().setRunning(true);
        useControlStore.getState().setPaused(false);
        setRestartPickerOpen(false);
      }
      setSetup(null);
      if (!restarting && pipeline) onStarted?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not start simulation');
    } finally {
      setPending(false);
    }
  };
  return <div className="spawn-picker" role="dialog" aria-modal="true" aria-labelledby="spawn-title" style={{ position: 'fixed', inset: 0, zIndex: 1000, background: '#050914e8', display: 'grid', placeItems: 'center', padding: 20, color: 'var(--ink)' }}>
    <section style={{ width: 'min(1050px, 96vw)', maxHeight: 'calc(100dvh - 40px)', background: 'var(--surface-raised)', border: '1px solid var(--line)', borderRadius: 12, overflowY: 'auto' }}>
      <header style={{ padding: '18px 22px' }}>
        <h2 id="spawn-title" style={{ margin: '0 0 8px' }}>{restarting ? 'Choose restart positions' : 'Choose starting positions'}</h2>
        <p style={{ margin: 0, color: 'var(--muted)' }}>Choose a scene and a robot, then click open floor on the overhead map. Scroll to zoom; right-drag to pan. MuJoCo starts after you confirm.</p>
      </header>
      {simulation && <div className="simulation-settings">
        <div className="simulation-settings-row">
          <label>Robot count <input type="number" min={1} max={26} step={1} value={simulation.robot_count} disabled={pending || changingScene} onChange={event => updateSimulation('robot_count', Number(event.target.value))} /></label>
          <label>Robot platform <select value={simulation.platform} disabled={pending || changingScene} onChange={event => updateSimulation('platform', event.target.value as SimulationSetup['platform'])}>
            <option value="go2">Unitree Go2</option><option value="agibot_x2">AGIBOT X2 Ultra</option>
          </select></label>
          <button disabled={pending || changingScene || !layoutChanged || invalidSettings} onClick={() => changeScene(setup.scene)}>Update placement</button>
          {layoutChanged && <span role="status">Update placement for the selected fleet.</span>}
          {invalidSettings && <span role="alert">Enter a valid robot count and simulation settings.</span>}
        </div>
        {simulation.platform === 'agibot_x2' && <div className="simulation-settings-row">
          <label>X2 model directory <input type="text" value={simulation.x2_model_dir} disabled={pending} onChange={event => updateSimulation('x2_model_dir', event.target.value)} /></label>
          <label>X2 controller (.npz, optional) <input type="text" value={simulation.x2_controller ?? ''} disabled={pending} onChange={event => updateSimulation('x2_controller', event.target.value || null)} /></label>
          <p>Requires licensed local model assets. Without a controller, X2 holds its standing pose. The original Argus office supports Go2 only.</p>
        </div>}
        <details><summary>Advanced simulation settings</summary><div className="simulation-settings-row">
          <label>Boot steps <input type="number" min={0} step={1} value={simulation.boot_phase_steps} onChange={event => updateSimulation('boot_phase_steps', Number(event.target.value))} disabled={pending} /></label>
          <label>Step limit (0 = unlimited) <input type="number" min={0} step={1} value={simulation.max_steps} onChange={event => updateSimulation('max_steps', Number(event.target.value))} disabled={pending} /></label>
          <label>Map voxel size (m) <input type="number" min={0.001} step={0.01} value={simulation.voxel_resolution} onChange={event => updateSimulation('voxel_resolution', Number(event.target.value))} disabled={pending} /></label>
          <label>Rescan distance (m) <input type="number" min={0.001} step={0.1} value={simulation.rescan_distance} onChange={event => updateSimulation('rescan_distance', Number(event.target.value))} disabled={pending} /></label>
        </div></details>
      </div>}
      <div style={{ display: 'flex', gap: 8, padding: '0 22px 14px', flexWrap: 'wrap' }}>
        {setup.robot_ids.map((id, index) => <button key={id} disabled={pending || changingScene} onClick={() => setActive(id)} aria-pressed={active === id} style={{ display: 'inline-flex', alignItems: 'center', gap: 8, padding: '8px 12px', background: active === id ? 'var(--accent-wash)' : 'var(--surface-inset)', color: 'var(--ink)', border: `1px solid ${active === id ? 'var(--accent)' : 'var(--line-strong)'}`, borderRadius: 6 }}>
          <span aria-hidden="true" style={{ width: 10, height: 10, borderRadius: '50%', background: OKABE_ITO[index % 8], border: '1px solid var(--muted)' }} />
          {id}: {positions[id] ? `(${positions[id][0].toFixed(2)}, ${positions[id][1].toFixed(2)})` : 'click to place'}
        </button>)}
      </div>
      <div className={`spawn-library-layout${libraryCollapsed ? ' library-collapsed' : ''}`}>
        {setup.scenes && <CollapsiblePanel title="Scenes" label="scene library" side="left" className="spawn-library-panel" collapsed={libraryCollapsed} onToggle={() => setLibraryCollapsed(c => !c)}>
        <nav className="scene-library" aria-label="Scene library">
          {setup.scenes.map(scene => <button key={scene.id} aria-pressed={setup.scene === scene.id} disabled={pending || changingScene} onClick={() => changeScene(scene.id)}>
            <strong>{scene.name}</strong><span>{scene.description}</span>
          </button>)}
        </nav>
        </CollapsiblePanel>}
        <div style={{ minWidth: 0 }}><SpawnMap key={setup.scene} sceneName={setup.scene} positions={positions} robotIds={setup.robot_ids} onPick={pick} footprintRadius={setup.footprint_radius} /></div>
      </div>
      <footer style={{ padding: '14px 22px', display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
        <span role="alert" style={{ color: '#ffa89b', flex: 1 }}>{error}</span>
        {pipeline && <label><input type="checkbox" checked={freezeMotion} disabled={pending} onChange={(event) => setFreezeMotion(event.target.checked)} /> Keep robots stationary</label>}
        {(restarting || pipeline) && <button disabled={pending || changingScene} onClick={cancel}>{pipeline ? 'Back to pipeline' : 'Cancel'}</button>}
        <button disabled={pending || changingScene || layoutChanged} onClick={() => pipeline ? setPositions(setup.defaults) : confirm(setup.defaults)}>Use default positions</button>
        <button disabled={pending || changingScene || layoutChanged || invalidSettings || setup.robot_ids.some((id) => !positions[id])} onClick={() => confirm(positions)} style={{ background: 'var(--button-primary)', color: 'white', border: 0, padding: '10px 18px', borderRadius: 6 }}>{pending ? 'Starting...' : restarting ? 'Restart simulation' : 'Start simulation'}</button>
      </footer>
    </section>
  </div>;
}
