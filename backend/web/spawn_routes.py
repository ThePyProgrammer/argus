"""Validated map placement for initial startup and simulation restarts."""

from dataclasses import dataclass, field
import math
import threading
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, FiniteFloat
from src.bridge.platforms import create_platform
from src.bridge.scene_library import catalog, require_scene, scene_geometry, default_positions, open_floor
from src.coordination.spawn import generate_robot_ids
from src.coordination.pipeline_builder import PipelineBuilder, PipelineConfig
from backend.web.pipeline_routes import PipelineApplyRequest, _digest_topology

router = APIRouter(prefix="/api/spawn", tags=["spawn"])


def set_simulation_status(app, phase: str, message: str, positions=None):
    previous = getattr(app.state, 'simulation_status', {})
    positions = positions if positions is not None else previous.get('positions', {})
    app.state.simulation_status = {
        'phase': phase, 'message': message,
        'scene': getattr(app.state, 'active_scene', 'flat'),
        'positions': positions,
        # Match MultiRobotBridge.start(): evenly spaced headings in robot order.
        'headings': {rid: 2 * math.pi * i / len(positions)
                     for i, rid in enumerate(positions)},
    }
    if hasattr(app.state, 'platform_metadata'):
        app.state.simulation_status['platforms'] = app.state.platform_metadata


@router.get('/status')
async def get_simulation_status(request: Request):
    return getattr(request.app.state, 'simulation_status', {'phase': 'idle', 'message': ''})


@router.post('/new')
async def new_simulation(request: Request):
    """Stop the current run and return to configuration after its resources finish."""
    state = request.app.state
    callback = getattr(state, 'new_simulation_callback', None)
    status = getattr(state, 'simulation_status', {'phase': 'idle', 'message': ''})
    if callback is None:
        raise HTTPException(status_code=409, detail='Creating a new simulation is unavailable')
    if status['phase'] in ('configuring', 'stopping'):
        return {'status': status}
    if status['phase'] not in ('ready', 'stopped', 'error'):
        raise HTTPException(status_code=409, detail='Wait for the current simulation transition to finish')
    set_simulation_status(request.app, 'stopping', 'Stopping the current simulation and releasing its resources')
    callback()
    return {'status': state.simulation_status}


class SimulationSetup(BaseModel):
    robot_count: int = Field(ge=1, le=26, strict=True)
    platform: Literal['go2', 'agibot_x2']
    x2_model_dir: str = 'models/agibot_x2'
    x2_controller: str | None = None
    boot_phase_steps: int = Field(default=200, ge=0, strict=True)
    max_steps: int = Field(default=0, ge=0, strict=True)
    voxel_resolution: FiniteFloat = Field(default=.1, gt=0)
    rescan_distance: FiniteFloat = Field(default=2., gt=0)

    def platform_config(self) -> dict:
        if self.platform == 'go2':
            return {}
        config = {'model_dir': self.x2_model_dir}
        if self.x2_controller:
            config['controller_path'] = self.x2_controller
        return config


@dataclass
class StartupSpawnSelection:
    scene: str
    defaults: dict[str, tuple[float, float, float]]
    footprint_radius: float = 0.35
    ready: threading.Event = field(default_factory=threading.Event)
    positions: dict[str, tuple[float, float, float]] = field(default_factory=dict)
    requires_pipeline: bool = False
    pipeline_config: PipelineConfig | None = None
    pipeline_topology: tuple | None = None
    freeze_motion: bool = False
    requires_perception: bool = False
    simulation: SimulationSetup | None = None

    def choose(self, positions: dict[str, tuple[float, float]]) -> None:
        if self.ready.is_set():
            raise ValueError("Startup positions have already been confirmed")
        if positions.keys() != self.defaults.keys():
            raise ValueError("Select one position for every robot in this session")
        selected = {}
        for robot_id in self.defaults:
            x, y = positions[robot_id]
            if not math.isfinite(x) or not math.isfinite(y) or max(abs(x), abs(y)) > 1000:
                raise ValueError("Spawn coordinates must be finite and within 1000 meters")
            for other in selected.values():
                if math.hypot(x - other[0], y - other[1]) < 2 * self.footprint_radius:
                    raise ValueError("Robot spawn positions overlap; place them farther apart")
            selected[robot_id] = (x, y, self.defaults[robot_id][2])
        self.positions = selected
        self.ready.set()


class SpawnRequest(BaseModel):
    positions: dict[str, tuple[FiniteFloat, FiniteFloat]]
    scene: str | None = None
    pipeline: PipelineApplyRequest | None = None
    freeze_motion: bool | None = None
    simulation: SimulationSetup | None = None


class SpawnPreviewRequest(BaseModel):
    scene: str
    simulation: SimulationSetup


@router.get('/restart')
def get_restart_selection(request: Request, scene: str | None = None):
    selection = getattr(request.app.state, 'restart_spawn', None)
    if selection is None:
        raise HTTPException(status_code=409, detail='Restart placement is unavailable for this session')
    if scene == 'office' and selection.simulation is not None and selection.simulation.platform != 'go2':
        raise HTTPException(status_code=422, detail='The original Argus office supports Go2 only')
    return selection_details(selection, scene)



@router.post('/restart')
async def confirm_restart(body: SpawnRequest, request: Request):
    template = getattr(request.app.state, 'restart_spawn', None)
    callback = getattr(request.app.state, 'command_callback', None)
    startup = getattr(request.app.state, 'startup_spawn', None)
    if (template is None or callback is None or (startup is not None and not startup.ready.is_set())
            or getattr(request.app.state, 'simulation_status', {}).get('phase') == 'stopping'):
        raise HTTPException(status_code=409, detail='Simulation is not ready to restart')
    try:
        selection = validate_selection(template, body)
        selection.choose(body.positions)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    request.app.state.pending_scene = selection.scene
    request.app.state.active_scene = selection.scene
    request.app.state.restart_spawn = selection
    set_simulation_status(request.app, 'loading', 'Preparing simulation restart', selection.positions)
    callback({'action': 'restart', 'positions': selection.positions})
    return {'positions': selection.positions, 'status': request.app.state.simulation_status}


@router.get("")
def get_spawn_selection(request: Request, scene: str | None = None):
    selection = getattr(request.app.state, "startup_spawn", None)
    if selection is None:
        return {"awaiting_selection": False}
    return {**selection_details(selection, scene), 'awaiting_selection': not selection.ready.is_set(),
            'requires_pipeline': selection.requires_pipeline, 'freeze_motion': selection.freeze_motion,
            'simulation': selection.simulation.model_dump() if selection.simulation else None}


def preview_selection(scene: str, simulation: SimulationSetup):
    """Build an uncommitted fleet placement using the platform's nominal geometry."""
    scene = require_scene(scene)
    if scene == 'office' and simulation.platform != 'go2':
        raise ValueError('The original Argus office supports Go2 only. Choose a bundled scene or open floor.')
    platform = create_platform(simulation.platform, **simulation.platform_config())
    metadata = platform.metadata
    ids = generate_robot_ids(simulation.robot_count)
    defaults = default_positions(scene, ids, metadata.spawn_height, metadata.footprint_radius)
    return StartupSpawnSelection(scene, defaults, metadata.footprint_radius, simulation=simulation), metadata


@router.post('/preview')
def preview_spawn(body: SpawnPreviewRequest, request: Request):
    selection = getattr(request.app.state, 'startup_spawn', None)
    if selection is None or not selection.requires_pipeline or selection.ready.is_set():
        raise HTTPException(status_code=409, detail='Fleet setup is only available before starting the simulation')
    try:
        preview, metadata = preview_selection(body.scene, body.simulation)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {**selection_details(preview), 'awaiting_selection': True, 'requires_pipeline': True,
            'freeze_motion': selection.freeze_motion, 'simulation': body.simulation.model_dump(),
            'platform': metadata.to_wire()}



@router.post("")
async def confirm_spawn(body: SpawnRequest, request: Request):
    selection = getattr(request.app.state, "startup_spawn", None)
    if selection is None or selection.ready.is_set():
        raise HTTPException(status_code=409, detail="This session is not waiting for spawn selection")
    try:
        # Validate separately so the preview is available before waking MuJoCo.
        simulation = body.simulation or selection.simulation
        fleet_metadata = None
        template = selection
        if selection.requires_pipeline and simulation is not None:
            template, metadata = preview_selection(body.scene or selection.scene, simulation)
            if simulation.platform == 'agibot_x2':
                if not (Path(metadata.model_dir) / metadata.model_xml).is_file():
                    raise ValueError(f'AGIBOT X2 model XML is missing in {metadata.model_dir}. Supply the licensed model directory.')
                if simulation.x2_controller:
                    controller = Path(simulation.x2_controller)
                    if not controller.is_file():
                        raise ValueError('The X2 controller must be an existing NumPy policy file')
            fleet_metadata = {rid: metadata.to_wire() for rid in template.defaults}
        validated = validate_selection(template, body)
        validated.choose(body.positions)
        if selection.requires_pipeline:
            if body.pipeline is None:
                raise ValueError('Configure a pipeline before starting the simulation')
            if not body.pipeline.nodes:
                raise ValueError('The pipeline must contain nodes')
            pipeline = PipelineBuilder().build(body.pipeline.model_dump())
            if pipeline.filter_chain:
                raise ValueError('Filter nodes are not connected to the live simulation runtime yet')
            node_types = [node['type'] for node in body.pipeline.nodes]
            if 'viz_output' not in node_types:
                raise ValueError('The pipeline needs a visualization output')
            for prefix in ('slam_', 'merger_', 'detector_', 'detection3d_', 'tracker_'):
                if sum(node_type.startswith(prefix) for node_type in node_types) > 1:
                    raise ValueError(f'The live simulation supports one {prefix[:-1]} node per pipeline')
            topology = _digest_topology(body.pipeline.nodes, body.pipeline.edges)
            selection.pipeline_config = pipeline
            selection.pipeline_topology = topology
            selection.requires_perception = any(node_type.startswith(('detector_', 'detection3d_', 'tracker_')) for node_type in node_types)
        if body.freeze_motion is not None:
            selection.freeze_motion = body.freeze_motion
        request.app.state.active_scene = validated.scene
        selection.scene = validated.scene
        selection.defaults = validated.defaults
        selection.footprint_radius = validated.footprint_radius
        selection.simulation = simulation
        if fleet_metadata is not None:
            request.app.state.robot_ids = list(validated.positions)
            request.app.state.platform_metadata = fleet_metadata
            viz = getattr(request.app.state, 'streaming_viz', None)
            if viz is not None:
                viz.set_fleet(list(validated.positions), fleet_metadata)
        set_simulation_status(request.app, 'loading', 'Preparing simulation', validated.positions)
        selection.choose(body.positions)
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"positions": selection.positions, "status": request.app.state.simulation_status}


def selection_details(selection, scene=None):
    try:
        selected = require_scene(scene or selection.scene)
        defaults = selection.defaults if selected == selection.scene else default_positions(
            selected, selection.defaults, next(iter(selection.defaults.values()))[2], selection.footprint_radius)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {'scene': selected, 'robot_ids': list(selection.defaults),
            'defaults': {rid: list(pos[:2]) for rid, pos in defaults.items()}, 'scenes': catalog(),
            'footprint_radius': selection.footprint_radius}


def validate_selection(template, body):
    scene = require_scene(body.scene or template.scene)
    if scene == 'office' and template.simulation is not None and template.simulation.platform != 'go2':
        raise ValueError('The original Argus office supports Go2 only. Choose a bundled scene or open floor.')
    selection = StartupSpawnSelection(scene, template.defaults, template.footprint_radius, simulation=template.simulation)
    for x, y in body.positions.values():
        if not open_floor(scene, x, y, template.footprint_radius):
            raise ValueError('Choose clear floor inside the map, with space away from furniture and walls')
    return selection


@router.get('/geometry/{scene}')
def get_scene_geometry(scene: str):
    try:
        return scene_geometry(scene)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
