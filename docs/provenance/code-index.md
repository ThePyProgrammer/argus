# Complete in-scope file and Python symbol index

Generated; file ownership is explicit in `catalogue.json`. Python classes and their methods and top-level functions are indexed using AST without importing the runtime. Nested local functions and non-Python symbols are not individually indexed; their entire files are hashed.

630 files. Digests normalize CRLF to LF and preserve every other byte. Tests, fixtures, manifests, and UI files are classified as such, not counted as research algorithms.

## Simulation, sensor capture, depth sanitation and IMU

### [src/bridge/sim_bridge.py](../../src/bridge/sim_bridge.py)

Owner: [simulation](catalogue.md#simulation).

- [`MuJoCoBridge`](../../src/bridge/sim_bridge.py#L31)
- [`MuJoCoBridge.__init__`](../../src/bridge/sim_bridge.py#L47)
- [`MuJoCoBridge.start`](../../src/bridge/sim_bridge.py#L70)
- [`MuJoCoBridge._start_loaded_model`](../../src/bridge/sim_bridge.py#L104)
- [`MuJoCoBridge.step`](../../src/bridge/sim_bridge.py#L159)
- [`MuJoCoBridge.stop`](../../src/bridge/sim_bridge.py#L199)
- [`MuJoCoBridge.set_velocity`](../../src/bridge/sim_bridge.py#L212)
- [`MuJoCoBridge._velocity_command`](../../src/bridge/sim_bridge.py#L222)
- [`MuJoCoBridge._velocity_to_ctrl`](../../src/bridge/sim_bridge.py#L226)
- [`MuJoCoBridge._capture_frame`](../../src/bridge/sim_bridge.py#L242)
- [`MuJoCoBridge._extract_pose`](../../src/bridge/sim_bridge.py#L278)
- [`MuJoCoBridge.is_running`](../../src/bridge/sim_bridge.py#L299)
- [`MuJoCoBridge.step_count`](../../src/bridge/sim_bridge.py#L303)

### [src/bridge/multi_bridge.py](../../src/bridge/multi_bridge.py)

Owner: [simulation](catalogue.md#simulation).

- [`MultiRobotBridge`](../../src/bridge/multi_bridge.py#L24)
- [`MultiRobotBridge.__init__`](../../src/bridge/multi_bridge.py#L35)
- [`MultiRobotBridge.start`](../../src/bridge/multi_bridge.py#L84)
- [`MultiRobotBridge.step`](../../src/bridge/multi_bridge.py#L225)
- [`MultiRobotBridge.set_velocity`](../../src/bridge/multi_bridge.py#L343)
- [`MultiRobotBridge.set_command`](../../src/bridge/multi_bridge.py#L353)
- [`MultiRobotBridge.stop_robot`](../../src/bridge/multi_bridge.py#L358)
- [`MultiRobotBridge.recover_robot`](../../src/bridge/multi_bridge.py#L361)
- [`MultiRobotBridge.get_runtime_status`](../../src/bridge/multi_bridge.py#L365)
- [`MultiRobotBridge.platform_metadata`](../../src/bridge/multi_bridge.py#L378)
- [`MultiRobotBridge.runtime_statuses`](../../src/bridge/multi_bridge.py#L382)
- [`MultiRobotBridge.get_frame`](../../src/bridge/multi_bridge.py#L385)
- [`MultiRobotBridge.get_last_frame`](../../src/bridge/multi_bridge.py#L396)
- [`MultiRobotBridge.add_physics_step_observer`](../../src/bridge/multi_bridge.py#L399)
- [`MultiRobotBridge.remove_physics_step_observer`](../../src/bridge/multi_bridge.py#L405)
- [`MultiRobotBridge.stop`](../../src/bridge/multi_bridge.py#L409)
- [`MultiRobotBridge.frame_dt`](../../src/bridge/multi_bridge.py#L438)
- [`MultiRobotBridge.settled_sim_time`](../../src/bridge/multi_bridge.py#L443)
- [`MultiRobotBridge.get_body_position`](../../src/bridge/multi_bridge.py#L446)
- [`MultiRobotBridge.camera_intrinsics`](../../src/bridge/multi_bridge.py#L450)
- [`MultiRobotBridge.render_overview`](../../src/bridge/multi_bridge.py#L455)
- [`MultiRobotBridge._apply_platform_controller_target`](../../src/bridge/multi_bridge.py#L496)
- [`MultiRobotBridge._default_state`](../../src/bridge/multi_bridge.py#L529)
- [`MultiRobotBridge._capture_frame`](../../src/bridge/multi_bridge.py#L546)
- [`MultiRobotBridge._extract_pose`](../../src/bridge/multi_bridge.py#L588)
- [`MultiRobotBridge.get_body_yaw`](../../src/bridge/multi_bridge.py#L610)
- [`MultiRobotBridge.is_running`](../../src/bridge/multi_bridge.py#L629)
- [`MultiRobotBridge.step_count`](../../src/bridge/multi_bridge.py#L633)
- [`MultiRobotBridge.robot_ids`](../../src/bridge/multi_bridge.py#L637)
- [`MultiRobotBridge.mj_model`](../../src/bridge/multi_bridge.py#L642)
- [`MultiRobotBridge.mj_data`](../../src/bridge/multi_bridge.py#L654)

### [src/bridge/depth.py](../../src/bridge/depth.py)

Owner: [simulation](catalogue.md#simulation).

- [`clean_metric_depth`](../../src/bridge/depth.py#L11)

### [src/bridge/collision_state.py](../../src/bridge/collision_state.py)

Owner: [simulation](catalogue.md#simulation).

- [`compute_collision_summaries`](../../src/bridge/collision_state.py#L6)

## Pinhole projection, coordinate frames and camera/body pose

### [src/bridge/sensor_types.py](../../src/bridge/sensor_types.py)

Owner: [camera-geometry](catalogue.md#camera-geometry).

- [`quat_to_rotation_matrix`](../../src/bridge/sensor_types.py#L24)
- [`IMUReading`](../../src/bridge/sensor_types.py#L35)
- [`SensorFrame`](../../src/bridge/sensor_types.py#L50)
- [`SensorFrame.body_pose_from_camera`](../../src/bridge/sensor_types.py#L74)
- [`fixed_camera_mount`](../../src/bridge/sensor_types.py#L85)
- [`CameraIntrinsics`](../../src/bridge/sensor_types.py#L100)
- [`CameraIntrinsics.from_fov`](../../src/bridge/sensor_types.py#L120)
- [`BridgeProtocol`](../../src/bridge/sensor_types.py#L134)
- [`BridgeProtocol.start`](../../src/bridge/sensor_types.py#L143)
- [`BridgeProtocol.step`](../../src/bridge/sensor_types.py#L144)
- [`BridgeProtocol.set_velocity`](../../src/bridge/sensor_types.py#L145)
- [`BridgeProtocol.stop`](../../src/bridge/sensor_types.py#L146)

### [src/bridge/cloud_config.py](../../src/bridge/cloud_config.py)

Owner: [camera-geometry](catalogue.md#camera-geometry).

- [`get_active_config`](../../src/bridge/cloud_config.py#L32)
- [`set_active_config`](../../src/bridge/cloud_config.py#L37)
- [`get_pose_mode`](../../src/bridge/cloud_config.py#L44)

### [src/perception/geometry.py](../../src/perception/geometry.py)

Owner: [camera-geometry](catalogue.md#camera-geometry).

- [`unproject_pixel_to_world`](../../src/perception/geometry.py#L22)
- [`unproject_pixels_batched`](../../src/perception/geometry.py#L42)

### [src/slam/depth_to_cloud.py](../../src/slam/depth_to_cloud.py)

Owner: [camera-geometry](catalogue.md#camera-geometry).

- [`depth_to_pointcloud`](../../src/slam/depth_to_cloud.py#L19)

## Planar sampling and truncated point-to-plane ICP

### [src/slam/surface_odometry.py](../../src/slam/surface_odometry.py)

Owner: [surface-icp](catalogue.md#surface-icp).

- [`surface_cloud`](../../src/slam/surface_odometry.py#L17)
- [`registration_cloud`](../../src/slam/surface_odometry.py#L33)
- [`SurfaceAlignment`](../../src/slam/surface_odometry.py#L55)
- [`align_surfaces`](../../src/slam/surface_odometry.py#L63)

### [src/slam/warp_correspondence.py](../../src/slam/warp_correspondence.py)

Owner: [surface-icp](catalogue.md#surface-icp).

- [`bounded_nearest`](../../src/slam/warp_correspondence.py#L11)
- [`WarpCorrespondence`](../../src/slam/warp_correspondence.py#L46)
- [`WarpCorrespondence.__init__`](../../src/slam/warp_correspondence.py#L49)
- [`WarpCorrespondence.query`](../../src/slam/warp_correspondence.py#L63)
- [`cuda_correspondence_factory`](../../src/slam/warp_correspondence.py#L91)

## ICP pose integration and accumulated point map

### [src/slam/slam_pipeline.py](../../src/slam/slam_pipeline.py)

Owner: [pose-chain](catalogue.md#pose-chain).

- [`SLAMPipeline`](../../src/slam/slam_pipeline.py#L26)
- [`SLAMPipeline.__init__`](../../src/slam/slam_pipeline.py#L39)
- [`SLAMPipeline.reset`](../../src/slam/slam_pipeline.py#L83)
- [`SLAMPipeline.process_frame`](../../src/slam/slam_pipeline.py#L96)
- [`SLAMPipeline._update_pose_support`](../../src/slam/slam_pipeline.py#L218)
- [`SLAMPipeline.global_cloud`](../../src/slam/slam_pipeline.py#L230)
- [`SLAMPipeline.last_frame_cloud`](../../src/slam/slam_pipeline.py#L234)
- [`SLAMPipeline.slam_poses`](../../src/slam/slam_pipeline.py#L239)
- [`SLAMPipeline.num_frames_processed`](../../src/slam/slam_pipeline.py#L244)
- [`SLAMPipeline.get_cloud_points`](../../src/slam/slam_pipeline.py#L248)
- [`SLAMPipeline.get_cloud_colors`](../../src/slam/slam_pipeline.py#L252)

### [src/slam/backends/icp_backend.py](../../src/slam/backends/icp_backend.py)

Owner: [pose-chain](catalogue.md#pose-chain).

- [`ICPBackend`](../../src/slam/backends/icp_backend.py#L19)
- [`ICPBackend.__init__`](../../src/slam/backends/icp_backend.py#L57)
- [`ICPBackend.process_frame`](../../src/slam/backends/icp_backend.py#L62)
- [`ICPBackend.reset`](../../src/slam/backends/icp_backend.py#L75)
- [`ICPBackend.get_global_cloud`](../../src/slam/backends/icp_backend.py#L79)
- [`ICPBackend.get_poses`](../../src/slam/backends/icp_backend.py#L83)
- [`ICPBackend.num_frames_processed`](../../src/slam/backends/icp_backend.py#L88)

### [tests/slam/test_explicit_nominal_seed.py](../../tests/slam/test_explicit_nominal_seed.py)

Owner: [pose-chain](catalogue.md#pose-chain).

- [`TruthMustNotBeRead`](../../tests/slam/test_explicit_nominal_seed.py#L11)
- [`TruthMustNotBeRead.copy`](../../tests/slam/test_explicit_nominal_seed.py#L12)
- [`test_nominal_seed_copy_rejection_reference_retention_and_reset`](../../tests/slam/test_explicit_nominal_seed.py#L15)
- [`test_bad_or_unlabelled_explicit_seed_refuses`](../../tests/slam/test_explicit_nominal_seed.py#L40)
- [`test_seed_provenance_alone_cannot_claim_a_certificate`](../../tests/slam/test_explicit_nominal_seed.py#L44)

## Persistent numerical pose-chain support gate

### [src/slam/pose_support.py](../../src/slam/pose_support.py)

Owner: [numerical-support](catalogue.md#numerical-support).

- [`PoseChainSupport`](../../src/slam/pose_support.py#L15)
- [`PoseChainSupport.update`](../../src/slam/pose_support.py#L22)
- [`PoseChainSupport.supported`](../../src/slam/pose_support.py#L54)
- [`PoseChainSupport.snapshot`](../../src/slam/pose_support.py#L57)
- [`navigation_support_error`](../../src/slam/pose_support.py#L67)

## Depth-only evidence provider and absolute pose/map permission gate

### [src/slam/uncertainty.py](../../src/slam/uncertainty.py)

Owner: [metric-evidence](catalogue.md#metric-evidence).

- [`PoseSensorEvidence`](../../src/slam/uncertainty.py#L28)
- [`PoseSensorEvidence.snapshot`](../../src/slam/uncertainty.py#L51)
- [`PoseSensorEvidence.unavailable_map_contract`](../../src/slam/uncertainty.py#L54)
- [`DepthOnlyEvidenceProvider`](../../src/slam/uncertainty.py#L69)
- [`DepthOnlyEvidenceProvider.__init__`](../../src/slam/uncertainty.py#L78)
- [`DepthOnlyEvidenceProvider.observe`](../../src/slam/uncertainty.py#L90)

### [src/exploration/pose_uncertainty.py](../../src/exploration/pose_uncertainty.py)

Owner: [metric-evidence](catalogue.md#metric-evidence).

- [`finite_nonnegative`](../../src/exploration/pose_uncertainty.py#L18)
- [`placement_allowance`](../../src/exploration/pose_uncertainty.py#L22)
- [`NavigationUncertainty`](../../src/exploration/pose_uncertainty.py#L28)
- [`NavigationUncertainty.path_error`](../../src/exploration/pose_uncertainty.py#L36)
- [`PoseMapUncertainty`](../../src/exploration/pose_uncertainty.py#L43)
- [`PoseMapUncertainty.__init__`](../../src/exploration/pose_uncertainty.py#L44)
- [`PoseMapUncertainty.check`](../../src/exploration/pose_uncertainty.py#L51)
- [`PoseMapUncertainty.commit`](../../src/exploration/pose_uncertainty.py#L116)

## Occupied-voxel accumulator (OctoMapBuilder name)

### [src/slam/octomap_builder.py](../../src/slam/octomap_builder.py)

Owner: [voxels](catalogue.md#voxels).

- [`OctoMapBuilder`](../../src/slam/octomap_builder.py#L12)
- [`OctoMapBuilder.__init__`](../../src/slam/octomap_builder.py#L19)
- [`OctoMapBuilder.capabilities`](../../src/slam/octomap_builder.py#L25)
- [`OctoMapBuilder.reset`](../../src/slam/octomap_builder.py#L32)
- [`OctoMapBuilder.insert_scan`](../../src/slam/octomap_builder.py#L37)
- [`OctoMapBuilder.get_occupied_voxels`](../../src/slam/octomap_builder.py#L50)
- [`OctoMapBuilder.remove_plane_inliers`](../../src/slam/octomap_builder.py#L60)
- [`OctoMapBuilder._occupied_voxels`](../../src/slam/octomap_builder.py#L79)
- [`OctoMapBuilder._voxelize`](../../src/slam/octomap_builder.py#L84)
- [`OctoMapBuilder.resolution`](../../src/slam/octomap_builder.py#L101)
- [`OctoMapBuilder.num_occupied`](../../src/slam/octomap_builder.py#L106)

## Optional ORB-SLAM3 wrapper

### [src/slam/backends/orbslam3_backend.py](../../src/slam/backends/orbslam3_backend.py)

Owner: [orb-backend](catalogue.md#orb-backend).

- [`ORBSlam3Backend`](../../src/slam/backends/orbslam3_backend.py#L63)
- [`ORBSlam3Backend.__init__`](../../src/slam/backends/orbslam3_backend.py#L117)
- [`ORBSlam3Backend.process_frame`](../../src/slam/backends/orbslam3_backend.py#L176)
- [`ORBSlam3Backend.reset`](../../src/slam/backends/orbslam3_backend.py#L251)
- [`ORBSlam3Backend.get_global_cloud`](../../src/slam/backends/orbslam3_backend.py#L278)
- [`ORBSlam3Backend.get_poses`](../../src/slam/backends/orbslam3_backend.py#L282)
- [`ORBSlam3Backend.num_frames_processed`](../../src/slam/backends/orbslam3_backend.py#L287)
- [`ORBSlam3Backend._convert_pose`](../../src/slam/backends/orbslam3_backend.py#L295)
- [`ORBSlam3Backend._write_config`](../../src/slam/backends/orbslam3_backend.py#L310)
- [`ORBSlam3Backend._cleanup_config`](../../src/slam/backends/orbslam3_backend.py#L361)

## Optional OpenVINS wrapper and C++ harness

### [src/slam/backends/openvins_backend.py](../../src/slam/backends/openvins_backend.py)

Owner: [openvins-backend](catalogue.md#openvins-backend).

- [`OpenVINSBackend`](../../src/slam/backends/openvins_backend.py#L50)
- [`OpenVINSBackend.__init__`](../../src/slam/backends/openvins_backend.py#L98)
- [`OpenVINSBackend.process_frame`](../../src/slam/backends/openvins_backend.py#L144)
- [`OpenVINSBackend.reset`](../../src/slam/backends/openvins_backend.py#L211)
- [`OpenVINSBackend.get_global_cloud`](../../src/slam/backends/openvins_backend.py#L238)
- [`OpenVINSBackend.get_poses`](../../src/slam/backends/openvins_backend.py#L242)
- [`OpenVINSBackend.num_frames_processed`](../../src/slam/backends/openvins_backend.py#L247)
- [`OpenVINSBackend._write_config`](../../src/slam/backends/openvins_backend.py#L255)
- [`OpenVINSBackend._cleanup_config`](../../src/slam/backends/openvins_backend.py#L291)

### [extern/openvins_harness/main.cpp](../../extern/openvins_harness/main.cpp)

Owner: [openvins-backend](catalogue.md#openvins-backend).


### [extern/openvins_harness/CMakeLists.txt](../../extern/openvins_harness/CMakeLists.txt)

Owner: [openvins-backend](catalogue.md#openvins-backend).


## Optional DSO wrapper (svopro label) and C++ harness

### [src/slam/backends/svopro_backend.py](../../src/slam/backends/svopro_backend.py)

Owner: [dso-backend](catalogue.md#dso-backend).

- [`SVOProBackend`](../../src/slam/backends/svopro_backend.py#L53)
- [`SVOProBackend.__init__`](../../src/slam/backends/svopro_backend.py#L89)
- [`SVOProBackend.process_frame`](../../src/slam/backends/svopro_backend.py#L122)
- [`SVOProBackend.reset`](../../src/slam/backends/svopro_backend.py#L195)
- [`SVOProBackend.get_global_cloud`](../../src/slam/backends/svopro_backend.py#L207)
- [`SVOProBackend.get_poses`](../../src/slam/backends/svopro_backend.py#L211)
- [`SVOProBackend.num_frames_processed`](../../src/slam/backends/svopro_backend.py#L216)

### [extern/dso_harness/main.cpp](../../extern/dso_harness/main.cpp)

Owner: [dso-backend](catalogue.md#dso-backend).


### [extern/dso_harness/CMakeLists.txt](../../extern/dso_harness/CMakeLists.txt)

Owner: [dso-backend](catalogue.md#dso-backend).


## ArUco decoding and SQPnP diagnostic reference pose

### [src/slam/landmark_reference.py](../../src/slam/landmark_reference.py)

Owner: [rgb-landmarks](catalogue.md#rgb-landmarks).

- [`LandmarkCandidate`](../../src/slam/landmark_reference.py#L26)
- [`LandmarkCandidate.snapshot`](../../src/slam/landmark_reference.py#L32)
- [`camera_matrix`](../../src/slam/landmark_reference.py#L42)
- [`estimate_observations`](../../src/slam/landmark_reference.py#L57)
- [`estimate_rgb`](../../src/slam/landmark_reference.py#L145)
- [`_assumed_error`](../../src/slam/landmark_reference.py#L209)
- [`RayErrorAssumptions`](../../src/slam/landmark_reference.py#L216)
- [`RayErrorAssumptions.__post_init__`](../../src/slam/landmark_reference.py#L230)
- [`ray_error_requirements`](../../src/slam/landmark_reference.py#L235)
- [`SurveyErrorAssumptions`](../../src/slam/landmark_reference.py#L275)
- [`SurveyErrorAssumptions.__post_init__`](../../src/slam/landmark_reference.py#L282)
- [`survey_error_requirements`](../../src/slam/landmark_reference.py#L292)

## Bilinear edge profiles and total-least-squares corner refinement

### [src/slam/landmark_edges.py](../../src/slam/landmark_edges.py)

Owner: [marker-edges](catalogue.md#marker-edges).

- [`EdgeRefinement`](../../src/slam/landmark_edges.py#L14)
- [`_bilinear`](../../src/slam/landmark_edges.py#L20)
- [`_normal_and_spread`](../../src/slam/landmark_edges.py#L33)
- [`refine_marker_edges`](../../src/slam/landmark_edges.py#L48)

## Outward elementary intervals

### [src/slam/enclosure_intervals.py](../../src/slam/enclosure_intervals.py)

Owner: [interval-arithmetic](catalogue.md#interval-arithmetic).

- [`IntervalArithmeticError`](../../src/slam/enclosure_intervals.py#L12)
- [`_input`](../../src/slam/enclosure_intervals.py#L16)
- [`down`](../../src/slam/enclosure_intervals.py#L33)
- [`up`](../../src/slam/enclosure_intervals.py#L38)
- [`Interval`](../../src/slam/enclosure_intervals.py#L44)
- [`Interval.__post_init__`](../../src/slam/enclosure_intervals.py#L48)
- [`Interval._computed`](../../src/slam/enclosure_intervals.py#L59)
- [`Interval.point`](../../src/slam/enclosure_intervals.py#L71)
- [`Interval.__getitem__`](../../src/slam/enclosure_intervals.py#L74)
- [`Interval.__neg__`](../../src/slam/enclosure_intervals.py#L77)
- [`Interval.__add__`](../../src/slam/enclosure_intervals.py#L80)
- [`Interval.__sub__`](../../src/slam/enclosure_intervals.py#L87)
- [`Interval.__rsub__`](../../src/slam/enclosure_intervals.py#L90)
- [`Interval.__mul__`](../../src/slam/enclosure_intervals.py#L93)
- [`Interval.__truediv__`](../../src/slam/enclosure_intervals.py#L104)
- [`Interval.square`](../../src/slam/enclosure_intervals.py#L112)
- [`interval_midpoint`](../../src/slam/enclosure_intervals.py#L120)
- [`norm_upper`](../../src/slam/enclosure_intervals.py#L129)

## Conditional global outer pose-box union

### [src/slam/pose_enclosure.py](../../src/slam/pose_enclosure.py)

Owner: [pose-enclosure](catalogue.md#pose-enclosure).

- [`PoseDomain`](../../src/slam/pose_enclosure.py#L25)
- [`PoseDomain.__post_init__`](../../src/slam/pose_enclosure.py#L29)
- [`AssociationHypothesis`](../../src/slam/pose_enclosure.py#L37)
- [`AssociationHypothesis.__post_init__`](../../src/slam/pose_enclosure.py#L42)
- [`PoseEnclosureProblem`](../../src/slam/pose_enclosure.py#L55)
- [`PoseEnclosureProblem.__post_init__`](../../src/slam/pose_enclosure.py#L61)
- [`EnclosureSettings`](../../src/slam/pose_enclosure.py#L81)
- [`EnclosureSettings.__post_init__`](../../src/slam/pose_enclosure.py#L86)
- [`OuterPoseBox`](../../src/slam/pose_enclosure.py#L96)
- [`PoseEnclosureResult`](../../src/slam/pose_enclosure.py#L105)
- [`PoseEnclosureResult.__post_init__`](../../src/slam/pose_enclosure.py#L133)
- [`PoseEnclosureResult.snapshot`](../../src/slam/pose_enclosure.py#L139)
- [`_Node`](../../src/slam/pose_enclosure.py#L151)
- [`rotation_intervals`](../../src/slam/pose_enclosure.py#L158)
- [`possible_pose_boxes`](../../src/slam/pose_enclosure.py#L169)
- [`solve_pose_enclosure`](../../src/slam/pose_enclosure.py#L196)

## Preconditioned mean-value pose contractor

### [src/slam/pose_contraction.py](../../src/slam/pose_contraction.py)

Owner: [pose-contraction](catalogue.md#pose-contraction).

- [`stack`](../../src/slam/pose_contraction.py#L19)
- [`outward_sum`](../../src/slam/pose_contraction.py#L24)
- [`polynomial_observations`](../../src/slam/pose_contraction.py#L39)
- [`contract_domain`](../../src/slam/pose_contraction.py#L82)
- [`PoseContractionResult`](../../src/slam/pose_contraction.py#L130)
- [`PoseContractionResult.snapshot`](../../src/slam/pose_contraction.py#L139)
- [`solve_pose_contraction`](../../src/slam/pose_contraction.py#L150)

## Joint pixel-disk support and directional pose radii

### [src/slam/radial_pose.py](../../src/slam/radial_pose.py)

Owner: [radial-enclosure](catalogue.md#radial-enclosure).

- [`RadialPoseProblem`](../../src/slam/radial_pose.py#L20)
- [`RadialPoseProblem.__post_init__`](../../src/slam/radial_pose.py#L25)
- [`RadialPoseProblem.centered_problem`](../../src/slam/radial_pose.py#L42)
- [`scaled_camera`](../../src/slam/radial_pose.py#L46)
- [`disk_support`](../../src/slam/radial_pose.py#L60)
- [`combined_rows`](../../src/slam/radial_pose.py#L73)
- [`contract_radial_domain`](../../src/slam/radial_pose.py#L80)
- [`cube_directions`](../../src/slam/radial_pose.py#L126)
- [`directional_radii`](../../src/slam/radial_pose.py#L133)
- [`RadialPoseResult`](../../src/slam/radial_pose.py#L163)
- [`RadialPoseResult.snapshot`](../../src/slam/radial_pose.py#L173)
- [`solve_radial_pose`](../../src/slam/radial_pose.py#L183)

## Complete cubic reprojection and fixed-weight angular refinement

### [src/slam/pose_polynomial.py](../../src/slam/pose_polynomial.py)

Owner: [polynomial-refinement](catalogue.md#polynomial-refinement).

- [`_Polynomial`](../../src/slam/pose_polynomial.py#L16)
- [`_Polynomial.__init__`](../../src/slam/pose_polynomial.py#L17)
- [`_Polynomial.__add__`](../../src/slam/pose_polynomial.py#L20)
- [`_Polynomial.__neg__`](../../src/slam/pose_polynomial.py#L29)
- [`_Polynomial.__sub__`](../../src/slam/pose_polynomial.py#L32)
- [`_Polynomial.__rsub__`](../../src/slam/pose_polynomial.py#L35)
- [`_Polynomial.__mul__`](../../src/slam/pose_polynomial.py#L38)
- [`_poly`](../../src/slam/pose_polynomial.py#L51)
- [`_projection_polynomials`](../../src/slam/pose_polynomial.py#L57)
- [`centered_projection_polynomial`](../../src/slam/pose_polynomial.py#L74)
- [`displacement_monomials`](../../src/slam/pose_polynomial.py#L89)

### [src/slam/radial_pose_refinement.py](../../src/slam/radial_pose_refinement.py)

Owner: [polynomial-refinement](catalogue.md#polynomial-refinement).

- [`FixedRadialWeights`](../../src/slam/radial_pose_refinement.py#L21)
- [`FixedRadialWeights.__post_init__`](../../src/slam/radial_pose_refinement.py#L25)
- [`fixed_angular_radius`](../../src/slam/radial_pose_refinement.py#L34)
- [`polynomial_angular_radius`](../../src/slam/radial_pose_refinement.py#L57)
- [`solve_refined_radial_pose`](../../src/slam/radial_pose_refinement.py#L84)

## Optional compiled interval proof kernels and operation tape

### [src/slam/_compiled_interval_kernels.py](../../src/slam/_compiled_interval_kernels.py)

Owner: [compiled-proof](catalogue.md#compiled-proof).

- [`down`](../../src/slam/_compiled_interval_kernels.py#L13)
- [`up`](../../src/slam/_compiled_interval_kernels.py#L24)
- [`checked`](../../src/slam/_compiled_interval_kernels.py#L35)
- [`add`](../../src/slam/_compiled_interval_kernels.py#L42)
- [`sub`](../../src/slam/_compiled_interval_kernels.py#L47)
- [`mul`](../../src/slam/_compiled_interval_kernels.py#L52)
- [`cmul`](../../src/slam/_compiled_interval_kernels.py#L58)
- [`square`](../../src/slam/_compiled_interval_kernels.py#L65)
- [`divide`](../../src/slam/_compiled_interval_kernels.py#L72)
- [`tree_sum`](../../src/slam/_compiled_interval_kernels.py#L80)
- [`coefficients`](../../src/slam/_compiled_interval_kernels.py#L92)
- [`monomials`](../../src/slam/_compiled_interval_kernels.py#L126)
- [`evaluate`](../../src/slam/_compiled_interval_kernels.py#L147)
- [`combine`](../../src/slam/_compiled_interval_kernels.py#L167)
- [`support`](../../src/slam/_compiled_interval_kernels.py#L223)
- [`pa`](../../src/slam/_compiled_interval_kernels.py#L242)
- [`ps`](../../src/slam/_compiled_interval_kernels.py#L247)
- [`pm`](../../src/slam/_compiled_interval_kernels.py#L252)
- [`pc`](../../src/slam/_compiled_interval_kernels.py#L257)
- [`pn`](../../src/slam/_compiled_interval_kernels.py#L262)
- [`sq`](../../src/slam/_compiled_interval_kernels.py#L267)
- [`sum3`](../../src/slam/_compiled_interval_kernels.py#L272)
- [`observations`](../../src/slam/_compiled_interval_kernels.py#L277)
- [`midpoint`](../../src/slam/_compiled_interval_kernels.py#L324)
- [`contract`](../../src/slam/_compiled_interval_kernels.py#L329)
- [`direction_norm_lower`](../../src/slam/_compiled_interval_kernels.py#L380)
- [`radii`](../../src/slam/_compiled_interval_kernels.py#L391)
- [`arithmetic_ready`](../../src/slam/_compiled_interval_kernels.py#L447)

### [src/slam/compiled_radial.py](../../src/slam/compiled_radial.py)

Owner: [compiled-proof](catalogue.md#compiled-proof).

- [`_cover`](../../src/slam/compiled_radial.py#L16)
- [`solve_compiled_radial_pose`](../../src/slam/compiled_radial.py#L22)

### [src/slam/interval_tape.py](../../src/slam/interval_tape.py)

Owner: [compiled-proof](catalogue.md#compiled-proof).

- [`_Scalar`](../../src/slam/interval_tape.py#L15)
- [`_Scalar.__init__`](../../src/slam/interval_tape.py#L16)
- [`_Scalar.__add__`](../../src/slam/interval_tape.py#L20)
- [`_Scalar.__neg__`](../../src/slam/interval_tape.py#L25)
- [`_Scalar.__sub__`](../../src/slam/interval_tape.py#L28)
- [`_Scalar.__rsub__`](../../src/slam/interval_tape.py#L31)
- [`_Scalar.__mul__`](../../src/slam/interval_tape.py#L34)
- [`_Graph`](../../src/slam/interval_tape.py#L40)
- [`_Graph.__init__`](../../src/slam/interval_tape.py#L41)
- [`_Graph.node`](../../src/slam/interval_tape.py#L45)
- [`_Graph.scalar`](../../src/slam/interval_tape.py#L52)
- [`_Graph.operation`](../../src/slam/interval_tape.py#L62)
- [`_Graph.input`](../../src/slam/interval_tape.py#L65)
- [`_Points`](../../src/slam/interval_tape.py#L69)
- [`_Points.__init__`](../../src/slam/interval_tape.py#L70)
- [`_Points.__getitem__`](../../src/slam/interval_tape.py#L73)
- [`coefficient_tape`](../../src/slam/interval_tape.py#L78)

## Conditional depth conversion, ideal ray and box-transform budgets

### [src/slam/simulator_sensor_bounds.py](../../src/slam/simulator_sensor_bounds.py)

Owner: [sensor-budget](catalogue.md#sensor-budget).

- [`_q`](../../src/slam/simulator_sensor_bounds.py#L17)
- [`_upper`](../../src/slam/simulator_sensor_bounds.py#L28)
- [`_norm_upper`](../../src/slam/simulator_sensor_bounds.py#L39)
- [`classic_depth_coefficients`](../../src/slam/simulator_sensor_bounds.py#L50)
- [`SensorSourceBudget`](../../src/slam/simulator_sensor_bounds.py#L67)
- [`SensorSourceBudget.__post_init__`](../../src/slam/simulator_sensor_bounds.py#L80)
- [`SensorSourceBudget.snapshot`](../../src/slam/simulator_sensor_bounds.py#L91)
- [`_affine_values`](../../src/slam/simulator_sensor_bounds.py#L98)
- [`ideal_box_transform_budget`](../../src/slam/simulator_sensor_bounds.py#L111)
- [`depth_conversion_budget`](../../src/slam/simulator_sensor_bounds.py#L154)
- [`ideal_frustum_ray_budget`](../../src/slam/simulator_sensor_bounds.py#L207)

## Pixel sampling footprint and paired-world alias witness

### [src/slam/pixel_sampling_evidence.py](../../src/slam/pixel_sampling_evidence.py)

Owner: [pixel-support](catalogue.md#pixel-support).

- [`pixel_footprint_budget`](../../src/slam/pixel_sampling_evidence.py#L7)
- [`hidden_center_strip_witness`](../../src/slam/pixel_sampling_evidence.py#L34)

## Conditional first-surface depth union and open free prefix

### [src/slam/visibility_enclosure.py](../../src/slam/visibility_enclosure.py)

Owner: [visibility-enclosure](catalogue.md#visibility-enclosure).

- [`_interval`](../../src/slam/visibility_enclosure.py#L28)
- [`_box`](../../src/slam/visibility_enclosure.py#L35)
- [`OccupancyEnvelope`](../../src/slam/visibility_enclosure.py#L43)
- [`OccupancyEnvelope.__post_init__`](../../src/slam/visibility_enclosure.py#L53)
- [`_leq`](../../src/slam/visibility_enclosure.py#L62)
- [`_hit_depth`](../../src/slam/visibility_enclosure.py#L74)
- [`_union`](../../src/slam/visibility_enclosure.py#L87)
- [`VisibilityEnclosure`](../../src/slam/visibility_enclosure.py#L98)
- [`VisibilityEnclosure.__post_init__`](../../src/slam/visibility_enclosure.py#L109)
- [`VisibilityEnclosure.snapshot`](../../src/slam/visibility_enclosure.py#L114)
- [`joint_visibility_enclosure`](../../src/slam/visibility_enclosure.py#L135)

## Owned capture transactions and metadata audit

### [src/bridge/capture_session.py](../../src/bridge/capture_session.py)

Owner: [capture-binding](catalogue.md#capture-binding).

- [`CaptureBindingError`](../../src/bridge/capture_session.py#L20)
- [`_text`](../../src/bridge/capture_session.py#L24)
- [`_digest_bytes`](../../src/bridge/capture_session.py#L30)
- [`_pixel_digest`](../../src/bridge/capture_session.py#L34)
- [`OwnedCapture`](../../src/bridge/capture_session.py#L41)
- [`OwnedCapture.rgb`](../../src/bridge/capture_session.py#L63)
- [`OwnedCapture.depth`](../../src/bridge/capture_session.py#L69)
- [`OwnedCapture.snapshot`](../../src/bridge/capture_session.py#L72)
- [`CaptureDecisionBinding`](../../src/bridge/capture_session.py#L77)
- [`CaptureDecisionBinding.__post_init__`](../../src/bridge/capture_session.py#L87)
- [`CaptureDecisionBinding.snapshot`](../../src/bridge/capture_session.py#L94)
- [`BoundDecision`](../../src/bridge/capture_session.py#L102)
- [`OwnedCaptureSession`](../../src/bridge/capture_session.py#L107)
- [`OwnedCaptureSession.__init__`](../../src/bridge/capture_session.py#L115)
- [`OwnedCaptureSession._new_data`](../../src/bridge/capture_session.py#L178)
- [`OwnedCaptureSession.__enter__`](../../src/bridge/capture_session.py#L185)
- [`OwnedCaptureSession.__exit__`](../../src/bridge/capture_session.py#L188)
- [`OwnedCaptureSession.configuration_sha256`](../../src/bridge/capture_session.py#L192)
- [`OwnedCaptureSession.lifecycle_id`](../../src/bridge/capture_session.py#L196)
- [`OwnedCaptureSession.clock_id`](../../src/bridge/capture_session.py#L202)
- [`OwnedCaptureSession.simulation_time`](../../src/bridge/capture_session.py#L205)
- [`OwnedCaptureSession.writer_trace_sha256`](../../src/bridge/capture_session.py#L211)
- [`OwnedCaptureSession._record_writer`](../../src/bridge/capture_session.py#L216)
- [`OwnedCaptureSession._ready`](../../src/bridge/capture_session.py#L221)
- [`OwnedCaptureSession._callbacks_clear`](../../src/bridge/capture_session.py#L228)
- [`OwnedCaptureSession._time`](../../src/bridge/capture_session.py#L241)
- [`OwnedCaptureSession._writer`](../../src/bridge/capture_session.py#L247)
- [`OwnedCaptureSession.step`](../../src/bridge/capture_session.py#L254)
- [`OwnedCaptureSession.set_controls`](../../src/bridge/capture_session.py#L271)
- [`OwnedCaptureSession.reset`](../../src/bridge/capture_session.py#L286)
- [`OwnedCaptureSession.capture`](../../src/bridge/capture_session.py#L312)
- [`OwnedCaptureSession.decide`](../../src/bridge/capture_session.py#L360)
- [`OwnedCaptureSession.use_bound_decision`](../../src/bridge/capture_session.py#L390)
- [`OwnedCaptureSession.close`](../../src/bridge/capture_session.py#L426)

### [src/slam/reference_evidence.py](../../src/slam/reference_evidence.py)

Owner: [capture-binding](catalogue.md#capture-binding).

- [`_text`](../../src/slam/reference_evidence.py#L31)
- [`_digest`](../../src/slam/reference_evidence.py#L37)
- [`configuration_sha256`](../../src/slam/reference_evidence.py#L43)
- [`rgb_sha256`](../../src/slam/reference_evidence.py#L55)
- [`_unique_pairs`](../../src/slam/reference_evidence.py#L65)
- [`_bad_constant`](../../src/slam/reference_evidence.py#L74)
- [`_document`](../../src/slam/reference_evidence.py#L78)
- [`_time`](../../src/slam/reference_evidence.py#L91)
- [`ReferenceAuditContext`](../../src/slam/reference_evidence.py#L107)
- [`ReferenceAuditContext.__post_init__`](../../src/slam/reference_evidence.py#L117)
- [`ReferenceAuditContext.bindings`](../../src/slam/reference_evidence.py#L124)
- [`ReferenceAuditContext.image_shape`](../../src/slam/reference_evidence.py#L128)
- [`ReferenceInputAudit`](../../src/slam/reference_evidence.py#L133)
- [`ReferenceInputAudit.__post_init__`](../../src/slam/reference_evidence.py#L149)
- [`ReferenceInputAudit.snapshot`](../../src/slam/reference_evidence.py#L160)
- [`ReferenceEvidenceAuditor`](../../src/slam/reference_evidence.py#L164)
- [`ReferenceEvidenceAuditor.__init__`](../../src/slam/reference_evidence.py#L173)
- [`ReferenceEvidenceAuditor._bindings`](../../src/slam/reference_evidence.py#L183)
- [`ReferenceEvidenceAuditor.inspect`](../../src/slam/reference_evidence.py#L192)

### [tests/bridge/test_capture_writer_trace.py](../../tests/bridge/test_capture_writer_trace.py)

Owner: [capture-binding](catalogue.md#capture-binding).

- [`source`](../../tests/bridge/test_capture_writer_trace.py#L19)
- [`root_digest`](../../tests/bridge/test_capture_writer_trace.py#L22)
- [`append`](../../tests/bridge/test_capture_writer_trace.py#L27)
- [`test_exact_independent_hash_chain_and_capture_binding`](../../tests/bridge/test_capture_writer_trace.py#L32)
- [`test_equal_time_epoch_different_controls_cannot_alias_a_protocol`](../../tests/bridge/test_capture_writer_trace.py#L47)
- [`test_same_total_steps_with_different_grouping_retains_exact_transcript`](../../tests/bridge/test_capture_writer_trace.py#L57)
- [`test_refused_invalid_controls_and_writer_reentry_do_not_change_chain`](../../tests/bridge/test_capture_writer_trace.py#L65)
- [`test_failed_step_cannot_mint_usable_completed_transcript`](../../tests/bridge/test_capture_writer_trace.py#L79)

### [tests/bridge/test_bound_decision_use.py](../../tests/bridge/test_bound_decision_use.py)

Owner: [capture-binding](catalogue.md#capture-binding).

- [`bind`](../../tests/bridge/test_bound_decision_use.py#L12)
- [`test_genuine_current_receipt_reuse_does_not_redeem_capture_again`](../../tests/bridge/test_bound_decision_use.py#L17)
- [`test_only_current_source_minted_receipt_is_reusable`](../../tests/bridge/test_bound_decision_use.py#L28)
- [`test_other_camera_capture_does_not_change_frozen_geometry_or_a_receipt`](../../tests/bridge/test_bound_decision_use.py#L45)
- [`test_writers_capture_and_nested_decisions_are_denied_inside_bound_use`](../../tests/bridge/test_bound_decision_use.py#L51)
- [`test_consumer_exception_does_not_assert_map_rollback_or_revive_capture`](../../tests/bridge/test_bound_decision_use.py#L64)
- [`test_postcheck_failure_invalidates_receipt_and_faults_source`](../../tests/bridge/test_bound_decision_use.py#L74)
- [`test_source_writer_waits_for_bound_transaction`](../../tests/bridge/test_bound_decision_use.py#L83)

## Active OpenGL readback diagnostics

### [src/bridge/gl_readback_audit.py](../../src/bridge/gl_readback_audit.py)

Owner: [gl-audit](catalogue.md#gl-audit).

- [`GLReadbackAudit`](../../src/bridge/gl_readback_audit.py#L13)
- [`GLReadbackAudit.__post_init__`](../../src/bridge/gl_readback_audit.py#L22)
- [`GLReadbackAudit.snapshot`](../../src/bridge/gl_readback_audit.py#L27)
- [`_int`](../../src/bridge/gl_readback_audit.py#L34)
- [`_bindings`](../../src/bridge/gl_readback_audit.py#L43)
- [`_query_current_context`](../../src/bridge/gl_readback_audit.py#L48)
- [`inspect_classic_gl`](../../src/bridge/gl_readback_audit.py#L136)

## RGB acquisition-to-conditional-proof diagnostic

### [src/slam/rgb_proof_diagnostic.py](../../src/slam/rgb_proof_diagnostic.py)

Owner: [rgb-proof](catalogue.md#rgb-proof).

- [`DiagnosticAssociation`](../../src/slam/rgb_proof_diagnostic.py#L26)
- [`DiagnosticAssociation.__post_init__`](../../src/slam/rgb_proof_diagnostic.py#L31)
- [`DiagnosticPremises`](../../src/slam/rgb_proof_diagnostic.py#L47)
- [`DiagnosticPremises.__post_init__`](../../src/slam/rgb_proof_diagnostic.py#L54)
- [`DiagnosticCapture`](../../src/slam/rgb_proof_diagnostic.py#L75)
- [`SimulationClock`](../../src/slam/rgb_proof_diagnostic.py#L83)
- [`SimulationClock.__post_init__`](../../src/slam/rgb_proof_diagnostic.py#L88)
- [`measured_model`](../../src/slam/rgb_proof_diagnostic.py#L93)
- [`RGBProofDiagnostic`](../../src/slam/rgb_proof_diagnostic.py#L121)
- [`RGBProofDiagnostic.__post_init__`](../../src/slam/rgb_proof_diagnostic.py#L144)
- [`RGBProofDiagnostic.snapshot`](../../src/slam/rgb_proof_diagnostic.py#L151)
- [`run_rgb_proof_diagnostic`](../../src/slam/rgb_proof_diagnostic.py#L163)

## Observed floor-plane extraction, history and reacquisition

### [src/exploration/floor_filter.py](../../src/exploration/floor_filter.py)

Owner: [floor-model](catalogue.md#floor-model).

- [`FloorFilter`](../../src/exploration/floor_filter.py#L16)
- [`FloorFilter.__post_init__`](../../src/exploration/floor_filter.py#L24)
- [`FloorFilter.mask`](../../src/exploration/floor_filter.py#L34)
- [`FloorTracker`](../../src/exploration/floor_filter.py#L97)
- [`FloorTracker.__init__`](../../src/exploration/floor_filter.py#L108)
- [`FloorTracker.plane`](../../src/exploration/floor_filter.py#L114)
- [`FloorTracker._fit`](../../src/exploration/floor_filter.py#L117)
- [`FloorTracker.mask`](../../src/exploration/floor_filter.py#L131)

## Categorical XY planning map and trajectory free-space stamps

### [src/exploration/occupancy_grid.py](../../src/exploration/occupancy_grid.py)

Owner: [planning-grid](catalogue.md#planning-grid).

- [`OccupancyGrid2D`](../../src/exploration/occupancy_grid.py#L20)
- [`OccupancyGrid2D.world_to_grid`](../../src/exploration/occupancy_grid.py#L37)
- [`OccupancyGrid2D.grid_to_world`](../../src/exploration/occupancy_grid.py#L46)
- [`OccupancyGrid2D.is_free`](../../src/exploration/occupancy_grid.py#L52)
- [`project_voxels_to_2d`](../../src/exploration/occupancy_grid.py#L59)

## Frontier extraction, connectivity and cluster ranking

### [src/exploration/frontier_detector.py](../../src/exploration/frontier_detector.py)

Owner: [frontiers](catalogue.md#frontiers).

- [`FrontierCluster`](../../src/exploration/frontier_detector.py#L23)
- [`FrontierDetector`](../../src/exploration/frontier_detector.py#L45)
- [`FrontierDetector.__init__`](../../src/exploration/frontier_detector.py#L53)
- [`FrontierDetector.detect`](../../src/exploration/frontier_detector.py#L57)
- [`FrontierDetector._cluster_bfs`](../../src/exploration/frontier_detector.py#L127)

### [src/exploration/goal_selector.py](../../src/exploration/goal_selector.py)

Owner: [frontiers](catalogue.md#frontiers).

- [`GoalSelector`](../../src/exploration/goal_selector.py#L18)
- [`GoalSelector.__init__`](../../src/exploration/goal_selector.py#L26)
- [`GoalSelector.strategy`](../../src/exploration/goal_selector.py#L32)
- [`GoalSelector.select`](../../src/exploration/goal_selector.py#L35)
- [`GoalSelector.select_with_bias`](../../src/exploration/goal_selector.py#L64)
- [`GoalSelector.navigation_candidates`](../../src/exploration/goal_selector.py#L90)

## Inflation and approximate Voronoi gradient costs

### [src/exploration/costmap.py](../../src/exploration/costmap.py)

Owner: [costmap](catalogue.md#costmap).

- [`build_costmap`](../../src/exploration/costmap.py#L16)
- [`_voronoi_distance`](../../src/exploration/costmap.py#L79)

## Eight-neighbor A*, continuous route checks and checked smoothing

### [src/exploration/path_planner.py](../../src/exploration/path_planner.py)

Owner: [astar-planner](catalogue.md#astar-planner).

- [`_octile_heuristic`](../../src/exploration/path_planner.py#L32)
- [`PathPlanner`](../../src/exploration/path_planner.py#L42)
- [`PathPlanner.__init__`](../../src/exploration/path_planner.py#L50)
- [`PathPlanner.set_clearance_radius`](../../src/exploration/path_planner.py#L73)
- [`PathPlanner._get_inflation_cost`](../../src/exploration/path_planner.py#L81)
- [`PathPlanner.reachable_mask`](../../src/exploration/path_planner.py#L115)
- [`PathPlanner.start_is_blocked`](../../src/exploration/path_planner.py#L130)
- [`PathPlanner.plan`](../../src/exploration/path_planner.py#L139)
- [`PathPlanner._reconstruct_path`](../../src/exploration/path_planner.py#L240)
- [`PathPlanner.path_is_clear`](../../src/exploration/path_planner.py#L278)

### [src/exploration/path_smoother.py](../../src/exploration/path_smoother.py)

Owner: [astar-planner](catalogue.md#astar-planner).

- [`smooth_path`](../../src/exploration/path_smoother.py#L12)

## Go2 all-joint geometric envelope and planning radius

### [src/bridge/platforms/go2_geometry.py](../../src/bridge/platforms/go2_geometry.py)

Owner: [geometry-envelope](catalogue.md#geometry-envelope).

- [`_maximum_rotated_norm`](../../src/bridge/platforms/go2_geometry.py#L21)
- [`primitive_radius`](../../src/bridge/platforms/go2_geometry.py#L35)
- [`audit_go2_envelope`](../../src/bridge/platforms/go2_geometry.py#L49)

### [src/exploration/config.py](../../src/exploration/config.py)

Owner: [geometry-envelope](catalogue.md#geometry-envelope).

- [`ExplorationConfig`](../../src/exploration/config.py#L12)
- [`ExplorationConfig.planning_radius`](../../src/exploration/config.py#L78)

### [scripts/audit_planning_envelope.py](../../scripts/audit_planning_envelope.py)

Owner: [geometry-envelope](catalogue.md#geometry-envelope).

- [`projected_outline`](../../scripts/audit_planning_envelope.py#L32)
- [`overlay`](../../scripts/audit_planning_envelope.py#L54)
- [`main`](../../scripts/audit_planning_envelope.py#L98)

### [src/exploration/evaluation/geometry_audit.py](../../src/exploration/evaluation/geometry_audit.py)

Owner: [geometry-envelope](catalogue.md#geometry-envelope).


## Lookahead proportional-heading waypoint control

### [src/control/waypoint_runner.py](../../src/control/waypoint_runner.py)

Owner: [waypoint-control](catalogue.md#waypoint-control).

- [`WaypointRunner`](../../src/control/waypoint_runner.py#L16)
- [`WaypointRunner.__init__`](../../src/control/waypoint_runner.py#L40)
- [`WaypointRunner.get_velocity`](../../src/control/waypoint_runner.py#L76)
- [`WaypointRunner.is_complete`](../../src/control/waypoint_runner.py#L162)
- [`WaypointRunner.current_waypoint_index`](../../src/control/waypoint_runner.py#L166)
- [`WaypointRunner.current_waypoint`](../../src/control/waypoint_runner.py#L170)
- [`WaypointRunner.waypoint_count`](../../src/control/waypoint_runner.py#L177)

## Predicted motion, stopping tail and observed-map command gate

### [src/control/motion_clearance.py](../../src/control/motion_clearance.py)

Owner: [motion-guard](catalogue.md#motion-guard).

- [`ClearanceDecision`](../../src/control/motion_clearance.py#L20)
- [`_approach`](../../src/control/motion_clearance.py#L30)
- [`project_motion`](../../src/control/motion_clearance.py#L36)
- [`MotionClearanceGuard`](../../src/control/motion_clearance.py#L84)
- [`MotionClearanceGuard.__init__`](../../src/control/motion_clearance.py#L85)
- [`MotionClearanceGuard.preview`](../../src/control/motion_clearance.py#L98)
- [`MotionClearanceGuard._remember_command`](../../src/control/motion_clearance.py#L109)
- [`MotionClearanceGuard.filter`](../../src/control/motion_clearance.py#L115)

## Bounded recovery, progress monitoring and hypothetical route previews

### [src/exploration/blocked_navigation.py](../../src/exploration/blocked_navigation.py)

Owner: [recovery](catalogue.md#recovery).

- [`BlockedNavigation`](../../src/exploration/blocked_navigation.py#L7)
- [`BlockedNavigation.__init__`](../../src/exploration/blocked_navigation.py#L8)
- [`BlockedNavigation.snapshot`](../../src/exploration/blocked_navigation.py#L33)
- [`BlockedNavigation.block`](../../src/exploration/blocked_navigation.py#L39)
- [`BlockedNavigation.fail`](../../src/exploration/blocked_navigation.py#L49)
- [`BlockedNavigation.installed`](../../src/exploration/blocked_navigation.py#L53)
- [`BlockedNavigation.observe`](../../src/exploration/blocked_navigation.py#L62)
- [`BlockedNavigation.next_action`](../../src/exploration/blocked_navigation.py#L97)
- [`BlockedNavigation.start_recovery`](../../src/exploration/blocked_navigation.py#L117)

### [src/exploration/progress_monitor.py](../../src/exploration/progress_monitor.py)

Owner: [recovery](catalogue.md#recovery).

- [`ProgressMonitor`](../../src/exploration/progress_monitor.py#L8)
- [`ProgressMonitor.__init__`](../../src/exploration/progress_monitor.py#L16)
- [`ProgressMonitor.reset`](../../src/exploration/progress_monitor.py#L25)
- [`ProgressMonitor.update`](../../src/exploration/progress_monitor.py#L31)

### [src/exploration/route_preview.py](../../src/exploration/route_preview.py)

Owner: [recovery](catalogue.md#recovery).

- [`RoutePreview`](../../src/exploration/route_preview.py#L19)
- [`_Forecast`](../../src/exploration/route_preview.py#L26)
- [`_Forecast.__init__`](../../src/exploration/route_preview.py#L27)
- [`_Forecast.check`](../../src/exploration/route_preview.py#L41)
- [`_Forecast.advance`](../../src/exploration/route_preview.py#L45)
- [`preview_route`](../../src/exploration/route_preview.py#L62)
- [`preview_recovery_endpoint`](../../src/exploration/route_preview.py#L93)

## Exploration lifecycle and gate composition

### [src/exploration/exploration_loop.py](../../src/exploration/exploration_loop.py)

Owner: [exploration-loop](catalogue.md#exploration-loop).

- [`StepMetrics`](../../src/exploration/exploration_loop.py#L32)
- [`StuckRecovery`](../../src/exploration/exploration_loop.py#L64)
- [`StuckRecovery.__init__`](../../src/exploration/exploration_loop.py#L72)
- [`StuckRecovery.trigger`](../../src/exploration/exploration_loop.py#L93)
- [`StuckRecovery.step`](../../src/exploration/exploration_loop.py#L101)
- [`StuckRecovery.is_active`](../../src/exploration/exploration_loop.py#L131)
- [`StuckRecovery.cancel`](../../src/exploration/exploration_loop.py#L134)
- [`ExplorationLoop`](../../src/exploration/exploration_loop.py#L141)
- [`ExplorationLoop.__init__`](../../src/exploration/exploration_loop.py#L158)
- [`ExplorationLoop.frontier_detector`](../../src/exploration/exploration_loop.py#L253)
- [`ExplorationLoop.measurement_state`](../../src/exploration/exploration_loop.py#L257)
- [`ExplorationLoop.slam_backend_type`](../../src/exploration/exploration_loop.py#L279)
- [`ExplorationLoop.observed_floor_xy`](../../src/exploration/exploration_loop.py#L283)
- [`ExplorationLoop.planning_grid`](../../src/exploration/exploration_loop.py#L288)
- [`ExplorationLoop.frontier_resolution`](../../src/exploration/exploration_loop.py#L297)
- [`ExplorationLoop.last_coverage`](../../src/exploration/exploration_loop.py#L301)
- [`ExplorationLoop.config`](../../src/exploration/exploration_loop.py#L305)
- [`ExplorationLoop.set_waypoint_target`](../../src/exploration/exploration_loop.py#L308)
- [`ExplorationLoop.skill_trace_jsonl`](../../src/exploration/exploration_loop.py#L321)
- [`ExplorationLoop._update_slam`](../../src/exploration/exploration_loop.py#L331)
- [`ExplorationLoop._check_stuck`](../../src/exploration/exploration_loop.py#L414)
- [`ExplorationLoop._should_rescan`](../../src/exploration/exploration_loop.py#L432)
- [`ExplorationLoop._evaluate_frontiers`](../../src/exploration/exploration_loop.py#L457)
- [`ExplorationLoop._executable_runner`](../../src/exploration/exploration_loop.py#L609)
- [`ExplorationLoop.step_once`](../../src/exploration/exploration_loop.py#L641)
- [`ExplorationLoop._guard_state`](../../src/exploration/exploration_loop.py#L665)
- [`ExplorationLoop._blocked_proposal`](../../src/exploration/exploration_loop.py#L675)
- [`ExplorationLoop._step_once_proposal`](../../src/exploration/exploration_loop.py#L726)
- [`ExplorationLoop.run`](../../src/exploration/exploration_loop.py#L849)

## Two-robot Voronoi bias and synchronous orchestration

### [src/coordination/voronoi_partitioner.py](../../src/coordination/voronoi_partitioner.py)

Owner: [region-coordination](catalogue.md#region-coordination).

- [`VoronoiPartitioner`](../../src/coordination/voronoi_partitioner.py#L16)
- [`VoronoiPartitioner.__init__`](../../src/coordination/voronoi_partitioner.py#L24)
- [`VoronoiPartitioner.update_positions`](../../src/coordination/voronoi_partitioner.py#L28)
- [`VoronoiPartitioner.assign_frontiers`](../../src/coordination/voronoi_partitioner.py#L37)
- [`VoronoiPartitioner.score_frontier_with_bias`](../../src/coordination/voronoi_partitioner.py#L71)
- [`VoronoiPartitioner.should_repartition`](../../src/coordination/voronoi_partitioner.py#L115)

### [src/coordination/coordinator.py](../../src/coordination/coordinator.py)

Owner: [region-coordination](catalogue.md#region-coordination).

- [`RobotVizData`](../../src/coordination/coordinator.py#L48)
- [`RobotVizData.__getitem__`](../../src/coordination/coordinator.py#L72)
- [`RobotVizData.get`](../../src/coordination/coordinator.py#L78)
- [`RobotVizData.__contains__`](../../src/coordination/coordinator.py#L81)
- [`CoordinationResult`](../../src/coordination/coordinator.py#L86)
- [`CoordinationStep`](../../src/coordination/coordinator.py#L99)
- [`Coordinator`](../../src/coordination/coordinator.py#L107)
- [`Coordinator.__init__`](../../src/coordination/coordinator.py#L123)
- [`Coordinator.step_count`](../../src/coordination/coordinator.py#L188)
- [`Coordinator.merge_count`](../../src/coordination/coordinator.py#L192)
- [`Coordinator.robots`](../../src/coordination/coordinator.py#L196)
- [`Coordinator.detector`](../../src/coordination/coordinator.py#L200)
- [`Coordinator.describer`](../../src/coordination/coordinator.py#L211)
- [`Coordinator.handle_command`](../../src/coordination/coordinator.py#L214)
- [`Coordinator.restart_requested`](../../src/coordination/coordinator.py#L219)
- [`Coordinator.restart_positions`](../../src/coordination/coordinator.py#L223)
- [`Coordinator.set_viz`](../../src/coordination/coordinator.py#L226)
- [`Coordinator._attach_gt_extractor_if_possible`](../../src/coordination/coordinator.py#L235)
- [`Coordinator.set_freeze_motion`](../../src/coordination/coordinator.py#L289)
- [`Coordinator.request_stop`](../../src/coordination/coordinator.py#L292)
- [`Coordinator.reset_merger`](../../src/coordination/coordinator.py#L295)
- [`Coordinator.get_robot_status`](../../src/coordination/coordinator.py#L302)
- [`Coordinator.get_robot_coverage`](../../src/coordination/coordinator.py#L325)
- [`Coordinator.reset_for_restart`](../../src/coordination/coordinator.py#L341)
- [`Coordinator._command_handler`](../../src/coordination/coordinator.py#L385)
- [`Coordinator._get_voronoi_geometry`](../../src/coordination/coordinator.py#L466)
- [`Coordinator._gather_frontier_cells`](../../src/coordination/coordinator.py#L478)
- [`Coordinator._setup_subscriptions`](../../src/coordination/coordinator.py#L500)
- [`Coordinator._teardown_subscriptions`](../../src/coordination/coordinator.py#L516)
- [`Coordinator.start`](../../src/coordination/coordinator.py#L526)
- [`Coordinator.advance`](../../src/coordination/coordinator.py#L545)
- [`Coordinator.deactivate_robot`](../../src/coordination/coordinator.py#L672)
- [`Coordinator.close`](../../src/coordination/coordinator.py#L679)
- [`Coordinator.run`](../../src/coordination/coordinator.py#L704)
- [`Coordinator._compute_partition`](../../src/coordination/coordinator.py#L728)
- [`Coordinator._check_repartition`](../../src/coordination/coordinator.py#L741)
- [`Coordinator._merge_occupancy_maps`](../../src/coordination/coordinator.py#L760)
- [`Coordinator._merge_via_protocol`](../../src/coordination/coordinator.py#L773)
- [`Coordinator._legacy_merge`](../../src/coordination/coordinator.py#L801)
- [`Coordinator._send_viz_update`](../../src/coordination/coordinator.py#L822)

### [src/coordination/robot_instance.py](../../src/coordination/robot_instance.py)

Owner: [region-coordination](catalogue.md#region-coordination).

- [`RobotMapMessage`](../../src/coordination/robot_instance.py#L27)
- [`RobotInstance`](../../src/coordination/robot_instance.py#L40)
- [`RobotInstance.get_pose`](../../src/coordination/robot_instance.py#L55)
- [`RobotInstance.get_occupied_voxels`](../../src/coordination/robot_instance.py#L62)
- [`RobotInstance.get_cloud_data`](../../src/coordination/robot_instance.py#L66)
- [`RobotInstance.publish_map_state`](../../src/coordination/robot_instance.py#L70)
- [`RobotInstance.create`](../../src/coordination/robot_instance.py#L88)

### [src/coordination/spawn.py](../../src/coordination/spawn.py)

Owner: [region-coordination](catalogue.md#region-coordination).

- [`generate_robot_ids`](../../src/coordination/spawn.py#L28)
- [`generate_spawn_positions`](../../src/coordination/spawn.py#L33)

## World-frame voxel union (icp_union name)

### [src/coordination/map_merger.py](../../src/coordination/map_merger.py)

Owner: [union-merge](catalogue.md#union-merge).

- [`MapMerger`](../../src/coordination/map_merger.py#L24)
- [`MapMerger.__init__`](../../src/coordination/map_merger.py#L30)
- [`MapMerger.merge`](../../src/coordination/map_merger.py#L47)
- [`MapMerger.merge_from_voxels`](../../src/coordination/map_merger.py#L67)
- [`MapMerger.merge_voxels`](../../src/coordination/map_merger.py#L91)
- [`MapMerger.merge_point_clouds`](../../src/coordination/map_merger.py#L113)
- [`MapMerger._apply_transform`](../../src/coordination/map_merger.py#L124)
- [`MapMerger._merge_clouds_from_voxels`](../../src/coordination/map_merger.py#L134)
- [`MapMerger.last_merged_voxels`](../../src/coordination/map_merger.py#L146)
- [`MapMerger.last_merged_cloud`](../../src/coordination/map_merger.py#L150)

### [src/coordination/merge_strategies/icp_union.py](../../src/coordination/merge_strategies/icp_union.py)

Owner: [union-merge](catalogue.md#union-merge).

- [`ICPUnionStrategy`](../../src/coordination/merge_strategies/icp_union.py#L17)
- [`ICPUnionStrategy.__init__`](../../src/coordination/merge_strategies/icp_union.py#L38)
- [`ICPUnionStrategy.merge`](../../src/coordination/merge_strategies/icp_union.py#L41)
- [`ICPUnionStrategy.reset`](../../src/coordination/merge_strategies/icp_union.py#L73)
- [`ICPUnionStrategy.last_merged_voxels`](../../src/coordination/merge_strategies/icp_union.py#L78)
- [`ICPUnionStrategy.last_merged_cloud`](../../src/coordination/merge_strategies/icp_union.py#L83)

## Optional Open3D pose-graph merging

### [src/coordination/merge_strategies/pgo_open3d.py](../../src/coordination/merge_strategies/pgo_open3d.py)

Owner: [pgo-open3d](catalogue.md#pgo-open3d).

- [`_detect_loop_closure`](../../src/coordination/merge_strategies/pgo_open3d.py#L27)
- [`_voxel_downsample_points`](../../src/coordination/merge_strategies/pgo_open3d.py#L66)
- [`Open3DPGOStrategy`](../../src/coordination/merge_strategies/pgo_open3d.py#L78)
- [`Open3DPGOStrategy.__init__`](../../src/coordination/merge_strategies/pgo_open3d.py#L138)
- [`Open3DPGOStrategy.merge`](../../src/coordination/merge_strategies/pgo_open3d.py#L163)
- [`Open3DPGOStrategy.reset`](../../src/coordination/merge_strategies/pgo_open3d.py#L388)
- [`Open3DPGOStrategy.last_merged_voxels`](../../src/coordination/merge_strategies/pgo_open3d.py#L395)
- [`Open3DPGOStrategy.last_merged_cloud`](../../src/coordination/merge_strategies/pgo_open3d.py#L400)
- [`Open3DPGOStrategy._get_spawn_fallback_transform`](../../src/coordination/merge_strategies/pgo_open3d.py#L408)

## Optional GTSAM iSAM2 incremental merging

### [src/coordination/merge_strategies/pgo_gtsam.py](../../src/coordination/merge_strategies/pgo_gtsam.py)

Owner: [pgo-gtsam](catalogue.md#pgo-gtsam).

- [`GTSAMPGOStrategy`](../../src/coordination/merge_strategies/pgo_gtsam.py#L38)
- [`GTSAMPGOStrategy.__init__`](../../src/coordination/merge_strategies/pgo_gtsam.py#L112)
- [`GTSAMPGOStrategy.merge`](../../src/coordination/merge_strategies/pgo_gtsam.py#L168)
- [`GTSAMPGOStrategy.reset`](../../src/coordination/merge_strategies/pgo_gtsam.py#L362)
- [`GTSAMPGOStrategy.last_merged_voxels`](../../src/coordination/merge_strategies/pgo_gtsam.py#L372)
- [`GTSAMPGOStrategy.last_merged_cloud`](../../src/coordination/merge_strategies/pgo_gtsam.py#L377)
- [`GTSAMPGOStrategy._get_spawn_fallback_transform`](../../src/coordination/merge_strategies/pgo_gtsam.py#L385)

## Go2 joint-waveform analytical trot and command transitions

### [src/locomotion/gait_controller.py](../../src/locomotion/gait_controller.py)

Owner: [analytical-gait](catalogue.md#analytical-gait).

- [`TrotGaitController`](../../src/locomotion/gait_controller.py#L20)
- [`TrotGaitController.__init__`](../../src/locomotion/gait_controller.py#L36)
- [`TrotGaitController.compute`](../../src/locomotion/gait_controller.py#L47)
- [`TrotGaitController._leg_targets`](../../src/locomotion/gait_controller.py#L102)

### [src/locomotion/gait_params.py](../../src/locomotion/gait_params.py)

Owner: [analytical-gait](catalogue.md#analytical-gait).

- [`GaitParams`](../../src/locomotion/gait_params.py#L8)

### [src/locomotion/command_filter.py](../../src/locomotion/command_filter.py)

Owner: [analytical-gait](catalogue.md#analytical-gait).

- [`filter_gait_command`](../../src/locomotion/command_filter.py#L5)

### [src/locomotion/xml_patcher.py](../../src/locomotion/xml_patcher.py)

Owner: [analytical-gait](catalogue.md#analytical-gait).

- [`patch_actuators_to_position`](../../src/locomotion/xml_patcher.py#L23)
- [`patch_actuators_to_position_with_floor`](../../src/locomotion/xml_patcher.py#L65)

## Controller registry, analytical adapter and unavailable families

### [src/locomotion/controllers.py](../../src/locomotion/controllers.py)

Owner: [controller-families](catalogue.md#controller-families).

- [`LocomotionCommand`](../../src/locomotion/controllers.py#L73)
- [`ControllerResult`](../../src/locomotion/controllers.py#L83)
- [`LocomotionController`](../../src/locomotion/controllers.py#L91)
- [`LocomotionController.reset`](../../src/locomotion/controllers.py#L97)
- [`LocomotionController.compute`](../../src/locomotion/controllers.py#L101)
- [`LocomotionController.available`](../../src/locomotion/controllers.py#L111)
- [`UnavailableControllerError`](../../src/locomotion/controllers.py#L116)
- [`validate_controller_target`](../../src/locomotion/controllers.py#L120)
- [`_stable_parameter_hash`](../../src/locomotion/controllers.py#L138)
- [`controller_metadata`](../../src/locomotion/controllers.py#L143)
- [`_validate_capabilities`](../../src/locomotion/controllers.py#L169)
- [`_load_class`](../../src/locomotion/controllers.py#L200)
- [`_probe_availability`](../../src/locomotion/controllers.py#L210)
- [`ControllerRegistry`](../../src/locomotion/controllers.py#L229)
- [`ControllerRegistry.register`](../../src/locomotion/controllers.py#L236)
- [`ControllerRegistry.list_controllers`](../../src/locomotion/controllers.py#L244)
- [`ControllerRegistry.create`](../../src/locomotion/controllers.py#L289)
- [`ControllerRegistry.get_default`](../../src/locomotion/controllers.py#L315)
- [`ControllerRegistry._parameter_summary`](../../src/locomotion/controllers.py#L319)
- [`ControllerRegistry._clear`](../../src/locomotion/controllers.py#L327)
- [`locomotion_controller`](../../src/locomotion/controllers.py#L333)
- [`_velocity_command_limits`](../../src/locomotion/controllers.py#L348)
- [`_analytical_capabilities`](../../src/locomotion/controllers.py#L356)
- [`_placeholder_capabilities`](../../src/locomotion/controllers.py#L376)
- [`AnalyticalTrotController`](../../src/locomotion/controllers.py#L398)
- [`AnalyticalTrotController.__init__`](../../src/locomotion/controllers.py#L409)
- [`AnalyticalTrotController.available`](../../src/locomotion/controllers.py#L421)
- [`AnalyticalTrotController.parameter_summary`](../../src/locomotion/controllers.py#L425)
- [`AnalyticalTrotController.reset`](../../src/locomotion/controllers.py#L428)
- [`AnalyticalTrotController.compute`](../../src/locomotion/controllers.py#L432)
- [`_UnavailableControllerBase`](../../src/locomotion/controllers.py#L446)
- [`_UnavailableControllerBase.__init__`](../../src/locomotion/controllers.py#L455)
- [`_UnavailableControllerBase.available`](../../src/locomotion/controllers.py#L459)
- [`_UnavailableControllerBase.parameter_summary`](../../src/locomotion/controllers.py#L463)
- [`ResidualPolicyController`](../../src/locomotion/controllers.py#L468)
- [`DirectPolicyController`](../../src/locomotion/controllers.py#L474)
- [`MPCController`](../../src/locomotion/controllers.py#L480)
- [`WBCController`](../../src/locomotion/controllers.py#L486)

### [src/locomotion/controller_dispatch.py](../../src/locomotion/controller_dispatch.py)

Owner: [controller-families](catalogue.md#controller-families).

- [`command_from_velocity`](../../src/locomotion/controller_dispatch.py#L24)
- [`compute_controller_action`](../../src/locomotion/controller_dispatch.py#L45)
- [`apply_controller_target`](../../src/locomotion/controller_dispatch.py#L62)
- [`dispatch_controller`](../../src/locomotion/controller_dispatch.py#L97)

## AGIBOT X2 external affine policy adapter

### [src/locomotion/x2_controller.py](../../src/locomotion/x2_controller.py)

Owner: [x2-policy](catalogue.md#x2-policy).

- [`X2PolicyController`](../../src/locomotion/x2_controller.py#L12)
- [`X2PolicyController.__init__`](../../src/locomotion/x2_controller.py#L13)
- [`X2PolicyController.compute`](../../src/locomotion/x2_controller.py#L37)
- [`X2PolicyController.health`](../../src/locomotion/x2_controller.py#L97)
- [`X2PolicyController.reset`](../../src/locomotion/x2_controller.py#L100)
- [`X2PolicyController._load_policy`](../../src/locomotion/x2_controller.py#L103)
- [`X2PolicyController._qpos_or_raise`](../../src/locomotion/x2_controller.py#L139)
- [`X2PolicyController._bounds_or_raise`](../../src/locomotion/x2_controller.py#L147)

## Seeded locomotion environment, disturbances and comparison metrics

### [src/locomotion/env.py](../../src/locomotion/env.py)

Owner: [locomotion-benchmark](catalogue.md#locomotion-benchmark).

- [`ArgusGo2EnvConfig`](../../src/locomotion/env.py#L27)
- [`ArgusGo2Env`](../../src/locomotion/env.py#L39)
- [`ArgusGo2Env.__init__`](../../src/locomotion/env.py#L44)
- [`ArgusGo2Env.reset`](../../src/locomotion/env.py#L76)
- [`ArgusGo2Env.step`](../../src/locomotion/env.py#L114)
- [`ArgusGo2Env.close`](../../src/locomotion/env.py#L185)
- [`ArgusGo2Env.step_count`](../../src/locomotion/env.py#L195)
- [`ArgusGo2Env.last_locomotion_metrics_summary`](../../src/locomotion/env.py#L200)
- [`ArgusGo2Env._resolved_model_dir`](../../src/locomotion/env.py#L206)
- [`ArgusGo2Env._validate_velocity_action`](../../src/locomotion/env.py#L211)
- [`ArgusGo2Env._try_initialize_mujoco`](../../src/locomotion/env.py#L223)
- [`ArgusGo2Env._load_heightfield_data`](../../src/locomotion/env.py#L248)
- [`ArgusGo2Env._reset_mujoco_state`](../../src/locomotion/env.py#L263)
- [`ArgusGo2Env._is_real_mujoco_model`](../../src/locomotion/env.py#L292)
- [`ArgusGo2Env._apply_push_disturbance`](../../src/locomotion/env.py#L295)
- [`ArgusGo2Env._command_at_time`](../../src/locomotion/env.py#L313)
- [`ArgusGo2Env._base_pose_snapshot`](../../src/locomotion/env.py#L325)
- [`ArgusGo2Env._record_locomotion_metrics`](../../src/locomotion/env.py#L335)
- [`ArgusGo2Env._contact_payload`](../../src/locomotion/env.py#L375)
- [`ArgusGo2Env._qpos_snapshot`](../../src/locomotion/env.py#L380)
- [`ArgusGo2Env._qvel_snapshot`](../../src/locomotion/env.py#L387)
- [`ArgusGo2Env._yaw_from_qpos`](../../src/locomotion/env.py#L394)
- [`ArgusGo2Env._roll_pitch_from_qpos`](../../src/locomotion/env.py#L402)
- [`ArgusGo2Env._locomotion_summary_payload`](../../src/locomotion/env.py#L413)
- [`ArgusGo2Env._wrapped_angle`](../../src/locomotion/env.py#L427)
- [`ArgusGo2Env._current_sim_time`](../../src/locomotion/env.py#L430)
- [`ArgusGo2Env._metadata_for_controller`](../../src/locomotion/env.py#L435)
- [`ArgusGo2Env._info`](../../src/locomotion/env.py#L454)

### [src/locomotion/actions.py](../../src/locomotion/actions.py)

Owner: [locomotion-benchmark](catalogue.md#locomotion-benchmark).

- [`available_action_modes`](../../src/locomotion/actions.py#L61)
- [`joint_position_bounds`](../../src/locomotion/actions.py#L66)
- [`build_action_space`](../../src/locomotion/actions.py#L71)
- [`decode_action`](../../src/locomotion/actions.py#L90)
- [`_as_finite_vector`](../../src/locomotion/actions.py#L130)
- [`_as_bounded_vector`](../../src/locomotion/actions.py#L140)
- [`_ensure_decoded_control`](../../src/locomotion/actions.py#L151)
- [`_unknown_mode_error`](../../src/locomotion/actions.py#L156)

### [src/locomotion/observations.py](../../src/locomotion/observations.py)

Owner: [locomotion-benchmark](catalogue.md#locomotion-benchmark).

- [`build_observation_space`](../../src/locomotion/observations.py#L14)
- [`_copy_or_zero`](../../src/locomotion/observations.py#L46)
- [`extract_observation`](../../src/locomotion/observations.py#L57)

### [src/locomotion/scenarios.py](../../src/locomotion/scenarios.py)

Owner: [locomotion-benchmark](catalogue.md#locomotion-benchmark).

- [`ScenarioSpec`](../../src/locomotion/scenarios.py#L13)
- [`ScenarioSample`](../../src/locomotion/scenarios.py#L22)
- [`list_scenarios`](../../src/locomotion/scenarios.py#L62)
- [`build_scenario_xml`](../../src/locomotion/scenarios.py#L67)
- [`sample_scenario`](../../src/locomotion/scenarios.py#L106)
- [`_remove_existing_floor`](../../src/locomotion/scenarios.py#L140)
- [`_upsert_benchmark_floor`](../../src/locomotion/scenarios.py#L146)
- [`_add_slope_marker`](../../src/locomotion/scenarios.py#L160)
- [`_add_rough_heightfield`](../../src/locomotion/scenarios.py#L174)
- [`_ensure_light`](../../src/locomotion/scenarios.py#L206)
- [`_ensure_visual_settings`](../../src/locomotion/scenarios.py#L211)
- [`_load_asset_bytes`](../../src/locomotion/scenarios.py#L226)
- [`_sample_spawn_pose`](../../src/locomotion/scenarios.py#L235)
- [`_sample_command_schedule`](../../src/locomotion/scenarios.py#L244)
- [`_sample_terrain_parameters`](../../src/locomotion/scenarios.py#L258)
- [`_sample_disturbance_schedule`](../../src/locomotion/scenarios.py#L303)

### [src/locomotion/metrics.py](../../src/locomotion/metrics.py)

Owner: [locomotion-benchmark](catalogue.md#locomotion-benchmark).

- [`Go2FootMapping`](../../src/locomotion/metrics.py#L20)
- [`Go2FootMapping.from_mujoco_model`](../../src/locomotion/metrics.py#L26)
- [`LocomotionMetricsConfig`](../../src/locomotion/metrics.py#L61)
- [`LocomotionMetricsConfig.__post_init__`](../../src/locomotion/metrics.py#L76)
- [`LocomotionMetricStep`](../../src/locomotion/metrics.py#L100)
- [`LocomotionEpisodeSummary`](../../src/locomotion/metrics.py#L111)
- [`LocomotionMetricsCollector`](../../src/locomotion/metrics.py#L123)
- [`LocomotionMetricsCollector.__init__`](../../src/locomotion/metrics.py#L126)
- [`LocomotionMetricsCollector.baseline`](../../src/locomotion/metrics.py#L141)
- [`LocomotionMetricsCollector.history_length`](../../src/locomotion/metrics.py#L146)
- [`LocomotionMetricsCollector.reset_episode`](../../src/locomotion/metrics.py#L150)
- [`LocomotionMetricsCollector.capture_baseline`](../../src/locomotion/metrics.py#L163)
- [`LocomotionMetricsCollector.record_step`](../../src/locomotion/metrics.py#L167)
- [`LocomotionMetricsCollector.latest_info_payload`](../../src/locomotion/metrics.py#L237)
- [`LocomotionMetricsCollector.episode_summary`](../../src/locomotion/metrics.py#L254)
- [`LocomotionMetricsCollector._stability_payload`](../../src/locomotion/metrics.py#L271)
- [`LocomotionMetricsCollector._progress_stalled`](../../src/locomotion/metrics.py#L303)
- [`LocomotionMetricsCollector._action_quality_payload`](../../src/locomotion/metrics.py#L315)
- [`LocomotionMetricsCollector._command_tracking_summary`](../../src/locomotion/metrics.py#L351)
- [`LocomotionMetricsCollector._stability_summary`](../../src/locomotion/metrics.py#L367)
- [`LocomotionMetricsCollector._action_quality_summary`](../../src/locomotion/metrics.py#L393)
- [`LocomotionMetricsCollector._contact_terrain_payload`](../../src/locomotion/metrics.py#L434)
- [`LocomotionMetricsCollector._contact_terrain_summary`](../../src/locomotion/metrics.py#L489)
- [`terrain_height_at`](../../src/locomotion/metrics.py#L524)
- [`foot_contact_payload_from_mujoco`](../../src/locomotion/metrics.py#L543)
- [`_heightfield_height_at`](../../src/locomotion/metrics.py#L572)
- [`_command_tracking_payload`](../../src/locomotion/metrics.py#L597)
- [`_vector_dict`](../../src/locomotion/metrics.py#L609)
- [`_as_finite_vector`](../../src/locomotion/metrics.py#L613)
- [`_as_finite_scalar`](../../src/locomotion/metrics.py#L622)
- [`_counts_by_joint`](../../src/locomotion/metrics.py#L629)
- [`_validate_foot_positions`](../../src/locomotion/metrics.py#L633)
- [`_validate_foot_contacts`](../../src/locomotion/metrics.py#L646)
- [`_terrain_heights_by_foot`](../../src/locomotion/metrics.py#L657)
- [`_compact_mapping`](../../src/locomotion/metrics.py#L669)
- [`_compact_value`](../../src/locomotion/metrics.py#L676)
- [`_mean_metric`](../../src/locomotion/metrics.py#L695)
- [`_max_metric`](../../src/locomotion/metrics.py#L699)
- [`_sum_metric`](../../src/locomotion/metrics.py#L703)
- [`_sum_joint_counts`](../../src/locomotion/metrics.py#L707)

### [src/locomotion/evaluation.py](../../src/locomotion/evaluation.py)

Owner: [locomotion-benchmark](catalogue.md#locomotion-benchmark).

- [`EvaluationMatrix`](../../src/locomotion/evaluation.py#L80)
- [`EvaluationRunConfig`](../../src/locomotion/evaluation.py#L91)
- [`EvaluationResult`](../../src/locomotion/evaluation.py#L100)
- [`load_matrix_config`](../../src/locomotion/evaluation.py#L108)
- [`validate_evaluation_matrix`](../../src/locomotion/evaluation.py#L144)
- [`run_evaluation_matrix`](../../src/locomotion/evaluation.py#L219)
- [`aggregate_episode_rows`](../../src/locomotion/evaluation.py#L332)
- [`write_comparison_artifacts`](../../src/locomotion/evaluation.py#L343)
- [`regenerate_comparison`](../../src/locomotion/evaluation.py#L365)
- [`_tuple_of_str`](../../src/locomotion/evaluation.py#L374)
- [`_tuple_of_int`](../../src/locomotion/evaluation.py#L385)
- [`_validate_seed_values`](../../src/locomotion/evaluation.py#L396)
- [`_positive_int`](../../src/locomotion/evaluation.py#L404)
- [`_prepare_run_dir`](../../src/locomotion/evaluation.py#L410)
- [`_base_row`](../../src/locomotion/evaluation.py#L426)
- [`_action_from_command_context`](../../src/locomotion/evaluation.py#L436)
- [`_command_fields`](../../src/locomotion/evaluation.py#L459)
- [`_command_vector`](../../src/locomotion/evaluation.py#L485)
- [`_serializable_sequence`](../../src/locomotion/evaluation.py#L493)
- [`_episode_csv_row`](../../src/locomotion/evaluation.py#L503)
- [`_metric_value`](../../src/locomotion/evaluation.py#L560)
- [`_metric_alias`](../../src/locomotion/evaluation.py#L567)
- [`_contact_metric_mean`](../../src/locomotion/evaluation.py#L574)
- [`_manifest_run_row`](../../src/locomotion/evaluation.py#L582)
- [`_build_manifest`](../../src/locomotion/evaluation.py#L610)
- [`_git_commit_info`](../../src/locomotion/evaluation.py#L644)
- [`_write_artifacts`](../../src/locomotion/evaluation.py#L658)
- [`_write_json`](../../src/locomotion/evaluation.py#L676)
- [`_csv_safe`](../../src/locomotion/evaluation.py#L680)
- [`_read_episode_csv`](../../src/locomotion/evaluation.py#L686)
- [`_coerce_episode_row`](../../src/locomotion/evaluation.py#L691)
- [`_aggregate_groups`](../../src/locomotion/evaluation.py#L701)
- [`_comparison_markdown`](../../src/locomotion/evaluation.py#L728)
- [`_markdown_table`](../../src/locomotion/evaluation.py#L744)
- [`_to_bool`](../../src/locomotion/evaluation.py#L777)
- [`_to_float`](../../src/locomotion/evaluation.py#L785)
- [`_mean`](../../src/locomotion/evaluation.py#L794)
- [`_std`](../../src/locomotion/evaluation.py#L798)
- [`_fmt`](../../src/locomotion/evaluation.py#L805)
- [`_compact_json`](../../src/locomotion/evaluation.py#L809)
- [`_jsonable`](../../src/locomotion/evaluation.py#L813)

## Optional Ultralytics YOLO11 detection

### [src/perception/backends/yolov11_backend.py](../../src/perception/backends/yolov11_backend.py)

Owner: [yolo-detection](catalogue.md#yolo-detection).

- [`YOLOv11Backend`](../../src/perception/backends/yolov11_backend.py#L63)
- [`YOLOv11Backend.__init__`](../../src/perception/backends/yolov11_backend.py#L118)
- [`YOLOv11Backend.available`](../../src/perception/backends/yolov11_backend.py#L154)
- [`YOLOv11Backend._effective_class_filter`](../../src/perception/backends/yolov11_backend.py#L168)
- [`YOLOv11Backend._run_inference`](../../src/perception/backends/yolov11_backend.py#L173)
- [`YOLOv11Backend.process_frame`](../../src/perception/backends/yolov11_backend.py#L208)
- [`YOLOv11Backend.warmup`](../../src/perception/backends/yolov11_backend.py#L214)
- [`YOLOv11Backend.reset`](../../src/perception/backends/yolov11_backend.py#L225)
- [`YOLOv11Backend.get_metrics`](../../src/perception/backends/yolov11_backend.py#L228)
- [`YOLOv11Backend.apply_params`](../../src/perception/backends/yolov11_backend.py#L244)

## Optional RT-DETRv2 r18vd ONNX detection

### [src/perception/backends/rtdetrv2_backend.py](../../src/perception/backends/rtdetrv2_backend.py)

Owner: [rtdetr-detection](catalogue.md#rtdetr-detection).

- [`_letterbox_320`](../../src/perception/backends/rtdetrv2_backend.py#L71)
- [`_decode_boxes`](../../src/perception/backends/rtdetrv2_backend.py#L95)
- [`RTDETRv2Backend`](../../src/perception/backends/rtdetrv2_backend.py#L143)
- [`RTDETRv2Backend.__init__`](../../src/perception/backends/rtdetrv2_backend.py#L170)
- [`RTDETRv2Backend.available`](../../src/perception/backends/rtdetrv2_backend.py#L200)
- [`RTDETRv2Backend.warmup`](../../src/perception/backends/rtdetrv2_backend.py#L209)
- [`RTDETRv2Backend.process_frame`](../../src/perception/backends/rtdetrv2_backend.py#L219)
- [`RTDETRv2Backend.reset`](../../src/perception/backends/rtdetrv2_backend.py#L239)
- [`RTDETRv2Backend.get_metrics`](../../src/perception/backends/rtdetrv2_backend.py#L243)
- [`RTDETRv2Backend.apply_params`](../../src/perception/backends/rtdetrv2_backend.py#L257)

## Optional Meta Boxer / OWLv2 / DINOv3 3D lifting

### [src/perception/backends/boxer_backend.py](../../src/perception/backends/boxer_backend.py)

Owner: [boxer-detection](catalogue.md#boxer-detection).

- [`BoxeRBackend`](../../src/perception/backends/boxer_backend.py#L94)
- [`BoxeRBackend.__init__`](../../src/perception/backends/boxer_backend.py#L113)
- [`BoxeRBackend.available`](../../src/perception/backends/boxer_backend.py#L121)
- [`BoxeRBackend._ensure_bridge`](../../src/perception/backends/boxer_backend.py#L133)
- [`BoxeRBackend.warmup`](../../src/perception/backends/boxer_backend.py#L164)
- [`BoxeRBackend.process_frame`](../../src/perception/backends/boxer_backend.py#L175)
- [`BoxeRBackend.reset`](../../src/perception/backends/boxer_backend.py#L259)
- [`BoxeRBackend.shutdown`](../../src/perception/backends/boxer_backend.py#L262)
- [`BoxeRBackend.get_metrics`](../../src/perception/backends/boxer_backend.py#L272)
- [`BoxeRBackend.apply_params`](../../src/perception/backends/boxer_backend.py#L286)

### [scripts/boxer_worker.py](../../scripts/boxer_worker.py)

Owner: [boxer-detection](catalogue.md#boxer-detection).

- [`_resolve_ckpts_dir`](../../scripts/boxer_worker.py#L62)
- [`_load_pipeline`](../../scripts/boxer_worker.py#L72)
- [`_source_bbox`](../../scripts/boxer_worker.py#L104)
- [`_BoxerPipeline`](../../scripts/boxer_worker.py#L111)
- [`_BoxerPipeline.__init__`](../../scripts/boxer_worker.py#L112)
- [`_BoxerPipeline.__call__`](../../scripts/boxer_worker.py#L115)
- [`_run_inference`](../../scripts/boxer_worker.py#L165)
- [`main`](../../scripts/boxer_worker.py#L210)

### [scripts/setup_boxer_subprocess.py](../../scripts/setup_boxer_subprocess.py)

Owner: [boxer-detection](catalogue.md#boxer-detection).

- [`main`](../../scripts/setup_boxer_subprocess.py#L22)

### [scripts/setup_boxer_subprocess.sh](../../scripts/setup_boxer_subprocess.sh)

Owner: [boxer-detection](catalogue.md#boxer-detection).


## Model download, snapshot and export provenance

### [scripts/download_models.py](../../scripts/download_models.py)

Owner: [model-artifacts](catalogue.md#model-artifacts).

- [`sha256_of`](../../scripts/download_models.py#L44)
- [`verify_or_record`](../../scripts/download_models.py#L53)
- [`download_rtdetrv2`](../../scripts/download_models.py#L72)
- [`download_boxer`](../../scripts/download_models.py#L177)
- [`main`](../../scripts/download_models.py#L193)

### [scripts/download_orbslam3_vocab.sh](../../scripts/download_orbslam3_vocab.sh)

Owner: [model-artifacts](catalogue.md#model-artifacts).


## Median depth center lift and fixed-size display boxes

### [src/perception/lifters/median_depth.py](../../src/perception/lifters/median_depth.py)

Owner: [median-lifting](catalogue.md#median-lifting).

- [`project_center_median_depth`](../../src/perception/lifters/median_depth.py#L42)
- [`MedianDepthLifter`](../../src/perception/lifters/median_depth.py#L97)
- [`MedianDepthLifter.__init__`](../../src/perception/lifters/median_depth.py#L148)
- [`MedianDepthLifter.available`](../../src/perception/lifters/median_depth.py#L162)
- [`MedianDepthLifter.lift`](../../src/perception/lifters/median_depth.py#L166)
- [`MedianDepthLifter.reset`](../../src/perception/lifters/median_depth.py#L241)
- [`MedianDepthLifter.get_metrics`](../../src/perception/lifters/median_depth.py#L246)
- [`MedianDepthLifter.apply_params`](../../src/perception/lifters/median_depth.py#L253)

## MAD-filtered depth, DBSCAN and PCA oriented boxes

### [src/perception/lifters/point_cluster.py](../../src/perception/lifters/point_cluster.py)

Owner: [cluster-lifting](catalogue.md#cluster-lifting).

- [`PointClusterLifter`](../../src/perception/lifters/point_cluster.py#L47)
- [`PointClusterLifter.__init__`](../../src/perception/lifters/point_cluster.py#L102)
- [`PointClusterLifter.available`](../../src/perception/lifters/point_cluster.py#L122)
- [`PointClusterLifter.lift`](../../src/perception/lifters/point_cluster.py#L130)
- [`PointClusterLifter._fit_one`](../../src/perception/lifters/point_cluster.py#L165)
- [`PointClusterLifter._fallback_single`](../../src/perception/lifters/point_cluster.py#L260)
- [`PointClusterLifter.reset`](../../src/perception/lifters/point_cluster.py#L276)
- [`PointClusterLifter.get_metrics`](../../src/perception/lifters/point_cluster.py#L282)
- [`PointClusterLifter.apply_params`](../../src/perception/lifters/point_cluster.py#L289)

## Class-gated 3D assignment tracker (ByteTrack name)

### [src/tracking/trackers/bytetrack.py](../../src/tracking/trackers/bytetrack.py)

Owner: [object-tracking](catalogue.md#object-tracking).

- [`ByteTrackTracker`](../../src/tracking/trackers/bytetrack.py#L28)
- [`ByteTrackTracker.available`](../../src/tracking/trackers/bytetrack.py#L61)
- [`ByteTrackTracker.__init__`](../../src/tracking/trackers/bytetrack.py#L65)
- [`ByteTrackTracker.track`](../../src/tracking/trackers/bytetrack.py#L78)
- [`ByteTrackTracker._age_and_prune_tracks`](../../src/tracking/trackers/bytetrack.py#L181)
- [`ByteTrackTracker.reset`](../../src/tracking/trackers/bytetrack.py#L195)

### [src/tracking/trackers/none.py](../../src/tracking/trackers/none.py)

Owner: [object-tracking](catalogue.md#object-tracking).

- [`NoneTracker`](../../src/tracking/trackers/none.py#L26)
- [`NoneTracker.available`](../../src/tracking/trackers/none.py#L37)
- [`NoneTracker.__init__`](../../src/tracking/trackers/none.py#L41)
- [`NoneTracker.track`](../../src/tracking/trackers/none.py#L44)
- [`NoneTracker.reset`](../../src/tracking/trackers/none.py#L52)

## Greedy cross-view detection grouping and TTL semantic object map

### [src/perception/fusion.py](../../src/perception/fusion.py)

Owner: [semantic-fusion](catalogue.md#semantic-fusion).

- [`DetectionFusionManager`](../../src/perception/fusion.py#L27)
- [`DetectionFusionManager.__init__`](../../src/perception/fusion.py#L30)
- [`DetectionFusionManager.fuse`](../../src/perception/fusion.py#L34)
- [`DetectionFusionManager.reset`](../../src/perception/fusion.py#L125)

### [src/perception/semantic_map.py](../../src/perception/semantic_map.py)

Owner: [semantic-fusion](catalogue.md#semantic-fusion).

- [`SemanticObject`](../../src/perception/semantic_map.py#L23)
- [`SemanticObject.to_wire`](../../src/perception/semantic_map.py#L31)
- [`SemanticMap`](../../src/perception/semantic_map.py#L41)
- [`SemanticMap.__init__`](../../src/perception/semantic_map.py#L44)
- [`SemanticMap.update`](../../src/perception/semantic_map.py#L48)
- [`SemanticMap.get_delta`](../../src/perception/semantic_map.py#L65)
- [`SemanticMap.reset`](../../src/perception/semantic_map.py#L82)

## Optional Moondream scene description

### [src/perception/scene_describer.py](../../src/perception/scene_describer.py)

Owner: [vlm-description](catalogue.md#vlm-description).

- [`SceneDescription`](../../src/perception/scene_describer.py#L37)
- [`SceneDescriber`](../../src/perception/scene_describer.py#L45)
- [`SceneDescriber.__init__`](../../src/perception/scene_describer.py#L59)
- [`SceneDescriber.start`](../../src/perception/scene_describer.py#L77)
- [`SceneDescriber.stop`](../../src/perception/scene_describer.py#L103)
- [`SceneDescriber.submit_frame`](../../src/perception/scene_describer.py#L108)
- [`SceneDescriber.get_description`](../../src/perception/scene_describer.py#L113)
- [`SceneDescriber.get_all_descriptions`](../../src/perception/scene_describer.py#L117)
- [`SceneDescriber._run_loop`](../../src/perception/scene_describer.py#L121)
- [`SceneDescriber._describe`](../../src/perception/scene_describer.py#L144)
- [`SceneDescriber._extract_objects`](../../src/perception/scene_describer.py#L161)

## Evidence-bearing claim graph and world-query prototype

### [src/representation/models.py](../../src/representation/models.py)

Owner: [belief-graph](catalogue.md#belief-graph).

- [`EntityType`](../../src/representation/models.py#L9)
- [`RelationType`](../../src/representation/models.py#L25)
- [`ClaimStatus`](../../src/representation/models.py#L39)
- [`Source`](../../src/representation/models.py#L48)
- [`Source.to_dict`](../../src/representation/models.py#L52)
- [`Evidence`](../../src/representation/models.py#L57)
- [`Evidence.to_dict`](../../src/representation/models.py#L61)
- [`Entity`](../../src/representation/models.py#L66)
- [`Entity.__post_init__`](../../src/representation/models.py#L72)
- [`Entity.to_dict`](../../src/representation/models.py#L75)
- [`Claim`](../../src/representation/models.py#L86)
- [`Claim.__post_init__`](../../src/representation/models.py#L101)
- [`Claim.is_stale_at`](../../src/representation/models.py#L107)
- [`Claim.to_dict`](../../src/representation/models.py#L110)
- [`Commitment`](../../src/representation/models.py#L129)
- [`Commitment.overlaps`](../../src/representation/models.py#L138)
- [`Commitment.to_dict`](../../src/representation/models.py#L143)

### [src/representation/graph.py](../../src/representation/graph.py)

Owner: [belief-graph](catalogue.md#belief-graph).

- [`BeliefGraph`](../../src/representation/graph.py#L8)
- [`BeliefGraph.__init__`](../../src/representation/graph.py#L9)
- [`BeliefGraph.next_claim_id`](../../src/representation/graph.py#L16)
- [`BeliefGraph.next_commitment_id`](../../src/representation/graph.py#L20)
- [`BeliefGraph.add_entity`](../../src/representation/graph.py#L24)
- [`BeliefGraph.get_entity`](../../src/representation/graph.py#L28)
- [`BeliefGraph.entities`](../../src/representation/graph.py#L31)
- [`BeliefGraph.entities_by_type`](../../src/representation/graph.py#L34)
- [`BeliefGraph.add_claim`](../../src/representation/graph.py#L37)
- [`BeliefGraph.get_claim`](../../src/representation/graph.py#L43)
- [`BeliefGraph.claims`](../../src/representation/graph.py#L46)
- [`BeliefGraph.active_claims`](../../src/representation/graph.py#L49)
- [`BeliefGraph.claims_for_subject`](../../src/representation/graph.py#L52)
- [`BeliefGraph.claims_by_predicate`](../../src/representation/graph.py#L55)
- [`BeliefGraph.set_claim_status`](../../src/representation/graph.py#L58)
- [`BeliefGraph.refresh_stale`](../../src/representation/graph.py#L63)
- [`BeliefGraph.add_commitment`](../../src/representation/graph.py#L74)
- [`BeliefGraph.commitments`](../../src/representation/graph.py#L78)
- [`BeliefGraph.get_commitment`](../../src/representation/graph.py#L81)
- [`BeliefGraph._resolve_new_claim`](../../src/representation/graph.py#L84)
- [`BeliefGraph._sync_live_conflicts`](../../src/representation/graph.py#L108)

### [src/representation/ingestion.py](../../src/representation/ingestion.py)

Owner: [belief-graph](catalogue.md#belief-graph).

- [`ObservationFact`](../../src/representation/ingestion.py#L12)
- [`ObservationBatch`](../../src/representation/ingestion.py#L29)
- [`ObservationBatch.__post_init__`](../../src/representation/ingestion.py#L34)
- [`ObservationIngestor`](../../src/representation/ingestion.py#L38)
- [`ObservationIngestor.__init__`](../../src/representation/ingestion.py#L39)
- [`ObservationIngestor.ingest`](../../src/representation/ingestion.py#L42)
- [`ObservationIngestor._ensure_entity`](../../src/representation/ingestion.py#L66)

### [src/representation/query_api.py](../../src/representation/query_api.py)

Owner: [belief-graph](catalogue.md#belief-graph).

- [`WorldQueryAPI`](../../src/representation/query_api.py#L10)
- [`WorldQueryAPI.__init__`](../../src/representation/query_api.py#L11)
- [`WorldQueryAPI.find_objects`](../../src/representation/query_api.py#L14)
- [`WorldQueryAPI.find_hazards`](../../src/representation/query_api.py#L40)
- [`WorldQueryAPI.summarize_region`](../../src/representation/query_api.py#L62)
- [`WorldQueryAPI.retrieve_evidence`](../../src/representation/query_api.py#L85)
- [`WorldQueryAPI.get_confidence`](../../src/representation/query_api.py#L89)
- [`WorldQueryAPI.check_staleness`](../../src/representation/query_api.py#L103)
- [`WorldQueryAPI.compare_claims`](../../src/representation/query_api.py#L125)
- [`WorldQueryAPI.get_frontiers`](../../src/representation/query_api.py#L132)
- [`WorldQueryAPI.query_traversability`](../../src/representation/query_api.py#L162)
- [`WorldQueryAPI.plan_route`](../../src/representation/query_api.py#L179)
- [`WorldQueryAPI.explain_blockage`](../../src/representation/query_api.py#L199)
- [`WorldQueryAPI.request_confirmation`](../../src/representation/query_api.py#L215)
- [`WorldQueryAPI._blocking_claims`](../../src/representation/query_api.py#L227)
- [`WorldQueryAPI.allocate_task`](../../src/representation/query_api.py#L236)
- [`WorldQueryAPI.reserve_resource`](../../src/representation/query_api.py#L278)
- [`WorldQueryAPI.list_commitments`](../../src/representation/query_api.py#L297)
- [`WorldQueryAPI.detect_conflicts`](../../src/representation/query_api.py#L312)
- [`WorldQueryAPI._conflicting_commitments`](../../src/representation/query_api.py#L324)
- [`WorldQueryAPI._entity_claim_view`](../../src/representation/query_api.py#L342)
- [`WorldQueryAPI._require_claim`](../../src/representation/query_api.py#L354)

## Authored exploration skills, weighted selection and promotion thresholds

### [src/exploration/skills/types.py](../../src/exploration/skills/types.py)

Owner: [skill-selection](catalogue.md#skill-selection).

- [`_require_non_negative_int`](../../src/exploration/skills/types.py#L10)
- [`_require_real_in_range`](../../src/exploration/skills/types.py#L18)
- [`_require_skill_termination`](../../src/exploration/skills/types.py#L29)
- [`_require_skill_target`](../../src/exploration/skills/types.py#L35)
- [`SkillTermination`](../../src/exploration/skills/types.py#L55)
- [`SkillAuthority`](../../src/exploration/skills/types.py#L77)
- [`SkillParameterProfile`](../../src/exploration/skills/types.py#L90)
- [`SkillParameterProfile.__post_init__`](../../src/exploration/skills/types.py#L94)
- [`SkillParameterProfile.to_dict`](../../src/exploration/skills/types.py#L97)
- [`GateResult`](../../src/exploration/skills/types.py#L102)
- [`GateResult.to_dict`](../../src/exploration/skills/types.py#L107)
- [`SkillState`](../../src/exploration/skills/types.py#L116)
- [`SkillState.__post_init__`](../../src/exploration/skills/types.py#L137)
- [`SkillState.to_dict`](../../src/exploration/skills/types.py#L147)
- [`SkillProposal`](../../src/exploration/skills/types.py#L155)
- [`SkillProposal.__post_init__`](../../src/exploration/skills/types.py#L170)
- [`SkillProposal.to_dict`](../../src/exploration/skills/types.py#L178)
- [`SkillDecision`](../../src/exploration/skills/types.py#L197)
- [`SkillDecision.__post_init__`](../../src/exploration/skills/types.py#L206)
- [`SkillDecision.baseline`](../../src/exploration/skills/types.py#L212)
- [`SkillDecision.uses_baseline`](../../src/exploration/skills/types.py#L224)
- [`SkillDecision.to_dict`](../../src/exploration/skills/types.py#L227)
- [`SkillOutcomeVector`](../../src/exploration/skills/types.py#L240)
- [`SkillOutcomeVector.__post_init__`](../../src/exploration/skills/types.py#L254)
- [`SkillOutcomeVector.to_dict`](../../src/exploration/skills/types.py#L259)
- [`SkillOutcomeVector.balanced_score`](../../src/exploration/skills/types.py#L275)

### [src/exploration/skills/state.py](../../src/exploration/skills/state.py)

Owner: [skill-selection](catalogue.md#skill-selection).

- [`_StateSummary`](../../src/exploration/skills/state.py#L13)
- [`SkillStateEncoder`](../../src/exploration/skills/state.py#L19)
- [`SkillStateEncoder.__init__`](../../src/exploration/skills/state.py#L20)
- [`SkillStateEncoder.encode`](../../src/exploration/skills/state.py#L32)
- [`SkillStateEncoder._summarize_frontiers`](../../src/exploration/skills/state.py#L76)
- [`SkillStateEncoder._xy_coords`](../../src/exploration/skills/state.py#L97)

### [src/exploration/skills/registry.py](../../src/exploration/skills/registry.py)

Owner: [skill-selection](catalogue.md#skill-selection).

- [`SkillContract`](../../src/exploration/skills/registry.py#L14)
- [`SkillContract.__post_init__`](../../src/exploration/skills/registry.py#L28)
- [`SkillRegistry`](../../src/exploration/skills/registry.py#L65)
- [`SkillRegistry.__init__`](../../src/exploration/skills/registry.py#L68)
- [`SkillRegistry.register`](../../src/exploration/skills/registry.py#L74)
- [`SkillRegistry.get`](../../src/exploration/skills/registry.py#L79)
- [`SkillRegistry.all`](../../src/exploration/skills/registry.py#L82)
- [`SkillRegistry.proposals_for`](../../src/exploration/skills/registry.py#L85)

### [src/exploration/skills/library.py](../../src/exploration/skills/library.py)

Owner: [skill-selection](catalogue.md#skill-selection).

- [`_proposal`](../../src/exploration/skills/library.py#L11)
- [`_frontier_precondition`](../../src/exploration/skills/library.py#L42)
- [`_stuck_precondition`](../../src/exploration/skills/library.py#L51)
- [`_team_precondition`](../../src/exploration/skills/library.py#L57)
- [`_loop_closure_precondition`](../../src/exploration/skills/library.py#L66)
- [`_frontier_pursuit`](../../src/exploration/skills/library.py#L79)
- [`_coverage_sweep`](../../src/exploration/skills/library.py#L97)
- [`_replan`](../../src/exploration/skills/library.py#L115)
- [`_stuck_recovery`](../../src/exploration/skills/library.py#L133)
- [`_viewpoint_shift`](../../src/exploration/skills/library.py#L151)
- [`_robot_deconflict`](../../src/exploration/skills/library.py#L169)
- [`_relay_or_rendezvous`](../../src/exploration/skills/library.py#L187)
- [`_loop_closure_probe`](../../src/exploration/skills/library.py#L205)
- [`create_default_skill_registry`](../../src/exploration/skills/library.py#L223)

### [src/exploration/skills/selector.py](../../src/exploration/skills/selector.py)

Owner: [skill-selection](catalogue.md#skill-selection).

- [`_require_finite_real`](../../src/exploration/skills/selector.py#L11)
- [`_require_finite_real_in_range`](../../src/exploration/skills/selector.py#L18)
- [`_require_non_negative_int`](../../src/exploration/skills/selector.py#L25)
- [`_require_positive_int`](../../src/exploration/skills/selector.py#L32)
- [`SkillSelectorConfig`](../../src/exploration/skills/selector.py#L40)
- [`SkillSelectorConfig.__post_init__`](../../src/exploration/skills/selector.py#L52)
- [`GatedSkillSelector`](../../src/exploration/skills/selector.py#L68)
- [`GatedSkillSelector.__init__`](../../src/exploration/skills/selector.py#L69)
- [`GatedSkillSelector.record_termination`](../../src/exploration/skills/selector.py#L76)
- [`GatedSkillSelector.select`](../../src/exploration/skills/selector.py#L88)
- [`GatedSkillSelector._baseline_decision`](../../src/exploration/skills/selector.py#L141)
- [`GatedSkillSelector._score`](../../src/exploration/skills/selector.py#L152)
- [`GatedSkillSelector._should_enforce_dwell`](../../src/exploration/skills/selector.py#L165)
- [`GatedSkillSelector._is_safety_proposal`](../../src/exploration/skills/selector.py#L174)
- [`GatedSkillSelector._advance_dwell`](../../src/exploration/skills/selector.py#L180)
- [`GatedSkillSelector._update_selection`](../../src/exploration/skills/selector.py#L184)

### [src/exploration/skills/executor.py](../../src/exploration/skills/executor.py)

Owner: [skill-selection](catalogue.md#skill-selection).

- [`SkillExecutionResult`](../../src/exploration/skills/executor.py#L22)
- [`SkillExecutor`](../../src/exploration/skills/executor.py#L29)
- [`SkillExecutor.apply`](../../src/exploration/skills/executor.py#L30)

### [src/exploration/skills/recorder.py](../../src/exploration/skills/recorder.py)

Owner: [skill-selection](catalogue.md#skill-selection).

- [`SkillTraceRecord`](../../src/exploration/skills/recorder.py#L12)
- [`SkillTraceRecord.to_dict`](../../src/exploration/skills/recorder.py#L25)
- [`SkillOutcomeRecorder`](../../src/exploration/skills/recorder.py#L41)
- [`SkillOutcomeRecorder.__init__`](../../src/exploration/skills/recorder.py#L42)
- [`SkillOutcomeRecorder.records`](../../src/exploration/skills/recorder.py#L49)
- [`SkillOutcomeRecorder.record_decision`](../../src/exploration/skills/recorder.py#L52)
- [`SkillOutcomeRecorder.record_outcome`](../../src/exploration/skills/recorder.py#L79)
- [`SkillOutcomeRecorder.to_jsonl`](../../src/exploration/skills/recorder.py#L98)

### [src/exploration/skills/promotion.py](../../src/exploration/skills/promotion.py)

Owner: [skill-selection](catalogue.md#skill-selection).

- [`PromotionMetricSummary`](../../src/exploration/skills/promotion.py#L9)
- [`PromotionGateConfig`](../../src/exploration/skills/promotion.py#L20)
- [`PromotionGateConfig.__post_init__`](../../src/exploration/skills/promotion.py#L29)
- [`PromotionReport`](../../src/exploration/skills/promotion.py#L43)
- [`_as_finite_real`](../../src/exploration/skills/promotion.py#L50)
- [`evaluate_promotion`](../../src/exploration/skills/promotion.py#L59)

## Fixed floor eligibility reference and depth-supported coverage scoring

### [src/metrics/exploration_reference.py](../../src/metrics/exploration_reference.py)

Owner: [coverage-reference](catalogue.md#coverage-reference).

- [`_finite`](../../src/metrics/exploration_reference.py#L28)
- [`ReferenceConfig`](../../src/metrics/exploration_reference.py#L35)
- [`ReferenceConfig.__post_init__`](../../src/metrics/exploration_reference.py#L45)
- [`ReferenceConfig.shape`](../../src/metrics/exploration_reference.py#L71)
- [`_Geom`](../../src/metrics/exploration_reference.py#L85)
- [`SpawnCheck`](../../src/metrics/exploration_reference.py#L94)
- [`ReferenceGrid`](../../src/metrics/exploration_reference.py#L102)
- [`ReferenceGrid.metadata`](../../src/metrics/exploration_reference.py#L111)
- [`ReferenceGrid.check_spawn`](../../src/metrics/exploration_reference.py#L134)
- [`ReferenceGrid.write_diagnostics`](../../src/metrics/exploration_reference.py#L150)
- [`build_reference_grid`](../../src/metrics/exploration_reference.py#L163)
- [`_cell`](../../src/metrics/exploration_reference.py#L258)
- [`_connected_to_cell`](../../src/metrics/exploration_reference.py#L265)
- [`_clear`](../../src/metrics/exploration_reference.py#L275)
- [`_hash_json`](../../src/metrics/exploration_reference.py#L315)
- [`_overlay`](../../src/metrics/exploration_reference.py#L320)

### [src/metrics/exploration_coverage.py](../../src/metrics/exploration_coverage.py)

Owner: [coverage-reference](catalogue.md#coverage-reference).

- [`_number`](../../src/metrics/exploration_coverage.py#L26)
- [`_readonly`](../../src/metrics/exploration_coverage.py#L32)
- [`CameraCalibration`](../../src/metrics/exploration_coverage.py#L38)
- [`CameraCalibration.__post_init__`](../../src/metrics/exploration_coverage.py#L47)
- [`DepthObservation`](../../src/metrics/exploration_coverage.py#L60)
- [`DepthObservation.__post_init__`](../../src/metrics/exploration_coverage.py#L66)
- [`DepthObservation.from_frame`](../../src/metrics/exploration_coverage.py#L85)
- [`CoverageConfig`](../../src/metrics/exploration_coverage.py#L94)
- [`CoverageConfig.__post_init__`](../../src/metrics/exploration_coverage.py#L102)
- [`_floor_points`](../../src/metrics/exploration_coverage.py#L113)
- [`_visible`](../../src/metrics/exploration_coverage.py#L121)
- [`visible_reference_cells`](../../src/metrics/exploration_coverage.py#L157)
- [`CoverageCollector`](../../src/metrics/exploration_coverage.py#L165)
- [`CoverageCollector.__init__`](../../src/metrics/exploration_coverage.py#L173)
- [`CoverageCollector._time`](../../src/metrics/exploration_coverage.py#L192)
- [`CoverageCollector.observe_batch`](../../src/metrics/exploration_coverage.py#L202)
- [`CoverageCollector.advance`](../../src/metrics/exploration_coverage.py#L220)
- [`CoverageCollector.stop_robot`](../../src/metrics/exploration_coverage.py#L223)
- [`CoverageCollector.snapshot`](../../src/metrics/exploration_coverage.py#L230)
- [`CoverageCollector.finalize`](../../src/metrics/exploration_coverage.py#L245)
- [`CoverageCollector.first_observation_times`](../../src/metrics/exploration_coverage.py#L269)
- [`CoverageCollector.write_observations`](../../src/metrics/exploration_coverage.py#L275)

## Legacy frontier-exhaustion and bounding-box diagnostics

### [src/exploration/coverage_tracker.py](../../src/exploration/coverage_tracker.py)

Owner: [legacy-coverage](catalogue.md#legacy-coverage).

- [`ExplorationResult`](../../src/exploration/coverage_tracker.py#L21)
- [`CoverageTracker`](../../src/exploration/coverage_tracker.py#L41)
- [`CoverageTracker.__init__`](../../src/exploration/coverage_tracker.py#L52)
- [`CoverageTracker.update`](../../src/exploration/coverage_tracker.py#L60)
- [`CoverageTracker.log`](../../src/exploration/coverage_tracker.py#L102)
- [`CoverageTracker.result`](../../src/exploration/coverage_tracker.py#L126)

## Contacts, falls, travel, planning and recovery measurements

### [src/metrics/contact_metrics.py](../../src/metrics/contact_metrics.py)

Owner: [reliability-metrics](catalogue.md#reliability-metrics).

- [`_reaches`](../../src/metrics/contact_metrics.py#L23)
- [`ContactSeverityPolicy`](../../src/metrics/contact_metrics.py#L29)
- [`ContactSeverityPolicy.__post_init__`](../../src/metrics/contact_metrics.py#L40)
- [`ContactSeverityPolicy.classify`](../../src/metrics/contact_metrics.py#L48)
- [`ContactCatalog`](../../src/metrics/contact_metrics.py#L64)
- [`ContactCatalog.__init__`](../../src/metrics/contact_metrics.py#L67)
- [`ContactCatalog.kind`](../../src/metrics/contact_metrics.py#L83)
- [`ContactSample`](../../src/metrics/contact_metrics.py#L95)
- [`ContactSample.__post_init__`](../../src/metrics/contact_metrics.py#L106)
- [`PhysicsContactCollector`](../../src/metrics/contact_metrics.py#L120)
- [`PhysicsContactCollector.__init__`](../../src/metrics/contact_metrics.py#L128)
- [`PhysicsContactCollector.validate_integrator`](../../src/metrics/contact_metrics.py#L141)
- [`PhysicsContactCollector.observe_step`](../../src/metrics/contact_metrics.py#L148)
- [`PhysicsContactCollector.record_step`](../../src/metrics/contact_metrics.py#L162)
- [`PhysicsContactCollector.finish`](../../src/metrics/contact_metrics.py#L216)
- [`PhysicsContactCollector.samples`](../../src/metrics/contact_metrics.py#L219)
- [`PhysicsContactCollector.summary`](../../src/metrics/contact_metrics.py#L222)

### [src/metrics/exploration_metrics.py](../../src/metrics/exploration_metrics.py)

Owner: [reliability-metrics](catalogue.md#reliability-metrics).

- [`RobotMetricState`](../../src/metrics/exploration_metrics.py#L21)
- [`RobotMetricState.__post_init__`](../../src/metrics/exploration_metrics.py#L27)
- [`ContactPair`](../../src/metrics/exploration_metrics.py#L38)
- [`ContactPair.__post_init__`](../../src/metrics/exploration_metrics.py#L43)
- [`ContactClassifier`](../../src/metrics/exploration_metrics.py#L56)
- [`ContactClassifier.__init__`](../../src/metrics/exploration_metrics.py#L63)
- [`ContactClassifier.pairs`](../../src/metrics/exploration_metrics.py#L88)
- [`ReliabilityCollector`](../../src/metrics/exploration_metrics.py#L107)
- [`ReliabilityCollector.__init__`](../../src/metrics/exploration_metrics.py#L108)
- [`ReliabilityCollector._event`](../../src/metrics/exploration_metrics.py#L130)
- [`ReliabilityCollector.update`](../../src/metrics/exploration_metrics.py#L133)
- [`ReliabilityCollector._current_event`](../../src/metrics/exploration_metrics.py#L173)
- [`ReliabilityCollector.record_planning_attempt`](../../src/metrics/exploration_metrics.py#L177)
- [`ReliabilityCollector.record_allocator_latency`](../../src/metrics/exploration_metrics.py#L192)
- [`ReliabilityCollector.events`](../../src/metrics/exploration_metrics.py#L199)
- [`ReliabilityCollector.summary`](../../src/metrics/exploration_metrics.py#L202)

## Trajectory truth collection, APE/ATE and RPE

### [src/metrics/ground_truth.py](../../src/metrics/ground_truth.py)

Owner: [trajectory-metrics](catalogue.md#trajectory-metrics).

- [`GroundTruthCollector`](../../src/metrics/ground_truth.py#L12)
- [`GroundTruthCollector.__init__`](../../src/metrics/ground_truth.py#L22)
- [`GroundTruthCollector.record`](../../src/metrics/ground_truth.py#L26)
- [`GroundTruthCollector.poses`](../../src/metrics/ground_truth.py#L32)
- [`GroundTruthCollector.timestamps`](../../src/metrics/ground_truth.py#L37)
- [`GroundTruthCollector.__len__`](../../src/metrics/ground_truth.py#L41)

### [src/metrics/drift_metrics.py](../../src/metrics/drift_metrics.py)

Owner: [trajectory-metrics](catalogue.md#trajectory-metrics).

- [`compute_drift_metrics`](../../src/metrics/drift_metrics.py#L13)

### [src/metrics/metrics_tracker.py](../../src/metrics/metrics_tracker.py)

Owner: [trajectory-metrics](catalogue.md#trajectory-metrics).

- [`MetricsTracker`](../../src/metrics/metrics_tracker.py#L12)
- [`MetricsTracker.__init__`](../../src/metrics/metrics_tracker.py#L19)
- [`MetricsTracker._ensure_robot`](../../src/metrics/metrics_tracker.py#L25)
- [`MetricsTracker.record_frame`](../../src/metrics/metrics_tracker.py#L37)
- [`MetricsTracker.record_drift`](../../src/metrics/metrics_tracker.py#L58)
- [`MetricsTracker.get_robot_metrics`](../../src/metrics/metrics_tracker.py#L84)
- [`MetricsTracker.get_histories`](../../src/metrics/metrics_tracker.py#L112)
- [`MetricsTracker.capture_baseline`](../../src/metrics/metrics_tracker.py#L129)
- [`MetricsTracker.baseline`](../../src/metrics/metrics_tracker.py#L143)
- [`MetricsTracker.get_stats_payload`](../../src/metrics/metrics_tracker.py#L147)
- [`MetricsTracker.reset`](../../src/metrics/metrics_tracker.py#L161)

## Detection instance matching, jitter, recall and exports

### [src/metrics/mujoco_gt.py](../../src/metrics/mujoco_gt.py)

Owner: [detection-metrics](catalogue.md#detection-metrics).

- [`MuJoCoGTExtractor`](../../src/metrics/mujoco_gt.py#L46)
- [`MuJoCoGTExtractor.__init__`](../../src/metrics/mujoco_gt.py#L54)
- [`MuJoCoGTExtractor.gt_positions`](../../src/metrics/mujoco_gt.py#L104)
- [`MuJoCoGTExtractor.expected_count`](../../src/metrics/mujoco_gt.py#L118)
- [`MuJoCoGTExtractor.all_classes`](../../src/metrics/mujoco_gt.py#L125)
- [`MuJoCoGTExtractor.match_detection`](../../src/metrics/mujoco_gt.py#L129)

### [src/metrics/detection_metrics_tracker.py](../../src/metrics/detection_metrics_tracker.py)

Owner: [detection-metrics](catalogue.md#detection-metrics).

- [`DetectionMetricsTracker`](../../src/metrics/detection_metrics_tracker.py#L32)
- [`DetectionMetricsTracker.__init__`](../../src/metrics/detection_metrics_tracker.py#L47)
- [`DetectionMetricsTracker._ensure_robot`](../../src/metrics/detection_metrics_tracker.py#L56)
- [`DetectionMetricsTracker._ensure_gt`](../../src/metrics/detection_metrics_tracker.py#L83)
- [`DetectionMetricsTracker.record_frame`](../../src/metrics/detection_metrics_tracker.py#L96)
- [`DetectionMetricsTracker.record_gt_match`](../../src/metrics/detection_metrics_tracker.py#L188)
- [`DetectionMetricsTracker.get_stats_payload`](../../src/metrics/detection_metrics_tracker.py#L214)
- [`DetectionMetricsTracker.reset`](../../src/metrics/detection_metrics_tracker.py#L273)
- [`DetectionMetricsTracker.reset_gt`](../../src/metrics/detection_metrics_tracker.py#L283)

### [src/metrics/detection_export.py](../../src/metrics/detection_export.py)

Owner: [detection-metrics](catalogue.md#detection-metrics).

- [`DetectionExportWriter`](../../src/metrics/detection_export.py#L36)
- [`DetectionExportWriter.__init__`](../../src/metrics/detection_export.py#L67)
- [`DetectionExportWriter._open_for_session`](../../src/metrics/detection_export.py#L80)
- [`DetectionExportWriter.session_id`](../../src/metrics/detection_export.py#L98)
- [`DetectionExportWriter.file_path`](../../src/metrics/detection_export.py#L102)
- [`DetectionExportWriter.append`](../../src/metrics/detection_export.py#L109)
- [`DetectionExportWriter.rotate`](../../src/metrics/detection_export.py#L135)
- [`DetectionExportWriter.close`](../../src/metrics/detection_export.py#L147)

## Optional screened-Poisson display mesh reconstruction

### [src/metrics/mesh_reconstruction.py](../../src/metrics/mesh_reconstruction.py)

Owner: [mesh](catalogue.md#mesh).

- [`reconstruct_mesh_available`](../../src/metrics/mesh_reconstruction.py#L19)
- [`reconstruct_mesh`](../../src/metrics/mesh_reconstruction.py#L24)

## Exploration scenarios, single-episode harness and video verification

### [src/exploration/evaluation/scenarios.py](../../src/exploration/evaluation/scenarios.py)

Owner: [exploration-evaluation](catalogue.md#exploration-evaluation).

- [`StudyDefaults`](../../src/exploration/evaluation/scenarios.py#L33)
- [`Rectangle`](../../src/exploration/evaluation/scenarios.py#L59)
- [`Rectangle.__post_init__`](../../src/exploration/evaluation/scenarios.py#L67)
- [`Obstacle`](../../src/exploration/evaluation/scenarios.py#L76)
- [`SpawnPose`](../../src/exploration/evaluation/scenarios.py#L82)
- [`ScenarioSample`](../../src/exploration/evaluation/scenarios.py#L91)
- [`ScenarioSample.to_dict`](../../src/exploration/evaluation/scenarios.py#L98)
- [`BenchmarkScenario`](../../src/exploration/evaluation/scenarios.py#L104)
- [`BenchmarkScenario.is_clear`](../../src/exploration/evaluation/scenarios.py#L119)
- [`BenchmarkScenario.reference_mask`](../../src/exploration/evaluation/scenarios.py#L132)
- [`BenchmarkScenario._cell`](../../src/exploration/evaluation/scenarios.py#L165)
- [`BenchmarkScenario.reference_metadata`](../../src/exploration/evaluation/scenarios.py#L171)
- [`BenchmarkScenario.compiled_reference`](../../src/exploration/evaluation/scenarios.py#L189)
- [`BenchmarkScenario.validate_spawn_pair`](../../src/exploration/evaluation/scenarios.py#L208)
- [`BenchmarkScenario.sample`](../../src/exploration/evaluation/scenarios.py#L224)
- [`list_scenarios`](../../src/exploration/evaluation/scenarios.py#L245)
- [`load_scenario`](../../src/exploration/evaluation/scenarios.py#L249)
- [`_numbers`](../../src/exploration/evaluation/scenarios.py#L308)
- [`_grid_shape`](../../src/exploration/evaluation/scenarios.py#L316)
- [`_validate_mjcf`](../../src/exploration/evaluation/scenarios.py#L331)

### [src/exploration/evaluation/episode.py](../../src/exploration/evaluation/episode.py)

Owner: [exploration-evaluation](catalogue.md#exploration-evaluation).

- [`_benchmark_model`](../../src/exploration/evaluation/episode.py#L32)
- [`_contacts`](../../src/exploration/evaluation/episode.py#L57)
- [`_peak_process_rss_bytes`](../../src/exploration/evaluation/episode.py#L80)
- [`ExplorationEpisode`](../../src/exploration/evaluation/episode.py#L104)
- [`ExplorationEpisode.__init__`](../../src/exploration/evaluation/episode.py#L112)
- [`ExplorationEpisode.from_scenario`](../../src/exploration/evaluation/episode.py#L136)
- [`ExplorationEpisode.start`](../../src/exploration/evaluation/episode.py#L200)
- [`ExplorationEpisode._frame_time`](../../src/exploration/evaluation/episode.py#L229)
- [`ExplorationEpisode._capture`](../../src/exploration/evaluation/episode.py#L237)
- [`ExplorationEpisode.advance`](../../src/exploration/evaluation/episode.py#L266)
- [`ExplorationEpisode._finish`](../../src/exploration/evaluation/episode.py#L302)
- [`ExplorationEpisode._invalid`](../../src/exploration/evaluation/episode.py#L326)
- [`ExplorationEpisode.inspect`](../../src/exploration/evaluation/episode.py#L332)
- [`ExplorationEpisode.close`](../../src/exploration/evaluation/episode.py#L341)
- [`ExplorationEpisode.__enter__`](../../src/exploration/evaluation/episode.py#L353)
- [`ExplorationEpisode.__exit__`](../../src/exploration/evaluation/episode.py#L357)

### [scripts/validate_exploration.py](../../scripts/validate_exploration.py)

Owner: [exploration-evaluation](catalogue.md#exploration-evaluation).

- [`check_encoder`](../../scripts/validate_exploration.py#L17)
- [`validate`](../../scripts/validate_exploration.py#L25)
- [`main`](../../scripts/validate_exploration.py#L85)

### [scripts/run_exploration_smoke.py](../../scripts/run_exploration_smoke.py)

Owner: [exploration-evaluation](catalogue.md#exploration-evaluation).

- [`main`](../../scripts/run_exploration_smoke.py#L16)

### [scripts/render_exploration_video.py](../../scripts/render_exploration_video.py)

Owner: [exploration-evaluation](catalogue.md#exploration-evaluation).

- [`ReplayBridge`](../../scripts/render_exploration_video.py#L39)
- [`ReplayBridge._capture_frame`](../../scripts/render_exploration_video.py#L40)
- [`validate_history`](../../scripts/render_exploration_video.py#L45)
- [`frame_indices`](../../scripts/render_exploration_video.py#L74)
- [`replay`](../../scripts/render_exploration_video.py#L83)
- [`label`](../../scripts/render_exploration_video.py#L102)
- [`top_camera`](../../scripts/render_exploration_video.py#L107)
- [`top_view`](../../scripts/render_exploration_video.py#L121)
- [`compose`](../../scripts/render_exploration_video.py#L154)
- [`_render`](../../scripts/render_exploration_video.py#L209)
- [`render`](../../scripts/render_exploration_video.py#L345)
- [`main`](../../scripts/render_exploration_video.py#L349)

### [scripts/exploration_video_encoder.py](../../scripts/exploration_video_encoder.py)

Owner: [exploration-evaluation](catalogue.md#exploration-evaluation).

- [`encoder_command`](../../scripts/exploration_video_encoder.py#L16)
- [`encoder_pipe`](../../scripts/exploration_video_encoder.py#L27)

## Offline pose/sensor feasibility, counterexamples and weight proposals

### [scripts/independent_evidence_analysis.py](../../scripts/independent_evidence_analysis.py)

Owner: [offline-evidence](catalogue.md#offline-evidence).

- [`nonnegative`](../../scripts/independent_evidence_analysis.py#L24)
- [`translation_enclosure`](../../scripts/independent_evidence_analysis.py#L30)
- [`attitude_enclosure`](../../scripts/independent_evidence_analysis.py#L42)
- [`disjoint_balls`](../../scripts/independent_evidence_analysis.py#L56)
- [`point_enclosure`](../../scripts/independent_evidence_analysis.py#L61)
- [`capture_age_with_clock_error`](../../scripts/independent_evidence_analysis.py#L69)
- [`feasibility_budget`](../../scripts/independent_evidence_analysis.py#L81)
- [`analyze`](../../scripts/independent_evidence_analysis.py#L104)
- [`main`](../../scripts/independent_evidence_analysis.py#L160)

### [scripts/pose_input_feasibility.py](../../scripts/pose_input_feasibility.py)

Owner: [offline-evidence](catalogue.md#offline-evidence).

- [`exact_projection`](../../scripts/pose_input_feasibility.py#L14)
- [`verify_pose`](../../scripts/pose_input_feasibility.py#L35)
- [`pair_separation_proof`](../../scripts/pose_input_feasibility.py#L65)
- [`search_feasible_pairs`](../../scripts/pose_input_feasibility.py#L91)

### [scripts/radial_pose_feasibility.py](../../scripts/radial_pose_feasibility.py)

Owner: [offline-evidence](catalogue.md#offline-evidence).

- [`verify_radial_pose`](../../scripts/radial_pose_feasibility.py#L11)
- [`search_radial_pairs`](../../scripts/radial_pose_feasibility.py#L37)

### [scripts/prepare_radial_weights.py](../../scripts/prepare_radial_weights.py)

Owner: [offline-evidence](catalogue.md#offline-evidence).

- [`prepare_radial_weights`](../../scripts/prepare_radial_weights.py#L18)

### [scripts/pose_evidence_counterexamples.py](../../scripts/pose_evidence_counterexamples.py)

Owner: [offline-evidence](catalogue.md#offline-evidence).

- [`box_depth`](../../scripts/pose_evidence_counterexamples.py#L23)
- [`solve_identical`](../../scripts/pose_evidence_counterexamples.py#L41)
- [`counterexamples`](../../scripts/pose_evidence_counterexamples.py#L51)
- [`main`](../../scripts/pose_evidence_counterexamples.py#L167)

### [scripts/audit_pose_uncertainty.py](../../scripts/audit_pose_uncertainty.py)

Owner: [offline-evidence](catalogue.md#offline-evidence).

- [`decompose`](../../scripts/audit_pose_uncertainty.py#L24)
- [`audit`](../../scripts/audit_pose_uncertainty.py#L39)
- [`audit_evidence_availability`](../../scripts/audit_pose_uncertainty.py#L80)
- [`main`](../../scripts/audit_pose_uncertainty.py#L113)

## Lossless scan archive, map replay and diagnostic probes

### [scripts/pose_map_archive.py](../../scripts/pose_map_archive.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`ScanArchive`](../../scripts/pose_map_archive.py#L10)
- [`ScanArchive.__init__`](../../scripts/pose_map_archive.py#L11)
- [`ScanArchive._save`](../../scripts/pose_map_archive.py#L20)
- [`ScanArchive.append`](../../scripts/pose_map_archive.py#L24)
- [`ScanArchive._flush`](../../scripts/pose_map_archive.py#L36)
- [`ScanArchive.finish`](../../scripts/pose_map_archive.py#L52)
- [`read_scans`](../../scripts/pose_map_archive.py#L59)

### [scripts/replay_pose_map.py](../../scripts/replay_pose_map.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`distribution`](../../scripts/replay_pose_map.py#L26)
- [`corrected_points`](../../scripts/replay_pose_map.py#L33)
- [`classification`](../../scripts/replay_pose_map.py#L38)
- [`RetainedMap`](../../scripts/replay_pose_map.py#L47)
- [`RetainedMap.__init__`](../../scripts/replay_pose_map.py#L49)
- [`RetainedMap.insert`](../../scripts/replay_pose_map.py#L52)
- [`RetainedMap.retained`](../../scripts/replay_pose_map.py#L59)
- [`voxel_keys`](../../scripts/replay_pose_map.py#L65)
- [`compare_map`](../../scripts/replay_pose_map.py#L71)
- [`replay`](../../scripts/replay_pose_map.py#L86)
- [`summarize_existing`](../../scripts/replay_pose_map.py#L123)
- [`main`](../../scripts/replay_pose_map.py#L144)

### [scripts/diagnose_exploration_odometry.py](../../scripts/diagnose_exploration_odometry.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`diagnose`](../../scripts/diagnose_exploration_odometry.py#L29)
- [`main`](../../scripts/diagnose_exploration_odometry.py#L104)

### [scripts/diagnose_exploration_planning.py](../../scripts/diagnose_exploration_planning.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`inspect_frontier_state`](../../scripts/diagnose_exploration_planning.py#L23)
- [`inspect_attempt`](../../scripts/diagnose_exploration_planning.py#L66)
- [`_overlay`](../../scripts/diagnose_exploration_planning.py#L135)
- [`main`](../../scripts/diagnose_exploration_planning.py#L165)

### [scripts/diagnose_exploration_floor.py](../../scripts/diagnose_exploration_floor.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`floor_support`](../../scripts/diagnose_exploration_floor.py#L32)
- [`diagnose_floor`](../../scripts/diagnose_exploration_floor.py#L44)
- [`main`](../../scripts/diagnose_exploration_floor.py#L118)

### [scripts/diagnose_exploration_contacts.py](../../scripts/diagnose_exploration_contacts.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`initial_visibility`](../../scripts/diagnose_exploration_contacts.py#L28)
- [`_recorded_episode`](../../scripts/diagnose_exploration_contacts.py#L58)
- [`diagnose`](../../scripts/diagnose_exploration_contacts.py#L79)
- [`main`](../../scripts/diagnose_exploration_contacts.py#L160)

### [scripts/diagnose_gait_replay.py](../../scripts/diagnose_gait_replay.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`floor_clearance`](../../scripts/diagnose_gait_replay.py#L33)
- [`replay`](../../scripts/diagnose_gait_replay.py#L60)
- [`main`](../../scripts/diagnose_gait_replay.py#L132)

### [scripts/compare_exploration_traces.py](../../scripts/compare_exploration_traces.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`load_episode`](../../scripts/compare_exploration_traces.py#L16)
- [`first_difference`](../../scripts/compare_exploration_traces.py#L33)
- [`compare`](../../scripts/compare_exploration_traces.py#L54)
- [`main`](../../scripts/compare_exploration_traces.py#L71)

### [scripts/inspect_exploration_reference.py](../../scripts/inspect_exploration_reference.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`main`](../../scripts/inspect_exploration_reference.py#L22)

### [scripts/probe_terminal_clearance.py](../../scripts/probe_terminal_clearance.py)

Owner: [pose-map-replay](catalogue.md#pose-map-replay).

- [`probe`](../../scripts/probe_terminal_clearance.py#L22)

## Seeded forward-biased random command baseline

### [src/control/random_walk.py](../../src/control/random_walk.py)

Owner: [random-control](catalogue.md#random-control).

- [`RandomWalkController`](../../src/control/random_walk.py#L15)
- [`RandomWalkController.__init__`](../../src/control/random_walk.py#L31)
- [`RandomWalkController.get_velocity`](../../src/control/random_walk.py#L56)
- [`RandomWalkController._sample_new_direction`](../../src/control/random_walk.py#L71)
- [`RandomWalkController.reset`](../../src/control/random_walk.py#L96)

### [src/control/teleop.py](../../src/control/teleop.py)

Owner: [random-control](catalogue.md#random-control).

- [`TeleopController`](../../src/control/teleop.py#L20)
- [`TeleopController.__init__`](../../src/control/teleop.py#L35)
- [`TeleopController.start`](../../src/control/teleop.py#L46)
- [`TeleopController.stop`](../../src/control/teleop.py#L57)
- [`TeleopController.get_velocity`](../../src/control/teleop.py#L66)
- [`TeleopController._on_press`](../../src/control/teleop.py#L101)
- [`TeleopController._on_release`](../../src/control/teleop.py#L106)
- [`TeleopController.is_running`](../../src/control/teleop.py#L112)

## Scene primitive bounds and greedy clear spawn selection

### [src/bridge/scene_library.py](../../src/bridge/scene_library.py)

Owner: [scene-placement](catalogue.md#scene-placement).

- [`require_scene`](../../src/bridge/scene_library.py#L23)
- [`catalog`](../../src/bridge/scene_library.py#L29)
- [`scene_xml`](../../src/bridge/scene_library.py#L36)
- [`scene_geometry`](../../src/bridge/scene_library.py#L64)
- [`_half_extents`](../../src/bridge/scene_library.py#L104)
- [`open_floor`](../../src/bridge/scene_library.py#L114)
- [`default_positions`](../../src/bridge/scene_library.py#L134)
- [`build_library_model`](../../src/bridge/scene_library.py#L152)

### [src/bridge/scene_assets.py](../../src/bridge/scene_assets.py)

Owner: [scene-placement](catalogue.md#scene-placement).

- [`ensure_colored_scene`](../../src/bridge/scene_assets.py#L11)
- [`recover_office_assets`](../../src/bridge/scene_assets.py#L47)

### [src/bridge/scene_builder.py](../../src/bridge/scene_builder.py)

Owner: [scene-placement](catalogue.md#scene-placement).

- [`_prefix_element`](../../src/bridge/scene_builder.py#L37)
- [`_collect_assets`](../../src/bridge/scene_builder.py#L48)
- [`_copy_required`](../../src/bridge/scene_builder.py#L61)
- [`_remove_compiler_asset_dirs`](../../src/bridge/scene_builder.py#L68)
- [`build_multi_robot_scene`](../../src/bridge/scene_builder.py#L73)
- [`build_two_robot_scene`](../../src/bridge/scene_builder.py#L145)
- [`_find_dimos_scene_data`](../../src/bridge/scene_builder.py#L155)
- [`build_two_robot_office_scene`](../../src/bridge/scene_builder.py#L172)

## Runtime, interfaces, registries, workers, transport and operator APIs

### [backend/__init__.py](../../backend/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [backend/app.py](../../backend/app.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [backend/web/__init__.py](../../backend/web/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [backend/web/connection_manager.py](../../backend/web/connection_manager.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`ConnectionManager`](../../backend/web/connection_manager.py#L17)
- [`ConnectionManager.__init__`](../../backend/web/connection_manager.py#L20)
- [`ConnectionManager.connect`](../../backend/web/connection_manager.py#L23)
- [`ConnectionManager.disconnect`](../../backend/web/connection_manager.py#L27)
- [`ConnectionManager.broadcast_json`](../../backend/web/connection_manager.py#L31)
- [`ConnectionManager.broadcast_bytes`](../../backend/web/connection_manager.py#L40)

### [backend/web/detector_routes.py](../../backend/web/detector_routes.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`SelectRequest`](../../backend/web/detector_routes.py#L36)
- [`LifterSelectRequest`](../../backend/web/detector_routes.py#L41)
- [`ParamPatch`](../../backend/web/detector_routes.py#L46)
- [`list_backends`](../../backend/web/detector_routes.py#L51)
- [`select_backend`](../../backend/web/detector_routes.py#L57)
- [`get_active`](../../backend/web/detector_routes.py#L106)
- [`patch_params`](../../backend/web/detector_routes.py#L124)
- [`list_lifters`](../../backend/web/detector_routes.py#L181)
- [`lifter_hotswap`](../../backend/web/detector_routes.py#L190)
- [`get_active_lifter`](../../backend/web/detector_routes.py#L238)
- [`patch_lifter_params`](../../backend/web/detector_routes.py#L256)
- [`export_detections`](../../backend/web/detector_routes.py#L299)

### [backend/web/message_types.py](../../backend/web/message_types.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`WSMessage`](../../backend/web/message_types.py#L29)
- [`color_for_robot`](../../backend/web/message_types.py#L56)
- [`encode_camera_frame`](../../backend/web/message_types.py#L68)
- [`encode_depth_frame`](../../backend/web/message_types.py#L96)
- [`decode_camera_frame_header`](../../backend/web/message_types.py#L144)
- [`compute_cloud_delta`](../../backend/web/message_types.py#L160)

### [backend/web/pipeline_routes.py](../../backend/web/pipeline_routes.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`PipelineApplyRequest`](../../backend/web/pipeline_routes.py#L35)
- [`PresetSaveRequest`](../../backend/web/pipeline_routes.py#L40)
- [`_digest_topology`](../../backend/web/pipeline_routes.py#L50)
- [`apply_pipeline`](../../backend/web/pipeline_routes.py#L70)
- [`node_catalog`](../../backend/web/pipeline_routes.py#L213)
- [`list_presets`](../../backend/web/pipeline_routes.py#L219)
- [`save_preset`](../../backend/web/pipeline_routes.py#L241)
- [`load_preset`](../../backend/web/pipeline_routes.py#L255)
- [`delete_preset`](../../backend/web/pipeline_routes.py#L282)

### [backend/web/server.py](../../backend/web/server.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`create_app`](../../backend/web/server.py#L27)
- [`_mount_static_dirs`](../../backend/web/server.py#L108)
- [`_dispatch_ws_message`](../../backend/web/server.py#L127)
- [`websocket_endpoint`](../../backend/web/server.py#L221)
- [`startup`](../../backend/web/server.py#L272)
- [`push_loop`](../../backend/web/server.py#L278)

### [backend/web/slam_routes.py](../../backend/web/slam_routes.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`SelectRequest`](../../backend/web/slam_routes.py#L17)
- [`MergeSelectRequest`](../../backend/web/slam_routes.py#L22)
- [`ParamPatch`](../../backend/web/slam_routes.py#L26)
- [`list_backends`](../../backend/web/slam_routes.py#L31)
- [`select_backend`](../../backend/web/slam_routes.py#L37)
- [`get_active`](../../backend/web/slam_routes.py#L65)
- [`patch_params`](../../backend/web/slam_routes.py#L79)
- [`list_merge_strategies`](../../backend/web/slam_routes.py#L108)
- [`select_merge_strategy`](../../backend/web/slam_routes.py#L116)
- [`get_active_merge_strategy`](../../backend/web/slam_routes.py#L139)
- [`patch_merge_params`](../../backend/web/slam_routes.py#L154)

### [backend/web/spawn_routes.py](../../backend/web/spawn_routes.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`set_simulation_status`](../../backend/web/spawn_routes.py#L14)
- [`get_simulation_status`](../../backend/web/spawn_routes.py#L28)
- [`StartupSpawnSelection`](../../backend/web/spawn_routes.py#L33)
- [`StartupSpawnSelection.choose`](../../backend/web/spawn_routes.py#L40)
- [`SpawnRequest`](../../backend/web/spawn_routes.py#L58)
- [`get_restart_selection`](../../backend/web/spawn_routes.py#L64)
- [`confirm_restart`](../../backend/web/spawn_routes.py#L73)
- [`get_spawn_selection`](../../backend/web/spawn_routes.py#L93)
- [`confirm_spawn`](../../backend/web/spawn_routes.py#L102)
- [`selection_details`](../../backend/web/spawn_routes.py#L120)
- [`validate_selection`](../../backend/web/spawn_routes.py#L131)
- [`get_scene_geometry`](../../backend/web/spawn_routes.py#L141)

### [backend/web/streaming_viz.py](../../backend/web/streaming_viz.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`_assert_no_map_keys`](../../backend/web/streaming_viz.py#L55)
- [`WebStreamingViz`](../../backend/web/streaming_viz.py#L76)
- [`WebStreamingViz.__init__`](../../backend/web/streaming_viz.py#L87)
- [`WebStreamingViz.reset_cloud_tracking`](../../backend/web/streaming_viz.py#L120)
- [`WebStreamingViz.metrics_tracker`](../../backend/web/streaming_viz.py#L136)
- [`WebStreamingViz.detection_metrics_tracker`](../../backend/web/streaming_viz.py#L141)
- [`WebStreamingViz.detection_export`](../../backend/web/streaming_viz.py#L146)
- [`WebStreamingViz.gt_extractor`](../../backend/web/streaming_viz.py#L151)
- [`WebStreamingViz.current_session_id`](../../backend/web/streaming_viz.py#L155)
- [`WebStreamingViz.detach_gt_extractor`](../../backend/web/streaming_viz.py#L159)
- [`WebStreamingViz.attach_gt_extractor`](../../backend/web/streaming_viz.py#L163)
- [`WebStreamingViz.set_detector_pool`](../../backend/web/streaming_viz.py#L188)
- [`WebStreamingViz.reset_metrics`](../../backend/web/streaming_viz.py#L198)
- [`WebStreamingViz.update`](../../backend/web/streaming_viz.py#L202)
- [`WebStreamingViz.set_color_mode`](../../backend/web/streaming_viz.py#L231)
- [`WebStreamingViz.drain_pending_messages`](../../backend/web/streaming_viz.py#L240)
- [`WebStreamingViz._update_cloud`](../../backend/web/streaming_viz.py#L250)
- [`WebStreamingViz._build_robot_voxel_sets`](../../backend/web/streaming_viz.py#L301)
- [`WebStreamingViz._build_rgb_lookup`](../../backend/web/streaming_viz.py#L320)
- [`WebStreamingViz._compute_colors`](../../backend/web/streaming_viz.py#L371)
- [`WebStreamingViz._update_robots`](../../backend/web/streaming_viz.py#L412)
- [`WebStreamingViz._update_stats`](../../backend/web/streaming_viz.py#L493)

### [src/__init__.py](../../src/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/_thread_config.py](../../src/_thread_config.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`_set_env_if_absent`](../../src/_thread_config.py#L29)
- [`get_detector_thread_budget`](../../src/_thread_config.py#L35)
- [`get_default_budget`](../../src/_thread_config.py#L48)
- [`_configure`](../../src/_thread_config.py#L63)

### [src/bridge/__init__.py](../../src/bridge/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/bridge/env_config.py](../../src/bridge/env_config.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`MuJoCoEnvConfig`](../../src/bridge/env_config.py#L11)

### [src/bridge/multi_robot_config.py](../../src/bridge/multi_robot_config.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`MultiRobotConfig`](../../src/bridge/multi_robot_config.py#L12)

### [src/control/__init__.py](../../src/control/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/coordination/__init__.py](../../src/coordination/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/coordination/merge_protocol.py](../../src/coordination/merge_protocol.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`RobotMapData`](../../src/coordination/merge_protocol.py#L18)
- [`MergeResult`](../../src/coordination/merge_protocol.py#L35)
- [`MergeProtocol`](../../src/coordination/merge_protocol.py#L52)
- [`MergeProtocol.merge`](../../src/coordination/merge_protocol.py#L67)
- [`MergeProtocol.reset`](../../src/coordination/merge_protocol.py#L71)
- [`MergeProtocol.last_merged_voxels`](../../src/coordination/merge_protocol.py#L76)
- [`MergeProtocol.last_merged_cloud`](../../src/coordination/merge_protocol.py#L81)

### [src/coordination/merge_registry.py](../../src/coordination/merge_registry.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`MergeRegistry`](../../src/coordination/merge_registry.py#L17)
- [`MergeRegistry.register`](../../src/coordination/merge_registry.py#L28)
- [`MergeRegistry.list_strategies`](../../src/coordination/merge_registry.py#L34)
- [`MergeRegistry.create`](../../src/coordination/merge_registry.py#L65)
- [`MergeRegistry.get_default`](../../src/coordination/merge_registry.py#L105)
- [`MergeRegistry._load_class`](../../src/coordination/merge_registry.py#L110)
- [`MergeRegistry._clear`](../../src/coordination/merge_registry.py#L124)
- [`merge_strategy`](../../src/coordination/merge_registry.py#L129)

### [src/coordination/merge_strategies/__init__.py](../../src/coordination/merge_strategies/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/coordination/pipeline_builder.py](../../src/coordination/pipeline_builder.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`PipelineConfig`](../../src/coordination/pipeline_builder.py#L21)
- [`NodeCatalog`](../../src/coordination/pipeline_builder.py#L186)
- [`NodeCatalog.get_catalog`](../../src/coordination/pipeline_builder.py#L190)
- [`PipelineBuilder`](../../src/coordination/pipeline_builder.py#L302)
- [`PipelineBuilder.build`](../../src/coordination/pipeline_builder.py#L310)
- [`PipelineBuilder._topological_sort`](../../src/coordination/pipeline_builder.py#L490)
- [`PipelineBuilder._get_known_types`](../../src/coordination/pipeline_builder.py#L527)
- [`PipelineBuilder._validate_required_connections`](../../src/coordination/pipeline_builder.py#L531)
- [`PipelineBuilder._resolve_param_overrides`](../../src/coordination/pipeline_builder.py#L551)

### [src/coordination/transport.py](../../src/coordination/transport.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`InProcessTransport`](../../src/coordination/transport.py#L21)
- [`InProcessTransport.__init__`](../../src/coordination/transport.py#L28)
- [`InProcessTransport.topic`](../../src/coordination/transport.py#L36)
- [`InProcessTransport.start`](../../src/coordination/transport.py#L39)
- [`InProcessTransport.stop`](../../src/coordination/transport.py#L42)
- [`InProcessTransport.subscribe`](../../src/coordination/transport.py#L53)
- [`InProcessTransport.broadcast`](../../src/coordination/transport.py#L57)
- [`clear_registry`](../../src/coordination/transport.py#L65)

### [src/exploration/__init__.py](../../src/exploration/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/exploration/evaluation/__init__.py](../../src/exploration/evaluation/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/exploration/skills/__init__.py](../../src/exploration/skills/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/locomotion/__init__.py](../../src/locomotion/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`__getattr__`](../../src/locomotion/__init__.py#L15)

### [src/main.py](../../src/main.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`_RobotInstanceProxy`](../../src/main.py#L63)
- [`_RobotInstanceProxy.create`](../../src/main.py#L67)
- [`Coordinator`](../../src/main.py#L76)
- [`create_app`](../../src/main.py#L83)
- [`parse_args`](../../src/main.py#L90)
- [`_defaulted_eval_sequence`](../../src/main.py#L277)
- [`_eval_artifact_paths`](../../src/main.py#L283)
- [`run_eval_locomotion_mode`](../../src/main.py#L293)
- [`_platform_config_from_args`](../../src/main.py#L352)
- [`create_controller`](../../src/main.py#L363)
- [`run_explore_mode`](../../src/main.py#L391)
- [`run_multi_mode`](../../src/main.py#L446)
- [`run_web_mode`](../../src/main.py#L539)
- [`main`](../../src/main.py#L1039)

### [src/mcp/__init__.py](../../src/mcp/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/mcp/server.py](../../src/mcp/server.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`configure`](../../src/mcp/server.py#L33)
- [`_handle_tool_call`](../../src/mcp/server.py#L93)
- [`mcp_endpoint`](../../src/mcp/server.py#L150)

### [src/metrics/__init__.py](../../src/metrics/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/perception/__init__.py](../../src/perception/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/perception/backends/__init__.py](../../src/perception/backends/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/perception/lifters/__init__.py](../../src/perception/lifters/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/perception/protocol.py](../../src/perception/protocol.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`DetectorProtocol`](../../src/perception/protocol.py#L39)
- [`DetectorProtocol.process_frame`](../../src/perception/protocol.py#L55)
- [`DetectorProtocol.reset`](../../src/perception/protocol.py#L65)
- [`DetectorProtocol.warmup`](../../src/perception/protocol.py#L69)
- [`DetectorProtocol.get_metrics`](../../src/perception/protocol.py#L80)
- [`DetectorProtocol.apply_params`](../../src/perception/protocol.py#L89)
- [`DetectorProtocol.available`](../../src/perception/protocol.py#L99)
- [`Detection3DProtocol`](../../src/perception/protocol.py#L113)
- [`Detection3DProtocol.lift`](../../src/perception/protocol.py#L127)
- [`Detection3DProtocol.reset`](../../src/perception/protocol.py#L147)
- [`Detection3DProtocol.get_metrics`](../../src/perception/protocol.py#L149)
- [`Detection3DProtocol.apply_params`](../../src/perception/protocol.py#L151)
- [`Detection3DProtocol.available`](../../src/perception/protocol.py#L154)
- [`TorchBackendMixin`](../../src/perception/protocol.py#L157)
- [`TorchBackendMixin.__init__`](../../src/perception/protocol.py#L181)
- [`TorchBackendMixin._inference`](../../src/perception/protocol.py#L198)

### [src/perception/registry.py](../../src/perception/registry.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`_validate_capabilities`](../../src/perception/registry.py#L63)
- [`_load_class`](../../src/perception/registry.py#L96)
- [`_probe_availability`](../../src/perception/registry.py#L111)
- [`DetectorRegistry`](../../src/perception/registry.py#L135)
- [`DetectorRegistry.register`](../../src/perception/registry.py#L146)
- [`DetectorRegistry.list_backends`](../../src/perception/registry.py#L155)
- [`DetectorRegistry.create`](../../src/perception/registry.py#L202)
- [`DetectorRegistry.set_available`](../../src/perception/registry.py#L221)
- [`DetectorRegistry.get_default`](../../src/perception/registry.py#L255)
- [`DetectorRegistry._clear`](../../src/perception/registry.py#L259)
- [`Detection3DRegistry`](../../src/perception/registry.py#L266)
- [`Detection3DRegistry.register`](../../src/perception/registry.py#L273)
- [`Detection3DRegistry.list_backends`](../../src/perception/registry.py#L285)
- [`Detection3DRegistry.create`](../../src/perception/registry.py#L308)
- [`Detection3DRegistry.get_default`](../../src/perception/registry.py#L323)
- [`Detection3DRegistry._clear`](../../src/perception/registry.py#L327)
- [`detector_backend`](../../src/perception/registry.py#L331)
- [`detection_3d`](../../src/perception/registry.py#L350)

### [src/perception/subprocess_bridge.py](../../src/perception/subprocess_bridge.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`BridgeHangError`](../../src/perception/subprocess_bridge.py#L59)
- [`SubprocessDiedError`](../../src/perception/subprocess_bridge.py#L68)
- [`BridgeHandshakeError`](../../src/perception/subprocess_bridge.py#L76)
- [`SubprocessDetectorBridge`](../../src/perception/subprocess_bridge.py#L87)
- [`SubprocessDetectorBridge.__init__`](../../src/perception/subprocess_bridge.py#L130)
- [`SubprocessDetectorBridge.alive`](../../src/perception/subprocess_bridge.py#L164)
- [`SubprocessDetectorBridge.endpoint`](../../src/perception/subprocess_bridge.py#L173)
- [`SubprocessDetectorBridge.start`](../../src/perception/subprocess_bridge.py#L181)
- [`SubprocessDetectorBridge.wait_for_handshake`](../../src/perception/subprocess_bridge.py#L228)
- [`SubprocessDetectorBridge.send_frame`](../../src/perception/subprocess_bridge.py#L280)
- [`SubprocessDetectorBridge.shutdown`](../../src/perception/subprocess_bridge.py#L363)
- [`SubprocessDetectorBridge._drain_worker_output`](../../src/perception/subprocess_bridge.py#L371)
- [`SubprocessDetectorBridge._kill_process`](../../src/perception/subprocess_bridge.py#L399)
- [`SubprocessDetectorBridge._cleanup`](../../src/perception/subprocess_bridge.py#L423)
- [`SubprocessDetectorBridge._now`](../../src/perception/subprocess_bridge.py#L457)

### [src/perception/types.py](../../src/perception/types.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`DetectorInput`](../../src/perception/types.py#L30)
- [`Detection2D`](../../src/perception/types.py#L44)
- [`Detections2D`](../../src/perception/types.py#L62)
- [`OrientedBox3D`](../../src/perception/types.py#L88)
- [`OrientedBox3D.to_wire`](../../src/perception/types.py#L112)
- [`OrientedBox3D.from_wire`](../../src/perception/types.py#L147)
- [`_default_capture_pose`](../../src/perception/types.py#L192)
- [`Detections3D`](../../src/perception/types.py#L198)
- [`Detections3D.to_wire`](../../src/perception/types.py#L228)

### [src/perception/worker.py](../../src/perception/worker.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`_attach_capture`](../../src/perception/worker.py#L63)
- [`DetectorWorker`](../../src/perception/worker.py#L79)
- [`DetectorWorker.__init__`](../../src/perception/worker.py#L107)
- [`DetectorWorker.enable_timing`](../../src/perception/worker.py#L145)
- [`DetectorWorker.timing_snapshot`](../../src/perception/worker.py#L152)
- [`DetectorWorker._finish_timing`](../../src/perception/worker.py#L157)
- [`DetectorWorker.start`](../../src/perception/worker.py#L162)
- [`DetectorWorker.shutdown`](../../src/perception/worker.py#L175)
- [`DetectorWorker.submit`](../../src/perception/worker.py#L188)
- [`DetectorWorker.latest`](../../src/perception/worker.py#L225)
- [`DetectorWorker.detector`](../../src/perception/worker.py#L231)
- [`DetectorWorker.inspect`](../../src/perception/worker.py#L241)
- [`DetectorWorker.warmup`](../../src/perception/worker.py#L262)
- [`DetectorWorker.reset`](../../src/perception/worker.py#L272)
- [`DetectorWorker._loop`](../../src/perception/worker.py#L292)
- [`DetectorWorker._backend_registry_name`](../../src/perception/worker.py#L395)

### [src/perception/worker_pool.py](../../src/perception/worker_pool.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`DetectorWorkerPool`](../../src/perception/worker_pool.py#L81)
- [`DetectorWorkerPool.__init__`](../../src/perception/worker_pool.py#L114)
- [`DetectorWorkerPool.set_streaming_viz`](../../src/perception/worker_pool.py#L219)
- [`DetectorWorkerPool.set_app_state`](../../src/perception/worker_pool.py#L230)
- [`DetectorWorkerPool.start`](../../src/perception/worker_pool.py#L246)
- [`DetectorWorkerPool.warmup_all`](../../src/perception/worker_pool.py#L251)
- [`DetectorWorkerPool.reset_all`](../../src/perception/worker_pool.py#L294)
- [`DetectorWorkerPool.swap_lifter`](../../src/perception/worker_pool.py#L308)
- [`DetectorWorkerPool.swap_tracker`](../../src/perception/worker_pool.py#L355)
- [`DetectorWorkerPool.swap_backend`](../../src/perception/worker_pool.py#L379)
- [`DetectorWorkerPool.swap_backend_for_robot`](../../src/perception/worker_pool.py#L464)
- [`DetectorWorkerPool._dummy_frame_for`](../../src/perception/worker_pool.py#L518)
- [`DetectorWorkerPool.on_backend_crash`](../../src/perception/worker_pool.py#L537)
- [`DetectorWorkerPool.shutdown`](../../src/perception/worker_pool.py#L711)
- [`DetectorWorkerPool.submit`](../../src/perception/worker_pool.py#L724)
- [`DetectorWorkerPool.latest`](../../src/perception/worker_pool.py#L742)
- [`DetectorWorkerPool.inspect_worker_queues`](../../src/perception/worker_pool.py#L751)
- [`DetectorWorkerPool.robot_ids`](../../src/perception/worker_pool.py#L775)
- [`DetectorWorkerPool.per_robot_backends`](../../src/perception/worker_pool.py#L780)
- [`DetectorWorkerPool.get_worker`](../../src/perception/worker_pool.py#L785)
- [`DetectorWorkerPool.workers_by_robot`](../../src/perception/worker_pool.py#L789)
- [`DetectorWorkerPool.__len__`](../../src/perception/worker_pool.py#L801)
- [`DetectorWorkerPool.__contains__`](../../src/perception/worker_pool.py#L804)
- [`DetectorWorkerPool.__repr__`](../../src/perception/worker_pool.py#L811)

### [src/representation/__init__.py](../../src/representation/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/slam/__init__.py](../../src/slam/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/slam/backends/__init__.py](../../src/slam/backends/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`_register_backend`](../../src/slam/backends/__init__.py#L8)
- [`register_builtin_backends`](../../src/slam/backends/__init__.py#L17)

### [src/slam/backends/subprocess_bridge.py](../../src/slam/backends/subprocess_bridge.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`SubprocessSLAMBridge`](../../src/slam/backends/subprocess_bridge.py#L27)
- [`SubprocessSLAMBridge.__init__`](../../src/slam/backends/subprocess_bridge.py#L37)
- [`SubprocessSLAMBridge.alive`](../../src/slam/backends/subprocess_bridge.py#L60)
- [`SubprocessSLAMBridge.endpoint`](../../src/slam/backends/subprocess_bridge.py#L65)
- [`SubprocessSLAMBridge.start`](../../src/slam/backends/subprocess_bridge.py#L69)
- [`SubprocessSLAMBridge.send_frame`](../../src/slam/backends/subprocess_bridge.py#L100)
- [`SubprocessSLAMBridge.shutdown`](../../src/slam/backends/subprocess_bridge.py#L184)
- [`SubprocessSLAMBridge._kill_process`](../../src/slam/backends/subprocess_bridge.py#L188)
- [`SubprocessSLAMBridge._cleanup`](../../src/slam/backends/subprocess_bridge.py#L200)

### [src/slam/protocol.py](../../src/slam/protocol.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`TrackingStatus`](../../src/slam/protocol.py#L16)
- [`SLAMResult`](../../src/slam/protocol.py#L26)
- [`SLAMProtocol`](../../src/slam/protocol.py#L45)
- [`SLAMProtocol.process_frame`](../../src/slam/protocol.py#L60)
- [`SLAMProtocol.reset`](../../src/slam/protocol.py#L64)
- [`SLAMProtocol.get_global_cloud`](../../src/slam/protocol.py#L68)
- [`SLAMProtocol.get_poses`](../../src/slam/protocol.py#L72)
- [`SLAMProtocol.num_frames_processed`](../../src/slam/protocol.py#L77)

### [src/slam/registry.py](../../src/slam/registry.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`SLAMRegistry`](../../src/slam/registry.py#L15)
- [`SLAMRegistry.register`](../../src/slam/registry.py#L26)
- [`SLAMRegistry.list_backends`](../../src/slam/registry.py#L32)
- [`SLAMRegistry.create`](../../src/slam/registry.py#L58)
- [`SLAMRegistry.get_default`](../../src/slam/registry.py#L89)
- [`SLAMRegistry._load_class`](../../src/slam/registry.py#L94)
- [`SLAMRegistry._clear`](../../src/slam/registry.py#L108)
- [`slam_backend`](../../src/slam/registry.py#L113)

### [src/tracking/__init__.py](../../src/tracking/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


### [src/tracking/protocol.py](../../src/tracking/protocol.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`TrackerProtocol`](../../src/tracking/protocol.py#L17)
- [`TrackerProtocol.track`](../../src/tracking/protocol.py#L32)
- [`TrackerProtocol.reset`](../../src/tracking/protocol.py#L36)

### [src/tracking/registry.py](../../src/tracking/registry.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).

- [`TrackerRegistry`](../../src/tracking/registry.py#L20)
- [`TrackerRegistry.register`](../../src/tracking/registry.py#L33)
- [`TrackerRegistry.list_backends`](../../src/tracking/registry.py#L61)
- [`TrackerRegistry.create`](../../src/tracking/registry.py#L80)
- [`TrackerRegistry.get_default`](../../src/tracking/registry.py#L94)
- [`TrackerRegistry._clear`](../../src/tracking/registry.py#L99)
- [`tracker`](../../src/tracking/registry.py#L104)

### [src/tracking/trackers/__init__.py](../../src/tracking/trackers/__init__.py)

Owner: [runtime-plumbing](catalogue.md#runtime-plumbing).


## Platform adapters, geometry metadata and asset boundaries

### [src/bridge/platforms/__init__.py](../../src/bridge/platforms/__init__.py)

Owner: [platform-adapters](catalogue.md#platform-adapters).


### [src/bridge/platforms/agibot_x2.py](../../src/bridge/platforms/agibot_x2.py)

Owner: [platform-adapters](catalogue.md#platform-adapters).

- [`AgibotX2Platform`](../../src/bridge/platforms/agibot_x2.py#L23)
- [`AgibotX2Platform.__init__`](../../src/bridge/platforms/agibot_x2.py#L24)
- [`AgibotX2Platform.metadata`](../../src/bridge/platforms/agibot_x2.py#L52)
- [`AgibotX2Platform.model_xml_path`](../../src/bridge/platforms/agibot_x2.py#L55)
- [`AgibotX2Platform.read_model_xml`](../../src/bridge/platforms/agibot_x2.py#L58)
- [`AgibotX2Platform.actuator_names`](../../src/bridge/platforms/agibot_x2.py#L65)
- [`AgibotX2Platform.initial_joint_qpos`](../../src/bridge/platforms/agibot_x2.py#L86)
- [`AgibotX2Platform.root_body_name`](../../src/bridge/platforms/agibot_x2.py#L102)
- [`AgibotX2Platform.camera_spec`](../../src/bridge/platforms/agibot_x2.py#L116)
- [`AgibotX2Platform.make_controller`](../../src/bridge/platforms/agibot_x2.py#L124)
- [`AgibotX2Platform._qvel_start_for_qpos`](../../src/bridge/platforms/agibot_x2.py#L132)
- [`AgibotX2Platform.extract_state`](../../src/bridge/platforms/agibot_x2.py#L147)
- [`AgibotX2Platform._state_from_arrays`](../../src/bridge/platforms/agibot_x2.py#L163)
- [`AgibotX2Platform._fall_reason`](../../src/bridge/platforms/agibot_x2.py#L187)
- [`AgibotX2Platform._roll_pitch`](../../src/bridge/platforms/agibot_x2.py#L195)
- [`AgibotX2Platform.runtime_status`](../../src/bridge/platforms/agibot_x2.py#L208)
- [`AgibotX2Platform._xml_root`](../../src/bridge/platforms/agibot_x2.py#L245)

### [src/bridge/platforms/base.py](../../src/bridge/platforms/base.py)

Owner: [platform-adapters](catalogue.md#platform-adapters).

- [`RobotController`](../../src/bridge/platforms/base.py#L18)
- [`RobotController.compute`](../../src/bridge/platforms/base.py#L19)
- [`RobotController.health`](../../src/bridge/platforms/base.py#L20)
- [`RobotController.reset`](../../src/bridge/platforms/base.py#L21)
- [`RobotPlatform`](../../src/bridge/platforms/base.py#L25)
- [`RobotPlatform.metadata`](../../src/bridge/platforms/base.py#L27)
- [`RobotPlatform.model_xml_path`](../../src/bridge/platforms/base.py#L28)
- [`RobotPlatform.read_model_xml`](../../src/bridge/platforms/base.py#L29)
- [`RobotPlatform.actuator_names`](../../src/bridge/platforms/base.py#L30)
- [`RobotPlatform.initial_joint_qpos`](../../src/bridge/platforms/base.py#L31)
- [`RobotPlatform.root_body_name`](../../src/bridge/platforms/base.py#L32)
- [`RobotPlatform.camera_spec`](../../src/bridge/platforms/base.py#L33)
- [`RobotPlatform.make_controller`](../../src/bridge/platforms/base.py#L34)
- [`RobotPlatform.extract_state`](../../src/bridge/platforms/base.py#L35)
- [`RobotPlatform.runtime_status`](../../src/bridge/platforms/base.py#L36)

### [src/bridge/platforms/go2.py](../../src/bridge/platforms/go2.py)

Owner: [platform-adapters](catalogue.md#platform-adapters).

- [`Go2VelocityController`](../../src/bridge/platforms/go2.py#L29)
- [`Go2VelocityController.__init__`](../../src/bridge/platforms/go2.py#L30)
- [`Go2VelocityController.compute`](../../src/bridge/platforms/go2.py#L34)
- [`Go2VelocityController.health`](../../src/bridge/platforms/go2.py#L41)
- [`Go2VelocityController.reset`](../../src/bridge/platforms/go2.py#L44)
- [`Go2Platform`](../../src/bridge/platforms/go2.py#L48)
- [`Go2Platform.__init__`](../../src/bridge/platforms/go2.py#L49)
- [`Go2Platform.metadata`](../../src/bridge/platforms/go2.py#L66)
- [`Go2Platform.model_xml_path`](../../src/bridge/platforms/go2.py#L69)
- [`Go2Platform.read_model_xml`](../../src/bridge/platforms/go2.py#L72)
- [`Go2Platform.actuator_names`](../../src/bridge/platforms/go2.py#L75)
- [`Go2Platform.initial_joint_qpos`](../../src/bridge/platforms/go2.py#L78)
- [`Go2Platform.root_body_name`](../../src/bridge/platforms/go2.py#L81)
- [`Go2Platform.camera_spec`](../../src/bridge/platforms/go2.py#L84)
- [`Go2Platform.make_controller`](../../src/bridge/platforms/go2.py#L92)
- [`Go2Platform._qvel_start_for_qpos`](../../src/bridge/platforms/go2.py#L95)
- [`Go2Platform.extract_state`](../../src/bridge/platforms/go2.py#L110)
- [`Go2Platform.runtime_status`](../../src/bridge/platforms/go2.py#L146)

### [src/bridge/platforms/registry.py](../../src/bridge/platforms/registry.py)

Owner: [platform-adapters](catalogue.md#platform-adapters).

- [`_normalize_platform_name`](../../src/bridge/platforms/registry.py#L11)
- [`register_platform`](../../src/bridge/platforms/registry.py#L18)
- [`get_platform_factory`](../../src/bridge/platforms/registry.py#L25)
- [`ensure_platform_registered`](../../src/bridge/platforms/registry.py#L30)
- [`create_platform`](../../src/bridge/platforms/registry.py#L40)
- [`list_platforms`](../../src/bridge/platforms/registry.py#L50)
- [`clear_platform_registry`](../../src/bridge/platforms/registry.py#L54)

### [src/bridge/platforms/types.py](../../src/bridge/platforms/types.py)

Owner: [platform-adapters](catalogue.md#platform-adapters).

- [`RobotRuntimeState`](../../src/bridge/platforms/types.py#L13)
- [`FallReason`](../../src/bridge/platforms/types.py#L21)
- [`_readonly_float_array`](../../src/bridge/platforms/types.py#L31)
- [`_readonly_float_vector`](../../src/bridge/platforms/types.py#L39)
- [`_normalize_command_mode`](../../src/bridge/platforms/types.py#L47)
- [`RobotCommand`](../../src/bridge/platforms/types.py#L55)
- [`RobotCommand.__post_init__`](../../src/bridge/platforms/types.py#L61)
- [`RobotCommand.velocity`](../../src/bridge/platforms/types.py#L84)
- [`RobotCommand.stand`](../../src/bridge/platforms/types.py#L88)
- [`RobotCommand.stop`](../../src/bridge/platforms/types.py#L92)
- [`RobotCommand.recover`](../../src/bridge/platforms/types.py#L96)
- [`RobotCommand.waypoint_command`](../../src/bridge/platforms/types.py#L100)
- [`RobotCommand.to_wire`](../../src/bridge/platforms/types.py#L107)
- [`CommandTracking`](../../src/bridge/platforms/types.py#L117)
- [`CommandTracking.__post_init__`](../../src/bridge/platforms/types.py#L123)
- [`CommandTracking.to_wire`](../../src/bridge/platforms/types.py#L132)
- [`ControllerHealth`](../../src/bridge/platforms/types.py#L142)
- [`ControllerHealth.__post_init__`](../../src/bridge/platforms/types.py#L149)
- [`ControllerHealth.to_wire`](../../src/bridge/platforms/types.py#L159)
- [`RobotPlatformMetadata`](../../src/bridge/platforms/types.py#L170)
- [`RobotPlatformMetadata.__post_init__`](../../src/bridge/platforms/types.py#L184)
- [`RobotPlatformMetadata.to_wire`](../../src/bridge/platforms/types.py#L217)
- [`RobotState`](../../src/bridge/platforms/types.py#L235)
- [`RobotState.__post_init__`](../../src/bridge/platforms/types.py#L246)
- [`RobotRuntimeStatus`](../../src/bridge/platforms/types.py#L269)
- [`RobotRuntimeStatus.__post_init__`](../../src/bridge/platforms/types.py#L278)
- [`RobotRuntimeStatus.disabled`](../../src/bridge/platforms/types.py#L291)
- [`RobotRuntimeStatus.to_wire`](../../src/bridge/platforms/types.py#L294)

## Browser/debug visualization, image overlays and typed pipeline editor

### [frontend/src/App.tsx](../../frontend/src/App.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/AlgorithmDropdown.tsx](../../frontend/src/components/AlgorithmDropdown.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/AlgorithmSection.tsx](../../frontend/src/components/AlgorithmSection.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/CameraFeed.tsx](../../frontend/src/components/CameraFeed.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/CameraFrustum.ts](../../frontend/src/components/CameraFrustum.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/CameraStrip.tsx](../../frontend/src/components/CameraStrip.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/CapabilityBadge.tsx](../../frontend/src/components/CapabilityBadge.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/ConfirmModal.tsx](../../frontend/src/components/ConfirmModal.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/ControlPanel.tsx](../../frontend/src/components/ControlPanel.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/CrashToast.tsx](../../frontend/src/components/CrashToast.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/DetectionBoxes.ts](../../frontend/src/components/DetectionBoxes.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/DetectorDropdown.tsx](../../frontend/src/components/DetectorDropdown.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/DetectorParameterPanel.tsx](../../frontend/src/components/DetectorParameterPanel.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/DetectorSection.tsx](../../frontend/src/components/DetectorSection.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/LifterDropdown.tsx](../../frontend/src/components/LifterDropdown.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/MeshManager.ts](../../frontend/src/components/MeshManager.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/MetricsPanel.tsx](../../frontend/src/components/MetricsPanel.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/Minimap2D.tsx](../../frontend/src/components/Minimap2D.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/ParameterPanel.tsx](../../frontend/src/components/ParameterPanel.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/PointCloud.ts](../../frontend/src/components/PointCloud.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/RestartOverlay.tsx](../../frontend/src/components/RestartOverlay.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/RobotCard.tsx](../../frontend/src/components/RobotCard.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/RobotMarker.ts](../../frontend/src/components/RobotMarker.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/SceneViewer.tsx](../../frontend/src/components/SceneViewer.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/SemanticMapLayer.ts](../../frontend/src/components/SemanticMapLayer.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/Sidebar.tsx](../../frontend/src/components/Sidebar.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/SimulationStatus.tsx](../../frontend/src/components/SimulationStatus.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/SliderField.tsx](../../frontend/src/components/SliderField.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/Sparkline.tsx](../../frontend/src/components/Sparkline.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/StartupSpawnPicker.tsx](../../frontend/src/components/StartupSpawnPicker.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/TrajectoryTrail.ts](../../frontend/src/components/TrajectoryTrail.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/ViewToggle.tsx](../../frontend/src/components/ViewToggle.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/VoxelManager.ts](../../frontend/src/components/VoxelManager.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/WorkspaceHeader.tsx](../../frontend/src/components/WorkspaceHeader.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/pipeline/ApplyBar.tsx](../../frontend/src/components/pipeline/ApplyBar.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/pipeline/EdgeAnimated.tsx](../../frontend/src/components/pipeline/EdgeAnimated.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/pipeline/NodeInspector.tsx](../../frontend/src/components/pipeline/NodeInspector.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/pipeline/NodePalette.tsx](../../frontend/src/components/pipeline/NodePalette.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/pipeline/PipelineEditor.tsx](../../frontend/src/components/pipeline/PipelineEditor.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/pipeline/PipelineNode.tsx](../../frontend/src/components/pipeline/PipelineNode.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/pipeline/PortHandle.tsx](../../frontend/src/components/pipeline/PortHandle.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/components/pipeline/PresetSelector.tsx](../../frontend/src/components/pipeline/PresetSelector.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/hooks/useSceneLoader.ts](../../frontend/src/hooks/useSceneLoader.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/hooks/useWebSocket.ts](../../frontend/src/hooks/useWebSocket.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/main.tsx](../../frontend/src/main.tsx)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/stores/controlStore.ts](../../frontend/src/stores/controlStore.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/stores/detectorStore.ts](../../frontend/src/stores/detectorStore.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/stores/metricsStore.ts](../../frontend/src/stores/metricsStore.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/stores/pipelineStore.ts](../../frontend/src/stores/pipelineStore.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/stores/robotStore.ts](../../frontend/src/stores/robotStore.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/stores/semanticMapStore.ts](../../frontend/src/stores/semanticMapStore.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/stores/simulationStore.ts](../../frontend/src/stores/simulationStore.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/stores/slamStore.ts](../../frontend/src/stores/slamStore.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/cameraOverlay.ts](../../frontend/src/utils/cameraOverlay.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/debounce.ts](../../frontend/src/utils/debounce.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/messageTypes.ts](../../frontend/src/utils/messageTypes.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/nodeDefinitions.ts](../../frontend/src/utils/nodeDefinitions.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/palette.ts](../../frontend/src/utils/palette.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/pipelineSerializer.ts](../../frontend/src/utils/pipelineSerializer.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/pipelineTypes.ts](../../frontend/src/utils/pipelineTypes.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/pipelineValidation.ts](../../frontend/src/utils/pipelineValidation.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/utils/sceneGeometry.ts](../../frontend/src/utils/sceneGeometry.ts)

Owner: [visualization](catalogue.md#visualization).


### [frontend/src/vite-env.d.ts](../../frontend/src/vite-env.d.ts)

Owner: [visualization](catalogue.md#visualization).


### [src/viz/__init__.py](../../src/viz/__init__.py)

Owner: [visualization](catalogue.md#visualization).


### [src/viz/multi_robot_viz.py](../../src/viz/multi_robot_viz.py)

Owner: [visualization](catalogue.md#visualization).

- [`MultiRobotVisualizer`](../../src/viz/multi_robot_viz.py#L26)
- [`MultiRobotVisualizer.__init__`](../../src/viz/multi_robot_viz.py#L44)
- [`MultiRobotVisualizer._create_blueprint`](../../src/viz/multi_robot_viz.py#L57)
- [`MultiRobotVisualizer.update`](../../src/viz/multi_robot_viz.py#L93)
- [`MultiRobotVisualizer._log_merged_map`](../../src/viz/multi_robot_viz.py#L129)
- [`MultiRobotVisualizer._log_robot_overlay`](../../src/viz/multi_robot_viz.py#L154)
- [`MultiRobotVisualizer._log_fading_trail`](../../src/viz/multi_robot_viz.py#L191)
- [`MultiRobotVisualizer._log_robot_panel`](../../src/viz/multi_robot_viz.py#L223)
- [`MultiRobotVisualizer._log_voronoi_plane`](../../src/viz/multi_robot_viz.py#L238)
- [`MultiRobotVisualizer._log_stats_hud`](../../src/viz/multi_robot_viz.py#L276)

### [src/viz/rerun_viz.py](../../src/viz/rerun_viz.py)

Owner: [visualization](catalogue.md#visualization).

- [`RerunVisualizer`](../../src/viz/rerun_viz.py#L11)
- [`RerunVisualizer.__init__`](../../src/viz/rerun_viz.py#L27)
- [`RerunVisualizer.log_frame`](../../src/viz/rerun_viz.py#L35)
- [`RerunVisualizer.log_point_cloud`](../../src/viz/rerun_viz.py#L46)
- [`RerunVisualizer.log_occupancy_grid`](../../src/viz/rerun_viz.py#L62)
- [`RerunVisualizer.log_trajectory`](../../src/viz/rerun_viz.py#L82)
- [`RerunVisualizer.log_robot_pose`](../../src/viz/rerun_viz.py#L96)

## Setup, conversion, worker test-double and remaining diagnostic utilities

### [scripts/check_provenance.py](../../scripts/check_provenance.py)

Owner: [setup-tools](catalogue.md#setup-tools).

- [`read_json`](../../scripts/check_provenance.py#L33)
- [`dump_json`](../../scripts/check_provenance.py#L37)
- [`digest`](../../scripts/check_provenance.py#L41)
- [`discover`](../../scripts/check_provenance.py#L47)
- [`symbols`](../../scripts/check_provenance.py#L59)
- [`local_path`](../../scripts/check_provenance.py#L77)
- [`validate`](../../scripts/check_provenance.py#L87)
- [`render`](../../scripts/check_provenance.py#L178)
- [`main`](../../scripts/check_provenance.py#L222)

### [scripts/convert_scene_glb.py](../../scripts/convert_scene_glb.py)

Owner: [setup-tools](catalogue.md#setup-tools).

- [`find_default_input_dir`](../../scripts/convert_scene_glb.py#L28)
- [`find_default_output`](../../scripts/convert_scene_glb.py#L41)
- [`convert_with_trimesh`](../../scripts/convert_scene_glb.py#L47)
- [`convert_with_gltfpack`](../../scripts/convert_scene_glb.py#L103)
- [`parse_mujoco_materials`](../../scripts/convert_scene_glb.py#L175)
- [`convert_colored_with_trimesh`](../../scripts/convert_scene_glb.py#L232)
- [`main`](../../scripts/convert_scene_glb.py#L335)

### [scripts/echo_detector_worker.py](../../scripts/echo_detector_worker.py)

Owner: [setup-tools](catalogue.md#setup-tools).

- [`main`](../../scripts/echo_detector_worker.py#L40)

## Regression tests and test fixtures

### [frontend/src/components/__tests__/CameraFeed.test.tsx](../../frontend/src/components/__tests__/CameraFeed.test.tsx)

Owner: [verification](catalogue.md#verification).


### [frontend/src/components/__tests__/RobotCard.platformState.test.tsx](../../frontend/src/components/__tests__/RobotCard.platformState.test.tsx)

Owner: [verification](catalogue.md#verification).


### [frontend/src/components/__tests__/RobotMarker.platformMetadata.test.ts](../../frontend/src/components/__tests__/RobotMarker.platformMetadata.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/components/__tests__/RobotMarker.spawn.test.ts](../../frontend/src/components/__tests__/RobotMarker.spawn.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/components/__tests__/SimulationStatus.test.tsx](../../frontend/src/components/__tests__/SimulationStatus.test.tsx)

Owner: [verification](catalogue.md#verification).


### [frontend/src/components/__tests__/StartupSpawnPicker.test.tsx](../../frontend/src/components/__tests__/StartupSpawnPicker.test.tsx)

Owner: [verification](catalogue.md#verification).


### [frontend/src/components/pipeline/__tests__/NodeInspector.backendDropdown.test.tsx](../../frontend/src/components/pipeline/__tests__/NodeInspector.backendDropdown.test.tsx)

Owner: [verification](catalogue.md#verification).


### [frontend/src/stores/__tests__/detectorStore.shape.test.ts](../../frontend/src/stores/__tests__/detectorStore.shape.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/stores/__tests__/metricsStore.detection.shape.test.ts](../../frontend/src/stores/__tests__/metricsStore.detection.shape.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/stores/__tests__/pipelineStore.backendHotSwap.test.ts](../../frontend/src/stores/__tests__/pipelineStore.backendHotSwap.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/stores/__tests__/pipelineStore.connect.perception.test.ts](../../frontend/src/stores/__tests__/pipelineStore.connect.perception.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/stores/__tests__/pipelineStore.dataType.test.ts](../../frontend/src/stores/__tests__/pipelineStore.dataType.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/stores/__tests__/robotStore.platformState.test.ts](../../frontend/src/stores/__tests__/robotStore.platformState.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/stores/__tests__/semanticMapStore.test.ts](../../frontend/src/stores/__tests__/semanticMapStore.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/utils/__tests__/cameraOverlay.test.ts](../../frontend/src/utils/__tests__/cameraOverlay.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/utils/__tests__/nodeDefinitions.perception.test.ts](../../frontend/src/utils/__tests__/nodeDefinitions.perception.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/utils/__tests__/pipelineValidation.typeMismatch.test.ts](../../frontend/src/utils/__tests__/pipelineValidation.typeMismatch.test.ts)

Owner: [verification](catalogue.md#verification).


### [frontend/src/utils/__tests__/portColors.test.ts](../../frontend/src/utils/__tests__/portColors.test.ts)

Owner: [verification](catalogue.md#verification).


### [tests/__init__.py](../../tests/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/bridge/__init__.py](../../tests/bridge/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/bridge/platforms/test_agibot_x2_asset_smoke.py](../../tests/bridge/platforms/test_agibot_x2_asset_smoke.py)

Owner: [verification](catalogue.md#verification).

- [`_require_x2_assets`](../../tests/bridge/platforms/test_agibot_x2_asset_smoke.py#L20)
- [`test_x2_asset_actuator_map_matches_controller_io`](../../tests/bridge/platforms/test_agibot_x2_asset_smoke.py#L27)
- [`test_two_x2_robots_start_step_and_keep_independent_status`](../../tests/bridge/platforms/test_agibot_x2_asset_smoke.py#L52)
- [`test_five_x2_robots_build_unique_command_channels`](../../tests/bridge/platforms/test_agibot_x2_asset_smoke.py#L86)

### [tests/bridge/platforms/test_agibot_x2_platform.py](../../tests/bridge/platforms/test_agibot_x2_platform.py)

Owner: [verification](catalogue.md#verification).

- [`_write_fixture_model`](../../tests/bridge/platforms/test_agibot_x2_platform.py#L30)
- [`test_x2_registered_by_package_import`](../../tests/bridge/platforms/test_agibot_x2_platform.py#L37)
- [`test_x2_metadata_matches_design_contract`](../../tests/bridge/platforms/test_agibot_x2_platform.py#L42)
- [`test_x2_parses_actuator_names_from_xml`](../../tests/bridge/platforms/test_agibot_x2_platform.py#L52)
- [`test_x2_missing_asset_fails_with_clear_path`](../../tests/bridge/platforms/test_agibot_x2_platform.py#L61)
- [`test_x2_extract_state_uses_model_dof_address_for_nonzero_qpos_start`](../../tests/bridge/platforms/test_agibot_x2_platform.py#L74)
- [`test_x2_extract_state_uses_cached_actuator_count_without_rereading_xml`](../../tests/bridge/platforms/test_agibot_x2_platform.py#L98)
- [`test_x2_runtime_status_detects_base_height_fall`](../../tests/bridge/platforms/test_agibot_x2_platform.py#L113)

### [tests/bridge/platforms/test_go2_platform.py](../../tests/bridge/platforms/test_go2_platform.py)

Owner: [verification](catalogue.md#verification).

- [`registered_go2_platform`](../../tests/bridge/platforms/test_go2_platform.py#L13)
- [`_FakeModel`](../../tests/bridge/platforms/test_go2_platform.py#L19)
- [`_FakeData`](../../tests/bridge/platforms/test_go2_platform.py#L25)
- [`test_go2_registered_by_package_import`](../../tests/bridge/platforms/test_go2_platform.py#L30)
- [`test_go2_metadata_preserves_current_defaults`](../../tests/bridge/platforms/test_go2_platform.py#L35)
- [`test_go2_initial_joint_qpos_returns_standing_pose_copy`](../../tests/bridge/platforms/test_go2_platform.py#L46)
- [`test_go2_camera_spec_preserves_current_fields`](../../tests/bridge/platforms/test_go2_platform.py#L56)
- [`test_go2_stand_stop_and_recover_return_standing_pose`](../../tests/bridge/platforms/test_go2_platform.py#L67)
- [`test_go2_idle_modes_clear_suspended_swing_before_restart`](../../tests/bridge/platforms/test_go2_platform.py#L77)
- [`test_go2_velocity_controller_returns_twelve_targets`](../../tests/bridge/platforms/test_go2_platform.py#L95)
- [`test_go2_runtime_status_maps_moving_command_to_walking`](../../tests/bridge/platforms/test_go2_platform.py#L112)
- [`test_go2_extract_state_maps_data_fields`](../../tests/bridge/platforms/test_go2_platform.py#L125)
- [`test_go2_extract_state_uses_model_dof_address_for_nonzero_qpos_start`](../../tests/bridge/platforms/test_go2_platform.py#L147)

### [tests/bridge/platforms/test_platform_registry.py](../../tests/bridge/platforms/test_platform_registry.py)

Owner: [verification](catalogue.md#verification).

- [`_Controller`](../../tests/bridge/platforms/test_platform_registry.py#L27)
- [`_Controller.compute`](../../tests/bridge/platforms/test_platform_registry.py#L28)
- [`_Controller.health`](../../tests/bridge/platforms/test_platform_registry.py#L31)
- [`_Controller.reset`](../../tests/bridge/platforms/test_platform_registry.py#L34)
- [`_Platform`](../../tests/bridge/platforms/test_platform_registry.py#L39)
- [`_Platform.metadata`](../../tests/bridge/platforms/test_platform_registry.py#L43)
- [`_Platform.model_xml_path`](../../tests/bridge/platforms/test_platform_registry.py#L59)
- [`_Platform.read_model_xml`](../../tests/bridge/platforms/test_platform_registry.py#L62)
- [`_Platform.actuator_names`](../../tests/bridge/platforms/test_platform_registry.py#L65)
- [`_Platform.initial_joint_qpos`](../../tests/bridge/platforms/test_platform_registry.py#L68)
- [`_Platform.root_body_name`](../../tests/bridge/platforms/test_platform_registry.py#L71)
- [`_Platform.camera_spec`](../../tests/bridge/platforms/test_platform_registry.py#L74)
- [`_Platform.make_controller`](../../tests/bridge/platforms/test_platform_registry.py#L77)
- [`_Platform.extract_state`](../../tests/bridge/platforms/test_platform_registry.py#L80)
- [`_Platform.runtime_status`](../../tests/bridge/platforms/test_platform_registry.py#L83)
- [`isolated_platform_registry`](../../tests/bridge/platforms/test_platform_registry.py#L88)
- [`test_package_namespace_exports_registry_functions`](../../tests/bridge/platforms/test_platform_registry.py#L96)
- [`test_register_and_create_platform`](../../tests/bridge/platforms/test_platform_registry.py#L104)
- [`test_list_platforms_is_sorted`](../../tests/bridge/platforms/test_platform_registry.py#L113)
- [`test_duplicate_registration_is_rejected`](../../tests/bridge/platforms/test_platform_registry.py#L120)
- [`test_get_platform_factory_returns_registered_factory_or_none`](../../tests/bridge/platforms/test_platform_registry.py#L131)
- [`test_ensure_platform_registered_is_idempotent_for_same_factory`](../../tests/bridge/platforms/test_platform_registry.py#L139)
- [`test_ensure_platform_registered_rejects_conflicting_factory`](../../tests/bridge/platforms/test_platform_registry.py#L147)
- [`test_unknown_platform_message_names_known_platforms`](../../tests/bridge/platforms/test_platform_registry.py#L161)

### [tests/bridge/platforms/test_platform_types.py](../../tests/bridge/platforms/test_platform_types.py)

Owner: [verification](catalogue.md#verification).

- [`_metadata`](../../tests/bridge/platforms/test_platform_types.py#L18)
- [`test_robot_command_wire_shape_is_json_safe`](../../tests/bridge/platforms/test_platform_types.py#L37)
- [`test_robot_command_defensively_copies_and_freezes_linear_array`](../../tests/bridge/platforms/test_platform_types.py#L51)
- [`test_robot_command_rejects_wrong_linear_shape`](../../tests/bridge/platforms/test_platform_types.py#L62)
- [`test_robot_waypoint_command_serializes_2d_and_3d_targets`](../../tests/bridge/platforms/test_platform_types.py#L67)
- [`test_robot_waypoint_command_rejects_invalid_shape`](../../tests/bridge/platforms/test_platform_types.py#L82)
- [`test_runtime_status_wire_contains_failure_and_controller_health`](../../tests/bridge/platforms/test_platform_types.py#L87)
- [`test_platform_metadata_wire_contains_footprint_and_command_modes`](../../tests/bridge/platforms/test_platform_types.py#L117)
- [`test_platform_metadata_rejects_invalid_dimensions`](../../tests/bridge/platforms/test_platform_types.py#L139)
- [`test_platform_metadata_rejects_invalid_command_mode`](../../tests/bridge/platforms/test_platform_types.py#L144)
- [`test_robot_state_validates_copies_and_freezes_arrays`](../../tests/bridge/platforms/test_platform_types.py#L149)

### [tests/bridge/platforms/test_x2_controller.py](../../tests/bridge/platforms/test_x2_controller.py)

Owner: [verification](catalogue.md#verification).

- [`_state`](../../tests/bridge/platforms/test_x2_controller.py#L8)
- [`test_stand_command_returns_default_pose_without_policy`](../../tests/bridge/platforms/test_x2_controller.py#L22)
- [`test_policy_output_shape_and_clamp_count`](../../tests/bridge/platforms/test_x2_controller.py#L35)
- [`test_invalid_policy_output_uses_safe_default`](../../tests/bridge/platforms/test_x2_controller.py#L57)
- [`test_policy_rejects_non_finite_lower_bounds`](../../tests/bridge/platforms/test_x2_controller.py#L77)
- [`test_policy_rejects_lower_bounds_greater_than_upper_bounds`](../../tests/bridge/platforms/test_x2_controller.py#L93)
- [`test_policy_rejects_non_finite_default_qpos`](../../tests/bridge/platforms/test_x2_controller.py#L109)
- [`test_non_finite_clipped_action_uses_safe_default`](../../tests/bridge/platforms/test_x2_controller.py#L125)

### [tests/bridge/test_camera_calibration.py](../../tests/bridge/test_camera_calibration.py)

Owner: [verification](catalogue.md#verification).

- [`test_rendered_oblique_floor_unprojects_to_authored_plane`](../../tests/bridge/test_camera_calibration.py#L12)

### [tests/bridge/test_camera_mount.py](../../tests/bridge/test_camera_mount.py)

Owner: [verification](catalogue.md#verification).

- [`test_mount_recovers_body_position_and_heading_at_arbitrary_world_pose`](../../tests/bridge/test_camera_mount.py#L11)
- [`test_world_camera_cannot_masquerade_as_a_body_mounted_sensor`](../../tests/bridge/test_camera_mount.py#L33)

### [tests/bridge/test_capture_session.py](../../tests/bridge/test_capture_session.py)

Owner: [verification](catalogue.md#verification).

- [`fake_renderer`](../../tests/bridge/test_capture_session.py#L24)
- [`session`](../../tests/bridge/test_capture_session.py#L59)
- [`consume`](../../tests/bridge/test_capture_session.py#L63)
- [`assert_binding_only`](../../tests/bridge/test_capture_session.py#L67)
- [`test_source_calls_both_render_passes_and_freezes_bytes_and_headers`](../../tests/bridge/test_capture_session.py#L84)
- [`test_identical_stationary_images_are_new_captures_after_a_real_step`](../../tests/bridge/test_capture_session.py#L103)
- [`test_named_initial_keyframe_is_bound_and_restored`](../../tests/bridge/test_capture_session.py#L115)
- [`test_stale_renderer_bytes_are_an_explicit_unverified_fault_not_a_hash_certificate`](../../tests/bridge/test_capture_session.py#L153)
- [`test_camera_supersession_and_two_camera_independence`](../../tests/bridge/test_capture_session.py#L169)
- [`test_supported_writers_invalidate_every_camera_even_without_time_change`](../../tests/bridge/test_capture_session.py#L179)
- [`test_nonempty_model_control_vector_is_an_epoch_writer`](../../tests/bridge/test_capture_session.py#L188)
- [`test_input_registry_and_assets_are_copied_and_configuration_is_bound`](../../tests/bridge/test_capture_session.py#L202)
- [`test_copied_relabelled_changed_or_forged_capabilities_are_not_redeemable`](../../tests/bridge/test_capture_session.py#L220)
- [`test_wrong_expected_robot_camera_and_foreign_session_are_rejected`](../../tests/bridge/test_capture_session.py#L228)
- [`test_reset_lifecycle_prevents_revival_at_identical_simulation_time`](../../tests/bridge/test_capture_session.py#L239)
- [`test_consumer_exception_consumes_once_without_minting_a_binding`](../../tests/bridge/test_capture_session.py#L253)
- [`test_reentrant_writers_captures_and_consumers_cannot_advance_state`](../../tests/bridge/test_capture_session.py#L265)
- [`test_other_thread_physics_is_ordered_after_the_complete_consumer`](../../tests/bridge/test_capture_session.py#L280)
- [`test_failed_render_faults_source_and_cannot_revive_pending_pixels`](../../tests/bridge/test_capture_session.py#L313)
- [`test_partial_physics_failure_invalidates_before_mutation_and_requires_reset`](../../tests/bridge/test_capture_session.py#L328)
- [`test_preexisting_global_callback_prevents_source_construction`](../../tests/bridge/test_capture_session.py#L343)
- [`test_later_global_callback_invalidates_source_until_removed_and_reset`](../../tests/bridge/test_capture_session.py#L349)
- [`test_callback_registration_inside_consumer_cannot_mint_a_receipt`](../../tests/bridge/test_capture_session.py#L365)
- [`test_close_is_terminal_even_if_renderer_cleanup_fails`](../../tests/bridge/test_capture_session.py#L375)
- [`test_invalid_step_inputs_do_not_mint_or_consume_captures`](../../tests/bridge/test_capture_session.py#L388)
- [`test_invalid_controls_leave_existing_capture_unconsumed`](../../tests/bridge/test_capture_session.py#L397)
- [`test_unbound_configuration_is_rejected`](../../tests/bridge/test_capture_session.py#L412)
- [`test_real_owned_acquisition_repeated_pixels_reset_and_diagnostic_consumer`](../../tests/bridge/test_capture_session.py#L417)

### [tests/bridge/test_collision_state.py](../../tests/bridge/test_collision_state.py)

Owner: [verification](catalogue.md#verification).

- [`test_separated_robots_have_zero_counts`](../../tests/bridge/test_collision_state.py#L6)
- [`test_collision_counts_for_both_robots`](../../tests/bridge/test_collision_state.py#L17)
- [`test_near_miss_counts_without_collision`](../../tests/bridge/test_collision_state.py#L29)

### [tests/bridge/test_gl_readback_audit.py](../../tests/bridge/test_gl_readback_audit.py)

Owner: [verification](catalogue.md#verification).

- [`FakeGL`](../../tests/bridge/test_gl_readback_audit.py#L26)
- [`FakeGL.__init__`](../../tests/bridge/test_gl_readback_audit.py#L27)
- [`FakeGL.__getattr__`](../../tests/bridge/test_gl_readback_audit.py#L32)
- [`FakeGL.glGetIntegerv`](../../tests/bridge/test_gl_readback_audit.py#L36)
- [`FakeGL.glGetString`](../../tests/bridge/test_gl_readback_audit.py#L42)
- [`FakeGL.glGetDoublev`](../../tests/bridge/test_gl_readback_audit.py#L48)
- [`FakeGL.glIsEnabled`](../../tests/bridge/test_gl_readback_audit.py#L50)
- [`FakeGL.glGetFloatv`](../../tests/bridge/test_gl_readback_audit.py#L52)
- [`FakeGL.glBindFramebuffer`](../../tests/bridge/test_gl_readback_audit.py#L56)
- [`FakeGL.glBindRenderbuffer`](../../tests/bridge/test_gl_readback_audit.py#L61)
- [`FakeGL.glCheckFramebufferStatus`](../../tests/bridge/test_gl_readback_audit.py#L63)
- [`FakeGL.glGetFramebufferAttachmentParameteriv`](../../tests/bridge/test_gl_readback_audit.py#L65)
- [`FakeGL.glGetRenderbufferParameteriv`](../../tests/bridge/test_gl_readback_audit.py#L69)
- [`FakeGL.glGetMultisamplefv`](../../tests/bridge/test_gl_readback_audit.py#L77)
- [`test_inspection_reads_actual_buffer_objects_and_restores_distinct_bindings`](../../tests/bridge/test_gl_readback_audit.py#L83)
- [`test_query_failures_restore_read_draw_and_renderbuffer_bindings`](../../tests/bridge/test_gl_readback_audit.py#L94)
- [`test_no_msaa_is_observed_without_inventing_a_global_sample_pattern`](../../tests/bridge/test_gl_readback_audit.py#L102)
- [`test_missing_renderer_is_unavailable_and_observed_facts_cannot_grant_bounds`](../../tests/bridge/test_gl_readback_audit.py#L109)
- [`test_exact_fixed_sample_witness_distinguishes_center_from_observed_support`](../../tests/bridge/test_gl_readback_audit.py#L123)
- [`test_ideal_footprint_radius_is_verified_by_independent_exact_squares`](../../tests/bridge/test_gl_readback_audit.py#L135)
- [`test_malformed_or_unbounded_sample_support_is_rejected`](../../tests/bridge/test_gl_readback_audit.py#L151)
- [`test_real_profile_audit_neutrality_and_frozen_subpixel_probe`](../../tests/bridge/test_gl_readback_audit.py#L158)

### [tests/bridge/test_imu_extraction.py](../../tests/bridge/test_imu_extraction.py)

Owner: [verification](catalogue.md#verification).

- [`TestGo2XMLSensors`](../../tests/bridge/test_imu_extraction.py#L15)
- [`TestGo2XMLSensors.test_xml_has_accelerometer_and_gyro`](../../tests/bridge/test_imu_extraction.py#L18)
- [`bridge`](../../tests/bridge/test_imu_extraction.py#L28)
- [`TestIMUExtraction`](../../tests/bridge/test_imu_extraction.py#L38)
- [`TestIMUExtraction.test_step_returns_nonempty_imu`](../../tests/bridge/test_imu_extraction.py#L41)
- [`TestIMUExtraction.test_imu_count_equals_substeps`](../../tests/bridge/test_imu_extraction.py#L47)
- [`TestIMUExtraction.test_imu_shapes`](../../tests/bridge/test_imu_extraction.py#L54)
- [`TestIMUExtraction.test_imu_timestamps_monotonic`](../../tests/bridge/test_imu_extraction.py#L63)
- [`TestIMUExtraction.test_accelerometer_has_gravity`](../../tests/bridge/test_imu_extraction.py#L73)

### [tests/bridge/test_metric_depth.py](../../tests/bridge/test_metric_depth.py)

Owner: [verification](catalogue.md#verification).

- [`test_close_distances_remain_metric_and_input_is_unchanged`](../../tests/bridge/test_metric_depth.py#L13)
- [`test_far_and_invalid_depth_does_not_create_a_surface_at_the_range_limit`](../../tests/bridge/test_metric_depth.py#L20)
- [`test_non_metric_image_is_rejected`](../../tests/bridge/test_metric_depth.py#L26)
- [`test_both_capture_paths_preserve_sub_meter_depth`](../../tests/bridge/test_metric_depth.py#L32)

### [tests/bridge/test_multi_bridge.py](../../tests/bridge/test_multi_bridge.py)

Owner: [verification](catalogue.md#verification).

- [`test_multi_robot_config_defaults`](../../tests/bridge/test_multi_bridge.py#L37)
- [`test_multi_robot_config_accepts_platform_name_and_config`](../../tests/bridge/test_multi_bridge.py#L51)
- [`test_build_two_robot_scene_valid_xml`](../../tests/bridge/test_multi_bridge.py#L69)
- [`test_build_multi_robot_scene_uses_platform_camera_and_prefixes`](../../tests/bridge/test_multi_bridge.py#L88)
- [`test_build_two_robot_scene_spawn_positions`](../../tests/bridge/test_multi_bridge.py#L106)
- [`test_build_two_robot_scene_patches_go2_actuators_to_position_controls`](../../tests/bridge/test_multi_bridge.py#L119)
- [`test_build_multi_robot_scene_returns_assets_without_compiler_asset_dirs`](../../tests/bridge/test_multi_bridge.py#L139)
- [`test_build_two_robot_office_scene_patches_go2_actuators_to_position`](../../tests/bridge/test_multi_bridge.py#L153)
- [`test_multi_robot_bridge_flat_scene_loads_generated_assets`](../../tests/bridge/test_multi_bridge.py#L204)
- [`test_multi_bridge_stop_before_start_is_safe`](../../tests/bridge/test_multi_bridge.py#L230)
- [`_FakeOneActuatorController`](../../tests/bridge/test_multi_bridge.py#L239)
- [`_FakeOneActuatorController.__init__`](../../tests/bridge/test_multi_bridge.py#L240)
- [`_FakeOneActuatorController.compute`](../../tests/bridge/test_multi_bridge.py#L244)
- [`_FakeOneActuatorController.health`](../../tests/bridge/test_multi_bridge.py#L248)
- [`_FakeOneActuatorPlatform`](../../tests/bridge/test_multi_bridge.py#L252)
- [`_FakeOneActuatorPlatform.extract_state`](../../tests/bridge/test_multi_bridge.py#L260)
- [`_FakeOneActuatorPlatform.runtime_status`](../../tests/bridge/test_multi_bridge.py#L271)
- [`_prepare_fake_one_robot_bridge`](../../tests/bridge/test_multi_bridge.py#L280)
- [`test_multi_bridge_rejects_invalid_controller_output_without_mutating_ctrl`](../../tests/bridge/test_multi_bridge.py#L296)
- [`test_multi_bridge_rejects_bad_ctrl_indices_without_mutating_ctrl`](../../tests/bridge/test_multi_bridge.py#L320)
- [`test_multi_bridge_applies_fake_non_go2_one_actuator_target`](../../tests/bridge/test_multi_bridge.py#L339)
- [`test_physics_observer_sees_each_substep_before_frame_refresh`](../../tests/bridge/test_multi_bridge.py#L359)
- [`test_mock_multi_bridge_start_returns_both_frames`](../../tests/bridge/test_multi_bridge.py#L392)
- [`test_mock_multi_bridge_independent_velocity`](../../tests/bridge/test_multi_bridge.py#L402)
- [`test_mock_multi_bridge_different_poses`](../../tests/bridge/test_multi_bridge.py#L418)
- [`test_mock_multi_bridge_step_count`](../../tests/bridge/test_multi_bridge.py#L428)
- [`test_mock_multi_bridge_properties`](../../tests/bridge/test_multi_bridge.py#L438)

### [tests/bridge/test_multi_bridge_platform_selection.py](../../tests/bridge/test_multi_bridge_platform_selection.py)

Owner: [verification](catalogue.md#verification).

- [`test_bridge_exposes_platform_metadata_without_starting`](../../tests/bridge/test_multi_bridge_platform_selection.py#L18)
- [`test_bridge_buffers_generic_robot_command`](../../tests/bridge/test_multi_bridge_platform_selection.py#L27)
- [`test_set_velocity_preserves_existing_api`](../../tests/bridge/test_multi_bridge_platform_selection.py#L40)
- [`_FakeAgibotLikePlatform`](../../tests/bridge/test_multi_bridge_platform_selection.py#L48)
- [`_FakeAgibotLikePlatform.__init__`](../../tests/bridge/test_multi_bridge_platform_selection.py#L49)
- [`_FakeAgibotLikePlatform.root_body_name`](../../tests/bridge/test_multi_bridge_platform_selection.py#L59)
- [`_FakeAgibotLikePlatform.actuator_names`](../../tests/bridge/test_multi_bridge_platform_selection.py#L62)
- [`_FakeAgibotLikePlatform.initial_joint_qpos`](../../tests/bridge/test_multi_bridge_platform_selection.py#L65)
- [`_FakeAgibotLikePlatform.make_controller`](../../tests/bridge/test_multi_bridge_platform_selection.py#L68)
- [`_FakeAgibotLikePlatform.extract_state`](../../tests/bridge/test_multi_bridge_platform_selection.py#L73)
- [`_FakeAgibotLikePlatform.runtime_status`](../../tests/bridge/test_multi_bridge_platform_selection.py#L76)
- [`_FakeController`](../../tests/bridge/test_multi_bridge_platform_selection.py#L85)
- [`_FakeController.__init__`](../../tests/bridge/test_multi_bridge_platform_selection.py#L86)
- [`_FakeController.compute`](../../tests/bridge/test_multi_bridge_platform_selection.py#L89)
- [`_FakeController.health`](../../tests/bridge/test_multi_bridge_platform_selection.py#L93)
- [`_fake_state`](../../tests/bridge/test_multi_bridge_platform_selection.py#L97)
- [`test_multi_bridge_platform_controller_boundary_is_explicit`](../../tests/bridge/test_multi_bridge_platform_selection.py#L109)
- [`test_start_discovers_platform_root_body_name`](../../tests/bridge/test_multi_bridge_platform_selection.py#L119)
- [`test_step_records_stop_as_last_command_when_robot_was_disabled`](../../tests/bridge/test_multi_bridge_platform_selection.py#L191)

### [tests/bridge/test_scene_assets.py](../../tests/bridge/test_scene_assets.py)

Owner: [verification](catalogue.md#verification).

- [`test_colored_scene_uses_xml_colors_and_excludes_collision_meshes`](../../tests/bridge/test_scene_assets.py#L14)
- [`test_recovery_uses_node_names_and_transforms_without_changing_collisions`](../../tests/bridge/test_scene_assets.py#L36)
- [`test_available_assets_do_not_require_glb`](../../tests/bridge/test_scene_assets.py#L64)
- [`test_bundled_office_compiles_with_collisions_and_ground_truth`](../../tests/bridge/test_scene_assets.py#L72)

### [tests/bridge/test_scene_library.py](../../tests/bridge/test_scene_library.py)

Owner: [verification](catalogue.md#verification).

- [`test_every_library_scene_compiles_with_robots_and_matches_preview`](../../tests/bridge/test_scene_library.py#L8)
- [`test_spawn_validation_rejects_furniture_and_outside_map`](../../tests/bridge/test_scene_library.py#L27)
- [`test_source_normalization_keeps_workbench_tools_dynamic`](../../tests/bridge/test_scene_library.py#L32)
- [`test_low_rugs_are_selectable_but_tables_are_not`](../../tests/bridge/test_scene_library.py#L40)

### [tests/bridge/test_sensor_types_imu.py](../../tests/bridge/test_sensor_types_imu.py)

Owner: [verification](catalogue.md#verification).

- [`TestIMUReading`](../../tests/bridge/test_sensor_types_imu.py#L9)
- [`TestIMUReading.test_construction`](../../tests/bridge/test_sensor_types_imu.py#L12)
- [`TestIMUReading.test_accel_gyro_shapes`](../../tests/bridge/test_sensor_types_imu.py#L23)
- [`TestSensorFrameIMU`](../../tests/bridge/test_sensor_types_imu.py#L34)
- [`TestSensorFrameIMU._make_frame`](../../tests/bridge/test_sensor_types_imu.py#L37)
- [`TestSensorFrameIMU.test_default_empty_list`](../../tests/bridge/test_sensor_types_imu.py#L48)
- [`TestSensorFrameIMU.test_with_imu_readings`](../../tests/bridge/test_sensor_types_imu.py#L54)

### [tests/bridge/test_sim_bridge.py](../../tests/bridge/test_sim_bridge.py)

Owner: [verification](catalogue.md#verification).

- [`TestMuJoCoBridgeUnit`](../../tests/bridge/test_sim_bridge.py#L24)
- [`TestMuJoCoBridgeUnit.test_import`](../../tests/bridge/test_sim_bridge.py#L27)
- [`TestMuJoCoBridgeUnit.test_init_default_config`](../../tests/bridge/test_sim_bridge.py#L31)
- [`TestMuJoCoBridgeUnit.test_step_signature_preserves_public_contract`](../../tests/bridge/test_sim_bridge.py#L37)
- [`TestMuJoCoBridgeUnit.test_init_creates_registered_analytical_trot_controller`](../../tests/bridge/test_sim_bridge.py#L43)
- [`TestMuJoCoBridgeUnit.test_init_custom_config`](../../tests/bridge/test_sim_bridge.py#L50)
- [`TestMuJoCoBridgeUnit.test_step_without_start_raises`](../../tests/bridge/test_sim_bridge.py#L56)
- [`TestMuJoCoBridgeUnit.test_set_velocity_buffers`](../../tests/bridge/test_sim_bridge.py#L62)
- [`TestMuJoCoBridgeUnit.test_quat_to_rotation_identity`](../../tests/bridge/test_sim_bridge.py#L69)
- [`TestMuJoCoBridgeUnit.test_quat_to_rotation_orthonormal`](../../tests/bridge/test_sim_bridge.py#L75)
- [`TestMuJoCoBridgeUnit.test_direct_action_step_validates_and_returns_sensor_frame`](../../tests/bridge/test_sim_bridge.py#L83)
- [`TestMuJoCoBridgeUnit.test_velocity_step_uses_controller_dispatch_and_returns_sensor_frame`](../../tests/bridge/test_sim_bridge.py#L107)
- [`TestMuJoCoBridgeUnit.test_single_bridge_phase2_contract_covers_d10_d11_d12_and_t204`](../../tests/bridge/test_sim_bridge.py#L133)
- [`TestMuJoCoBridgeUnit.test_start_rejects_unknown_camera_name_before_capture`](../../tests/bridge/test_sim_bridge.py#L142)
- [`TestMuJoCoBridgeUnit.test_start_rejects_free_camera_id_before_capture`](../../tests/bridge/test_sim_bridge.py#L153)
- [`TestMuJoCoBridgeUnit._fake_started_bridge_for_camera`](../../tests/bridge/test_sim_bridge.py#L164)
- [`bridge`](../../tests/bridge/test_sim_bridge.py#L204)
- [`test_lifecycle`](../../tests/bridge/test_sim_bridge.py#L214)
- [`test_sensor_extraction`](../../tests/bridge/test_sim_bridge.py#L230)
- [`test_movement_command`](../../tests/bridge/test_sim_bridge.py#L253)
- [`test_ground_truth_pose`](../../tests/bridge/test_sim_bridge.py#L269)
- [`test_sim_time_increments`](../../tests/bridge/test_sim_bridge.py#L287)
- [`test_depth_is_metric`](../../tests/bridge/test_sim_bridge.py#L300)

### [tests/conftest.py](../../tests/conftest.py)

Owner: [verification](catalogue.md#verification).

- [`_reload_modules`](../../tests/conftest.py#L15)
- [`_restore_builtin_registries`](../../tests/conftest.py#L23)
- [`pytest_runtest_teardown`](../../tests/conftest.py#L52)
- [`mock_sensor_frame`](../../tests/conftest.py#L58)
- [`mock_camera_intrinsics`](../../tests/conftest.py#L70)
- [`sample_point_cloud`](../../tests/conftest.py#L78)
- [`sample_poses`](../../tests/conftest.py#L85)
- [`mock_occupied_cube`](../../tests/conftest.py#L105)
- [`mock_two_blobs`](../../tests/conftest.py#L119)
- [`mock_robot_positions`](../../tests/conftest.py#L135)
- [`mock_exploration_config`](../../tests/conftest.py#L147)
- [`MockMuJoCoBridge`](../../tests/conftest.py#L155)
- [`MockMuJoCoBridge.__init__`](../../tests/conftest.py#L165)
- [`MockMuJoCoBridge.start`](../../tests/conftest.py#L171)
- [`MockMuJoCoBridge.step`](../../tests/conftest.py#L175)
- [`MockMuJoCoBridge.set_velocity`](../../tests/conftest.py#L181)
- [`MockMuJoCoBridge.stop`](../../tests/conftest.py#L185)
- [`MockMuJoCoBridge.step_count`](../../tests/conftest.py#L189)
- [`MockMuJoCoBridge.is_running`](../../tests/conftest.py#L193)
- [`MockMuJoCoBridge._make_frame`](../../tests/conftest.py#L196)
- [`mock_mujoco_bridge`](../../tests/conftest.py#L208)
- [`mock_mujoco_intrinsics`](../../tests/conftest.py#L214)
- [`MockMultiRobotBridge`](../../tests/conftest.py#L224)
- [`MockMultiRobotBridge.__init__`](../../tests/conftest.py#L227)
- [`MockMultiRobotBridge.start`](../../tests/conftest.py#L236)
- [`MockMultiRobotBridge.step`](../../tests/conftest.py#L240)
- [`MockMultiRobotBridge.set_velocity`](../../tests/conftest.py#L248)
- [`MockMultiRobotBridge.stop`](../../tests/conftest.py#L251)
- [`MockMultiRobotBridge.step_count`](../../tests/conftest.py#L255)
- [`MockMultiRobotBridge.robot_ids`](../../tests/conftest.py#L259)
- [`MockMultiRobotBridge.is_running`](../../tests/conftest.py#L263)
- [`MockMultiRobotBridge._make_frame`](../../tests/conftest.py#L266)
- [`mock_multi_bridge`](../../tests/conftest.py#L278)

### [tests/contract/__init__.py](../../tests/contract/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/contract/test_no_map_in_payload.py](../../tests/contract/test_no_map_in_payload.py)

Owner: [verification](catalogue.md#verification).

- [`test_assert_no_map_keys_passes_on_healthy_payload`](../../tests/contract/test_no_map_in_payload.py#L27)
- [`test_assert_no_map_keys_raises_on_mAP_key`](../../tests/contract/test_no_map_in_payload.py#L61)
- [`test_assert_no_map_keys_raises_on_map_50`](../../tests/contract/test_no_map_in_payload.py#L67)
- [`test_assert_no_map_keys_raises_on_map_75`](../../tests/contract/test_no_map_in_payload.py#L73)
- [`test_assert_no_map_keys_raises_on_mean_average_precision`](../../tests/contract/test_no_map_in_payload.py#L79)
- [`test_assert_no_map_keys_catches_nested_list`](../../tests/contract/test_no_map_in_payload.py#L85)
- [`test_assert_no_map_keys_catches_forbidden_under_detection_gt_metrics`](../../tests/contract/test_no_map_in_payload.py#L93)
- [`test_assert_no_map_keys_message_includes_det_metrics_03_reference`](../../tests/contract/test_no_map_in_payload.py#L107)

### [tests/contract/test_no_map_in_ui.py](../../tests/contract/test_no_map_in_ui.py)

Owner: [verification](catalogue.md#verification).

- [`_git_grep`](../../tests/contract/test_no_map_in_ui.py#L25)
- [`test_forbidden_token_absent_in_frontend_src`](../../tests/contract/test_no_map_in_ui.py#L50)
- [`test_runtime_guard_declared_in_streaming_viz`](../../tests/contract/test_no_map_in_ui.py#L70)

### [tests/contract/test_perception_rgbd_preset.py](../../tests/contract/test_perception_rgbd_preset.py)

Owner: [verification](catalogue.md#verification).

- [`_populate_registries`](../../tests/contract/test_perception_rgbd_preset.py#L18)
- [`test_perception_rgbd_preset_builds_cleanly`](../../tests/contract/test_perception_rgbd_preset.py#L50)
- [`test_perception_rgbd_preset_has_expected_topology`](../../tests/contract/test_perception_rgbd_preset.py#L61)
- [`test_perception_rgbd_preset_positions_match_ui_spec`](../../tests/contract/test_perception_rgbd_preset.py#L80)

### [tests/control/__init__.py](../../tests/control/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/control/test_controllers.py](../../tests/control/test_controllers.py)

Owner: [verification](catalogue.md#verification).

- [`TestWaypointRunner`](../../tests/control/test_controllers.py#L15)
- [`TestWaypointRunner.test_get_velocity_direction_toward_waypoint`](../../tests/control/test_controllers.py#L18)
- [`TestWaypointRunner.test_is_complete_after_all_waypoints_visited`](../../tests/control/test_controllers.py#L34)
- [`TestWaypointRunner.test_not_complete_when_far_from_waypoint`](../../tests/control/test_controllers.py#L48)
- [`TestWaypointRunner.test_arrival_threshold_boundary`](../../tests/control/test_controllers.py#L59)
- [`TestWaypointRunner.test_arrival_threshold_just_outside`](../../tests/control/test_controllers.py#L71)
- [`TestWaypointRunner.test_returns_zero_velocity_when_complete`](../../tests/control/test_controllers.py#L83)
- [`TestWaypointRunner.test_empty_waypoints_raises`](../../tests/control/test_controllers.py#L100)
- [`TestWaypointRunner.test_multiple_waypoints_progression`](../../tests/control/test_controllers.py#L107)
- [`TestRandomWalkController`](../../tests/control/test_controllers.py#L132)
- [`TestRandomWalkController.test_get_velocity_returns_valid_tuple`](../../tests/control/test_controllers.py#L135)
- [`TestRandomWalkController.test_direction_changes_after_interval`](../../tests/control/test_controllers.py#L146)
- [`TestRandomWalkController.test_velocity_magnitude_within_limits`](../../tests/control/test_controllers.py#L170)
- [`TestRandomWalkController.test_seeded_reproducibility`](../../tests/control/test_controllers.py#L186)
- [`TestRandomWalkController.test_reset_restores_initial_state`](../../tests/control/test_controllers.py#L199)
- [`TestTeleopController`](../../tests/control/test_controllers.py#L220)
- [`TestTeleopController._make_mock_keyboard`](../../tests/control/test_controllers.py#L224)
- [`TestTeleopController.test_get_velocity_zero_when_no_keys`](../../tests/control/test_controllers.py#L240)
- [`TestTeleopController.test_get_velocity_forward_with_w_key`](../../tests/control/test_controllers.py#L263)

### [tests/control/test_motion_clearance.py](../../tests/control/test_motion_clearance.py)

Owner: [verification](catalogue.md#verification).

- [`room`](../../tests/control/test_motion_clearance.py#L11)
- [`pose`](../../tests/control/test_motion_clearance.py#L24)
- [`evaluate`](../../tests/control/test_motion_clearance.py#L31)
- [`primed`](../../tests/control/test_motion_clearance.py#L38)
- [`test_clear_motion_is_allowed_with_a_complete_stopping_tail`](../../tests/control/test_motion_clearance.py#L45)
- [`test_forward_bootstrap_and_reverse_slow_before_wall`](../../tests/control/test_motion_clearance.py#L54)
- [`test_near_wall_rejects_motion_without_shrinking_geometry`](../../tests/control/test_motion_clearance.py#L62)
- [`test_explicit_idle_does_not_erase_measured_momentum`](../../tests/control/test_motion_clearance.py#L70)
- [`test_pure_rotation_uses_complete_body_camera_circle`](../../tests/control/test_motion_clearance.py#L80)
- [`test_missing_or_stale_inputs_fail_closed`](../../tests/control/test_motion_clearance.py#L96)
- [`test_unknown_cells_are_not_assumed_free_for_center_travel`](../../tests/control/test_motion_clearance.py#L102)
- [`test_yaw_reversal_preserves_delayed_initial_turn_and_first_motion_is_immediate`](../../tests/control/test_motion_clearance.py#L111)
- [`test_larger_reaction_delay_increases_stopping_distance`](../../tests/control/test_motion_clearance.py#L123)
- [`test_corner_between_two_safe_endpoints_is_not_tunneled`](../../tests/control/test_motion_clearance.py#L131)
- [`test_unsupported_sideways_motion_is_explicitly_stopped`](../../tests/control/test_motion_clearance.py#L138)
- [`test_pose_jump_outside_declared_model_stops`](../../tests/control/test_motion_clearance.py#L145)
- [`test_invalid_motion_model_parameters_are_rejected`](../../tests/control/test_motion_clearance.py#L152)
- [`test_guard_tracks_the_executed_gaits_restart_and_yaw_state`](../../tests/control/test_motion_clearance.py#L157)
- [`test_projection_includes_restart_standing_time_without_erasing_momentum`](../../tests/control/test_motion_clearance.py#L171)
- [`test_idle_projection_keeps_posture_settling_after_translation_brakes`](../../tests/control/test_motion_clearance.py#L184)
- [`test_settled_idle_does_not_repeat_a_posture_transition_but_restart_checks_it`](../../tests/control/test_motion_clearance.py#L194)
- [`test_idle_history_does_not_hide_current_measured_momentum`](../../tests/control/test_motion_clearance.py#L211)
- [`test_stale_frames_cannot_accumulate_a_settled_idle_exemption`](../../tests/control/test_motion_clearance.py#L220)

### [tests/control/test_motion_clearance_physics.py](../../tests/control/test_motion_clearance_physics.py)

Owner: [verification](catalogue.md#verification).

- [`test_actual_forward_and_reverse_motion_preserve_wall_clearance`](../../tests/control/test_motion_clearance_physics.py#L20)

### [tests/control/test_stopping_envelope_physics.py](../../tests/control/test_stopping_envelope_physics.py)

Owner: [verification](catalogue.md#verification).

- [`test_physical_stopping_path_fits_declared_projection`](../../tests/control/test_stopping_envelope_physics.py#L17)

### [tests/control/test_waypoint_heading.py](../../tests/control/test_waypoint_heading.py)

Owner: [verification](catalogue.md#verification).

- [`test_sharp_turn_rotates_without_forward_motion_then_resumes`](../../tests/control/test_waypoint_heading.py#L10)
- [`test_small_heading_corrections_still_allow_forward_motion`](../../tests/control/test_waypoint_heading.py#L23)
- [`test_generic_follower_retains_its_existing_turning_policy`](../../tests/control/test_waypoint_heading.py#L29)
- [`test_invalid_heading_tolerance_is_rejected`](../../tests/control/test_waypoint_heading.py#L36)

### [tests/coordination/__init__.py](../../tests/coordination/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/coordination/test_coordinator.py](../../tests/coordination/test_coordinator.py)

Owner: [verification](catalogue.md#verification).

- [`_make_sensor_frame`](../../tests/coordination/test_coordinator.py#L32)
- [`_make_cluster`](../../tests/coordination/test_coordinator.py#L44)
- [`_MockSLAM`](../../tests/coordination/test_coordinator.py#L52)
- [`_MockSLAM.__init__`](../../tests/coordination/test_coordinator.py#L53)
- [`_MockSLAM.process_frame`](../../tests/coordination/test_coordinator.py#L57)
- [`_MockSLAM.get_global_cloud`](../../tests/coordination/test_coordinator.py#L72)
- [`_MockSLAM.get_poses`](../../tests/coordination/test_coordinator.py#L78)
- [`_MockSLAM.reset`](../../tests/coordination/test_coordinator.py#L81)
- [`_MockSLAM.num_frames_processed`](../../tests/coordination/test_coordinator.py#L86)
- [`_MockOctoMap`](../../tests/coordination/test_coordinator.py#L90)
- [`_MockOctoMap.__init__`](../../tests/coordination/test_coordinator.py#L91)
- [`_MockOctoMap.insert_scan`](../../tests/coordination/test_coordinator.py#L95)
- [`_MockOctoMap.get_occupied_voxels`](../../tests/coordination/test_coordinator.py#L99)
- [`_MockOctoMap.num_occupied`](../../tests/coordination/test_coordinator.py#L104)
- [`TestRobotInstance`](../../tests/coordination/test_coordinator.py#L113)
- [`TestRobotInstance.test_robot_instance_create`](../../tests/coordination/test_coordinator.py#L116)
- [`TestRobotInstance.test_robot_instance_publish_map_state`](../../tests/coordination/test_coordinator.py#L145)
- [`TestCoordinatorBootPhase`](../../tests/coordination/test_coordinator.py#L172)
- [`TestCoordinatorBootPhase.test_coordinator_boot_phase`](../../tests/coordination/test_coordinator.py#L175)
- [`TestCoordinatorMerge`](../../tests/coordination/test_coordinator.py#L226)
- [`TestCoordinatorMerge.test_coordinator_triggers_merge_on_rescan`](../../tests/coordination/test_coordinator.py#L229)
- [`TestCoordinatorMerge.test_coordinator_no_merge_without_rescan`](../../tests/coordination/test_coordinator.py#L289)
- [`TestCoordinatorRepartition`](../../tests/coordination/test_coordinator.py#L338)
- [`TestCoordinatorRepartition.test_coordinator_repartition_on_empty_region`](../../tests/coordination/test_coordinator.py#L341)
- [`TestExplorationLoopStepOnce`](../../tests/coordination/test_coordinator.py#L397)
- [`TestExplorationLoopStepOnce.test_step_once_returns_rescan_triggered`](../../tests/coordination/test_coordinator.py#L400)
- [`TestGoalSelectorWithBias`](../../tests/coordination/test_coordinator.py#L427)
- [`TestGoalSelectorWithBias.test_select_with_bias_custom_score`](../../tests/coordination/test_coordinator.py#L430)
- [`TestGoalSelectorWithBias.test_select_with_bias_no_score_falls_back`](../../tests/coordination/test_coordinator.py#L447)
- [`TestGoalSelectorWithBias.test_select_with_bias_empty_returns_none`](../../tests/coordination/test_coordinator.py#L460)
- [`TestPLCMSubscriptionSetup`](../../tests/coordination/test_coordinator.py#L468)
- [`TestPLCMSubscriptionSetup.test_plcm_subscription_setup`](../../tests/coordination/test_coordinator.py#L471)
- [`TestCoordinatorMergeProtocol`](../../tests/coordination/test_coordinator.py#L512)
- [`TestCoordinatorMergeProtocol._make_mock_protocol_merger`](../../tests/coordination/test_coordinator.py#L515)
- [`TestCoordinatorMergeProtocol.test_coordinator_accepts_merge_protocol`](../../tests/coordination/test_coordinator.py#L546)
- [`TestCoordinatorMergeProtocol.test_merge_via_protocol_calls_strategy_merge`](../../tests/coordination/test_coordinator.py#L570)
- [`TestCoordinatorMergeProtocol.test_reset_merger_calls_strategy_reset`](../../tests/coordination/test_coordinator.py#L606)
- [`TestCoordinatorMergeProtocol.test_last_merged_voxels_accessible_after_merge`](../../tests/coordination/test_coordinator.py#L631)
- [`TestCoordinatorPlatformRuntimeState`](../../tests/coordination/test_coordinator.py#L664)
- [`TestCoordinatorPlatformRuntimeState.test_command_handler_forwards_velocity_command_to_bridge`](../../tests/coordination/test_coordinator.py#L665)
- [`TestCoordinatorPlatformRuntimeState.test_disabled_robot_gets_stop_command_in_run_loop`](../../tests/coordination/test_coordinator.py#L691)

### [tests/coordination/test_map_merger.py](../../tests/coordination/test_map_merger.py)

Owner: [verification](catalogue.md#verification).

- [`TestMergeVoxels`](../../tests/coordination/test_map_merger.py#L15)
- [`TestMergeVoxels.test_non_overlapping_union`](../../tests/coordination/test_map_merger.py#L18)
- [`TestMergeVoxels.test_overlapping_deduplication`](../../tests/coordination/test_map_merger.py#L26)
- [`TestMergeVoxels.test_one_empty_returns_other`](../../tests/coordination/test_map_merger.py#L43)
- [`TestMergeVoxels.test_both_empty`](../../tests/coordination/test_map_merger.py#L57)
- [`TestMergePointClouds`](../../tests/coordination/test_map_merger.py#L66)
- [`TestMergePointClouds.test_merged_cloud_downsampled`](../../tests/coordination/test_map_merger.py#L69)
- [`TestFrameAlignment`](../../tests/coordination/test_map_merger.py#L85)
- [`TestFrameAlignment.test_spawn_offset_transforms_voxels`](../../tests/coordination/test_map_merger.py#L88)
- [`TestMergeIntegration`](../../tests/coordination/test_map_merger.py#L111)
- [`TestMergeIntegration.test_merge_two_octomaps`](../../tests/coordination/test_map_merger.py#L114)

### [tests/coordination/test_merge_registry.py](../../tests/coordination/test_merge_registry.py)

Owner: [verification](catalogue.md#verification).

- [`_MockStrategy`](../../tests/coordination/test_merge_registry.py#L11)
- [`_MockStrategy.__init__`](../../tests/coordination/test_merge_registry.py#L17)
- [`_MockStrategy.merge`](../../tests/coordination/test_merge_registry.py#L20)
- [`_MockStrategy.reset`](../../tests/coordination/test_merge_registry.py#L28)
- [`_MockStrategy.last_merged_voxels`](../../tests/coordination/test_merge_registry.py#L32)
- [`_MockStrategy.last_merged_cloud`](../../tests/coordination/test_merge_registry.py#L36)
- [`TestRobotMapData`](../../tests/coordination/test_merge_registry.py#L43)
- [`TestRobotMapData.test_construct_with_required_fields`](../../tests/coordination/test_merge_registry.py#L46)
- [`TestMergeResult`](../../tests/coordination/test_merge_registry.py#L63)
- [`TestMergeResult.test_construct_with_required_fields`](../../tests/coordination/test_merge_registry.py#L66)
- [`TestMergeResult.test_metrics_defaults_to_empty_dict`](../../tests/coordination/test_merge_registry.py#L82)
- [`TestMergeProtocol`](../../tests/coordination/test_merge_registry.py#L91)
- [`TestMergeProtocol.test_runtime_checkable`](../../tests/coordination/test_merge_registry.py#L94)
- [`TestMergeProtocol.test_non_conforming_class_fails`](../../tests/coordination/test_merge_registry.py#L117)
- [`TestMergeRegistry`](../../tests/coordination/test_merge_registry.py#L126)
- [`TestMergeRegistry._clear_registry`](../../tests/coordination/test_merge_registry.py#L130)
- [`TestMergeRegistry.test_register_stores_strategy`](../../tests/coordination/test_merge_registry.py#L133)
- [`TestMergeRegistry.test_list_strategies_returns_metadata`](../../tests/coordination/test_merge_registry.py#L140)
- [`TestMergeRegistry.test_create_instantiates_registered_strategy`](../../tests/coordination/test_merge_registry.py#L151)
- [`TestMergeRegistry.test_create_raises_for_unknown_name`](../../tests/coordination/test_merge_registry.py#L157)
- [`TestMergeRegistry.test_get_default_returns_icp_union`](../../tests/coordination/test_merge_registry.py#L161)
- [`TestMergeRegistry.test_clear_empties_registry`](../../tests/coordination/test_merge_registry.py#L164)
- [`TestMergeRegistry.test_decorator_registers_class`](../../tests/coordination/test_merge_registry.py#L170)

### [tests/coordination/test_merge_strategies.py](../../tests/coordination/test_merge_strategies.py)

Owner: [verification](catalogue.md#verification).

- [`_make_robot_data`](../../tests/coordination/test_merge_strategies.py#L13)
- [`_fresh_registry`](../../tests/coordination/test_merge_strategies.py#L30)
- [`TestICPUnionStrategy`](../../tests/coordination/test_merge_strategies.py#L54)
- [`TestICPUnionStrategy.test_registered_in_registry`](../../tests/coordination/test_merge_strategies.py#L57)
- [`TestICPUnionStrategy.test_merge_two_robots_produces_non_empty_voxels`](../../tests/coordination/test_merge_strategies.py#L62)
- [`TestICPUnionStrategy.test_merge_empty_voxels_produces_empty_result`](../../tests/coordination/test_merge_strategies.py#L73)
- [`TestICPUnionStrategy.test_merge_returns_input_poses_unchanged`](../../tests/coordination/test_merge_strategies.py#L92)
- [`TestICPUnionStrategy.test_reset_clears_merged_voxels`](../../tests/coordination/test_merge_strategies.py#L103)
- [`TestMergeOutputCompat`](../../tests/coordination/test_merge_strategies.py#L115)
- [`TestMergeOutputCompat.test_last_merged_voxels_is_ndarray`](../../tests/coordination/test_merge_strategies.py#L118)
- [`TestMergeOutputCompat.test_last_merged_cloud_is_pointcloud`](../../tests/coordination/test_merge_strategies.py#L127)
- [`TestMergeOutputCompat.test_metrics_contains_strategy_name`](../../tests/coordination/test_merge_strategies.py#L136)
- [`_make_robot_data_with_trajectory`](../../tests/coordination/test_merge_strategies.py#L151)
- [`TestOpen3DPGO`](../../tests/coordination/test_merge_strategies.py#L196)
- [`TestOpen3DPGO.test_registered_in_registry`](../../tests/coordination/test_merge_strategies.py#L199)
- [`TestOpen3DPGO.test_merge_two_robots_produces_non_empty_voxels`](../../tests/coordination/test_merge_strategies.py#L204)
- [`TestOpen3DPGO.test_merge_returns_optimized_poses_different_from_input`](../../tests/coordination/test_merge_strategies.py#L217)
- [`TestOpen3DPGO.test_merge_single_robot_returns_data_unchanged`](../../tests/coordination/test_merge_strategies.py#L230)
- [`TestOpen3DPGO.test_reset_clears_state`](../../tests/coordination/test_merge_strategies.py#L238)
- [`TestPGOLoopClosure`](../../tests/coordination/test_merge_strategies.py#L252)
- [`TestPGOLoopClosure.test_overlapping_clouds_detect_loop_closure`](../../tests/coordination/test_merge_strategies.py#L255)
- [`TestLoopClosureFallback`](../../tests/coordination/test_merge_strategies.py#L280)
- [`TestLoopClosureFallback.test_fallback_with_spawn_transforms_uses_relative_transform`](../../tests/coordination/test_merge_strategies.py#L283)
- [`TestLoopClosureFallback.test_fallback_without_spawn_transforms_uses_identity`](../../tests/coordination/test_merge_strategies.py#L307)
- [`_gtsam_available`](../../tests/coordination/test_merge_strategies.py#L336)
- [`TestGTSAMPGO`](../../tests/coordination/test_merge_strategies.py#L346)
- [`TestGTSAMPGO.test_registered_in_registry`](../../tests/coordination/test_merge_strategies.py#L349)
- [`TestGTSAMPGO.test_unavailable_shows_install_hint`](../../tests/coordination/test_merge_strategies.py#L354)
- [`TestGTSAMPGO.test_available_check_reflects_gtsam_import`](../../tests/coordination/test_merge_strategies.py#L368)
- [`TestGTSAMPGO.test_merge_two_robots_produces_non_empty_voxels`](../../tests/coordination/test_merge_strategies.py#L380)
- [`TestGTSAMPGO.test_incremental_isam2_updates`](../../tests/coordination/test_merge_strategies.py#L395)
- [`TestGTSAMPGO.test_reset_clears_isam2_state`](../../tests/coordination/test_merge_strategies.py#L411)
- [`TestGTSAMPGO.test_fallback_with_spawn_transforms`](../../tests/coordination/test_merge_strategies.py#L426)

### [tests/coordination/test_pipeline_builder.py](../../tests/coordination/test_pipeline_builder.py)

Owner: [verification](catalogue.md#verification).

- [`_reset_registries`](../../tests/coordination/test_pipeline_builder.py#L15)
- [`_make_valid_graph`](../../tests/coordination/test_pipeline_builder.py#L30)
- [`test_build_valid_graph`](../../tests/coordination/test_pipeline_builder.py#L68)
- [`test_reject_cycle`](../../tests/coordination/test_pipeline_builder.py#L80)
- [`test_reject_unknown_node`](../../tests/coordination/test_pipeline_builder.py#L107)
- [`test_reject_unconnected_required`](../../tests/coordination/test_pipeline_builder.py#L142)
- [`test_parameter_node_override`](../../tests/coordination/test_pipeline_builder.py#L170)
- [`test_node_catalog`](../../tests/coordination/test_pipeline_builder.py#L218)

### [tests/coordination/test_pipeline_builder_perception.py](../../tests/coordination/test_pipeline_builder_perception.py)

Owner: [verification](catalogue.md#verification).

- [`_populate_registries`](../../tests/coordination/test_pipeline_builder_perception.py#L12)
- [`_perception_graph`](../../tests/coordination/test_pipeline_builder_perception.py#L38)
- [`test_pipeline_builder_populates_perception_fields`](../../tests/coordination/test_pipeline_builder_perception.py#L63)
- [`test_missing_perception_nodes_fall_back_to_defaults`](../../tests/coordination/test_pipeline_builder_perception.py#L73)
- [`test_unknown_detector_raises_value_error`](../../tests/coordination/test_pipeline_builder_perception.py#L95)
- [`test_unknown_lifter_raises_value_error`](../../tests/coordination/test_pipeline_builder_perception.py#L114)
- [`test_unknown_tracker_raises_value_error`](../../tests/coordination/test_pipeline_builder_perception.py#L123)
- [`test_node_catalog_lists_perception_entries`](../../tests/coordination/test_pipeline_builder_perception.py#L132)
- [`test_detector_and_detection3d_do_not_alias`](../../tests/coordination/test_pipeline_builder_perception.py#L158)

### [tests/coordination/test_voronoi_partitioner.py](../../tests/coordination/test_voronoi_partitioner.py)

Owner: [verification](catalogue.md#verification).

- [`partitioner`](../../tests/coordination/test_voronoi_partitioner.py#L14)
- [`test_assign_frontiers_near_robot_a`](../../tests/coordination/test_voronoi_partitioner.py#L24)
- [`test_single_robot_owns_all_frontiers`](../../tests/coordination/test_voronoi_partitioner.py#L33)
- [`test_assign_frontiers_near_robot_b`](../../tests/coordination/test_voronoi_partitioner.py#L42)
- [`test_assign_frontiers_on_bisector`](../../tests/coordination/test_voronoi_partitioner.py#L51)
- [`test_assign_frontiers_multiple`](../../tests/coordination/test_voronoi_partitioner.py#L60)
- [`test_score_frontier_with_bias_in_region`](../../tests/coordination/test_voronoi_partitioner.py#L74)
- [`test_score_frontier_with_bias_no_positions`](../../tests/coordination/test_voronoi_partitioner.py#L92)
- [`test_should_repartition_no_frontiers_in_region`](../../tests/coordination/test_voronoi_partitioner.py#L108)
- [`test_should_repartition_has_frontiers_in_region`](../../tests/coordination/test_voronoi_partitioner.py#L118)
- [`test_should_repartition_empty_frontiers`](../../tests/coordination/test_voronoi_partitioner.py#L128)

### [tests/exploration/__init__.py](../../tests/exploration/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/exploration/conditional_bounds.py](../../tests/exploration/conditional_bounds.py)

Owner: [verification](catalogue.md#verification).

- [`supply_test_bounds`](../../tests/exploration/conditional_bounds.py#L12)

### [tests/exploration/skills/__init__.py](../../tests/exploration/skills/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/exploration/skills/test_executor.py](../../tests/exploration/skills/test_executor.py)

Owner: [verification](catalogue.md#verification).

- [`_proposal`](../../tests/exploration/skills/test_executor.py#L10)
- [`_decision`](../../tests/exploration/skills/test_executor.py#L28)
- [`test_executor_returns_none_for_baseline_decision`](../../tests/exploration/skills/test_executor.py#L41)
- [`test_executor_returns_none_for_non_target_required_targetless_skill`](../../tests/exploration/skills/test_executor.py#L52)
- [`test_executor_rejects_targetless_frontier_skill`](../../tests/exploration/skills/test_executor.py#L62)
- [`test_executor_builds_frontier_bias_for_targeted_skill`](../../tests/exploration/skills/test_executor.py#L72)
- [`test_executor_rejects_non_finite_candidates`](../../tests/exploration/skills/test_executor.py#L93)
- [`test_executor_rejects_batched_or_higher_rank_candidates`](../../tests/exploration/skills/test_executor.py#L109)

### [tests/exploration/skills/test_library.py](../../tests/exploration/skills/test_library.py)

Owner: [verification](catalogue.md#verification).

- [`_state`](../../tests/exploration/skills/test_library.py#L7)
- [`test_default_registry_contains_initial_skill_candidates`](../../tests/exploration/skills/test_library.py#L29)
- [`test_default_frontier_state_produces_frontier_proposals`](../../tests/exploration/skills/test_library.py#L44)
- [`test_stuck_state_prioritizes_recovery_proposal`](../../tests/exploration/skills/test_library.py#L56)
- [`test_targetless_proposals_use_none_targets`](../../tests/exploration/skills/test_library.py#L65)
- [`test_targetless_proposals_remain_serializable`](../../tests/exploration/skills/test_library.py#L75)
- [`test_team_skills_require_multi_robot_state`](../../tests/exploration/skills/test_library.py#L85)
- [`test_loop_closure_probe_eligible_when_map_quality_is_low_and_frontiers_exist`](../../tests/exploration/skills/test_library.py#L100)
- [`test_loop_closure_probe_reports_only_no_frontiers_when_map_quality_is_low`](../../tests/exploration/skills/test_library.py#L109)
- [`test_loop_closure_probe_reports_only_map_quality_when_frontiers_exist`](../../tests/exploration/skills/test_library.py#L119)

### [tests/exploration/skills/test_promotion.py](../../tests/exploration/skills/test_promotion.py)

Owner: [verification](catalogue.md#verification).

- [`test_promotion_gate_config_rejects_invalid_thresholds`](../../tests/exploration/skills/test_promotion.py#L18)
- [`test_promotion_passes_on_threshold_equality`](../../tests/exploration/skills/test_promotion.py#L25)
- [`test_promotion_reports_documented_regressions`](../../tests/exploration/skills/test_promotion.py#L74)
- [`test_promotion_passes_when_candidate_improves_without_regressions`](../../tests/exploration/skills/test_promotion.py#L95)
- [`test_promotion_fails_on_safety_regression_even_with_score_gain`](../../tests/exploration/skills/test_promotion.py#L121)
- [`test_promotion_fails_when_switch_rate_regresses`](../../tests/exploration/skills/test_promotion.py#L131)

### [tests/exploration/skills/test_recorder.py](../../tests/exploration/skills/test_recorder.py)

Owner: [verification](catalogue.md#verification).

- [`_state`](../../tests/exploration/skills/test_recorder.py#L12)
- [`_outcome`](../../tests/exploration/skills/test_recorder.py#L27)
- [`test_recorder_creates_decision_and_outcome_trace`](../../tests/exploration/skills/test_recorder.py#L44)
- [`test_recorder_exports_jsonl`](../../tests/exploration/skills/test_recorder.py#L67)
- [`test_recorder_snapshots_mutable_inputs_at_record_time`](../../tests/exploration/skills/test_recorder.py#L85)
- [`test_record_outcome_raises_key_error_for_unknown_trace_id`](../../tests/exploration/skills/test_recorder.py#L125)
- [`test_to_jsonl_rejects_non_finite_numbers`](../../tests/exploration/skills/test_recorder.py#L132)

### [tests/exploration/skills/test_registry.py](../../tests/exploration/skills/test_registry.py)

Owner: [verification](catalogue.md#verification).

- [`_state`](../../tests/exploration/skills/test_registry.py#L9)
- [`_proposal`](../../tests/exploration/skills/test_registry.py#L25)
- [`test_registry_rejects_duplicate_skill_ids`](../../tests/exploration/skills/test_registry.py#L43)
- [`test_registry_collects_only_eligible_proposals`](../../tests/exploration/skills/test_registry.py#L64)
- [`test_contract_validation_requires_text_fields`](../../tests/exploration/skills/test_registry.py#L108)
- [`test_contract_validation_requires_sequence_fields`](../../tests/exploration/skills/test_registry.py#L147)

### [tests/exploration/skills/test_selector.py](../../tests/exploration/skills/test_selector.py)

Owner: [verification](catalogue.md#verification).

- [`_state`](../../tests/exploration/skills/test_selector.py#L10)
- [`_proposal`](../../tests/exploration/skills/test_selector.py#L25)
- [`test_exploration_skill_learning_is_disabled_by_default`](../../tests/exploration/skills/test_selector.py#L50)
- [`test_selector_returns_baseline_when_no_candidates`](../../tests/exploration/skills/test_selector.py#L60)
- [`test_selector_rejects_low_confidence_candidates`](../../tests/exploration/skills/test_selector.py#L71)
- [`test_selector_prefers_stuck_recovery_when_robot_is_stuck`](../../tests/exploration/skills/test_selector.py#L82)
- [`test_selector_scores_gain_cost_and_risk`](../../tests/exploration/skills/test_selector.py#L98)
- [`test_selector_filters_ineligible_gated_proposals`](../../tests/exploration/skills/test_selector.py#L113)
- [`test_selector_degrades_to_baseline_after_repeated_failure`](../../tests/exploration/skills/test_selector.py#L133)
- [`test_selector_respects_minimum_dwell_for_non_safety_switches`](../../tests/exploration/skills/test_selector.py#L144)
- [`test_selector_minimum_dwell_eventually_expires`](../../tests/exploration/skills/test_selector.py#L158)
- [`test_selector_non_safety_stuck_recovery_respects_minimum_dwell`](../../tests/exploration/skills/test_selector.py#L171)
- [`test_selector_safety_reason_code_bypasses_minimum_dwell`](../../tests/exploration/skills/test_selector.py#L185)
- [`test_selector_emergency_reason_code_bypasses_minimum_dwell`](../../tests/exploration/skills/test_selector.py#L200)
- [`test_selector_config_rejects_invalid_values`](../../tests/exploration/skills/test_selector.py#L236)

### [tests/exploration/skills/test_state.py](../../tests/exploration/skills/test_state.py)

Owner: [verification](catalogue.md#verification).

- [`_cluster`](../../tests/exploration/skills/test_state.py#L11)
- [`test_state_encoder_summarizes_frontiers_deterministically`](../../tests/exploration/skills/test_state.py#L19)
- [`test_state_encoder_handles_no_frontiers`](../../tests/exploration/skills/test_state.py#L46)
- [`test_state_encoder_preserves_optional_health_fields`](../../tests/exploration/skills/test_state.py#L67)
- [`test_state_encoder_rejects_invalid_counter_inputs`](../../tests/exploration/skills/test_state.py#L102)

### [tests/exploration/skills/test_types.py](../../tests/exploration/skills/test_types.py)

Owner: [verification](catalogue.md#verification).

- [`test_skill_state_serializes_to_plain_dict`](../../tests/exploration/skills/test_types.py#L17)
- [`test_skill_state_rejects_invalid_bounds`](../../tests/exploration/skills/test_types.py#L54)
- [`test_skill_state_rejects_string_termination_values`](../../tests/exploration/skills/test_types.py#L80)
- [`test_skill_proposal_contains_audit_fields`](../../tests/exploration/skills/test_types.py#L97)
- [`test_skill_proposal_serializes_targetless_proposals`](../../tests/exploration/skills/test_types.py#L122)
- [`test_skill_proposal_rejects_invalid_targets`](../../tests/exploration/skills/test_types.py#L157)
- [`test_skill_proposal_rejects_invalid_bounds`](../../tests/exploration/skills/test_types.py#L180)
- [`test_skill_decision_records_selected_and_rejected_candidates`](../../tests/exploration/skills/test_types.py#L213)
- [`test_outcome_vector_keeps_score_projection_separate`](../../tests/exploration/skills/test_types.py#L250)
- [`test_outcome_vector_rejects_invalid_counts_and_strings`](../../tests/exploration/skills/test_types.py#L270)
- [`test_authority_enum_prevents_low_level_control_authority`](../../tests/exploration/skills/test_types.py#L298)
- [`test_parameter_profile_detaches_mutable_mapping_inputs`](../../tests/exploration/skills/test_types.py#L307)
- [`test_parameter_profile_to_dict_returns_detached_nested_values`](../../tests/exploration/skills/test_types.py#L317)

### [tests/exploration/test_articulated_envelope.py](../../tests/exploration/test_articulated_envelope.py)

Owner: [verification](catalogue.md#verification).

- [`model`](../../tests/exploration/test_articulated_envelope.py#L21)
- [`test_continuous_articulated_bound_includes_all_collision_primitives`](../../tests/exploration/test_articulated_envelope.py#L25)
- [`test_unrestricted_calibration_covers_soft_limit_overshoot_and_changed_gait`](../../tests/exploration/test_articulated_envelope.py#L37)
- [`test_analytic_extrema_bound_dense_independent_rotation_samples`](../../tests/exploration/test_articulated_envelope.py#L53)
- [`test_certificate_bounds_compiled_forward_kinematics_over_gait_and_attitudes`](../../tests/exploration/test_articulated_envelope.py#L63)
- [`test_certificate_covers_knee_interval_endpoints_and_independent_joint_extremes`](../../tests/exploration/test_articulated_envelope.py#L93)
- [`test_geometry_changes_cannot_silently_reuse_certificate`](../../tests/exploration/test_articulated_envelope.py#L108)
- [`test_more_extended_knee_has_actual_counterexample_outside_declared_range`](../../tests/exploration/test_articulated_envelope.py#L124)
- [`test_nominal_radius_alone_misses_real_calf_geometry_even_when_standing`](../../tests/exploration/test_articulated_envelope.py#L137)
- [`test_fixed_camera_calibration_recovers_same_body_origin_used_by_geometry`](../../tests/exploration/test_articulated_envelope.py#L156)

### [tests/exploration/test_bounded_recovery.py](../../tests/exploration/test_bounded_recovery.py)

Owner: [verification](catalogue.md#verification).

- [`fixture`](../../tests/exploration/test_bounded_recovery.py#L16)
- [`tick`](../../tests/exploration/test_bounded_recovery.py#L37)
- [`test_true_trap_stays_stopped_and_finishes_with_reason`](../../tests/exploration/test_bounded_recovery.py#L41)
- [`test_repeated_execution_rejection_has_bounded_planning`](../../tests/exploration/test_bounded_recovery.py#L56)
- [`test_recoverable_planning_blockage_requires_observed_motion`](../../tests/exploration/test_bounded_recovery.py#L71)
- [`test_accepted_recovery_without_pose_progress_is_not_success`](../../tests/exploration/test_bounded_recovery.py#L93)
- [`test_failed_robot_does_not_stop_productive_teammate`](../../tests/exploration/test_bounded_recovery.py#L102)
- [`test_recovery_rechecks_changed_obstacles_and_never_reuses_preview`](../../tests/exploration/test_bounded_recovery.py#L114)
- [`test_recoverable_observed_space_blockage_with_real_planner`](../../tests/exploration/test_bounded_recovery.py#L131)
- [`test_blocked_start_can_replan_after_fresh_free_space_observations`](../../tests/exploration/test_bounded_recovery.py#L151)
- [`test_unknown_cells_are_not_a_shortcut_in_exploration_routes`](../../tests/exploration/test_bounded_recovery.py#L169)
- [`test_preview_preserves_pose_and_gait_history`](../../tests/exploration/test_bounded_recovery.py#L178)
- [`test_blocked_deadline_counts_waiting_and_recovery_time`](../../tests/exploration/test_bounded_recovery.py#L194)
- [`test_wrong_way_recovery_motion_is_not_progress`](../../tests/exploration/test_bounded_recovery.py#L210)
- [`test_turning_drift_cannot_reset_budget_or_count_toward_later_walking`](../../tests/exploration/test_bounded_recovery.py#L219)
- [`test_route_replacement_preserves_only_accepted_walking_progress`](../../tests/exploration/test_bounded_recovery.py#L234)

### [tests/exploration/test_bounded_recovery_physics.py](../../tests/exploration/test_bounded_recovery_physics.py)

Owner: [verification](catalogue.md#verification).

- [`test_physical_blockage_recovery_or_explicit_trap`](../../tests/exploration/test_bounded_recovery_physics.py#L28)

### [tests/exploration/test_camera_clearance.py](../../tests/exploration/test_camera_clearance.py)

Owner: [verification](catalogue.md#verification).

- [`grid`](../../tests/exploration/test_camera_clearance.py#L11)
- [`test_envelope_contains_camera_standoff_at_every_heading_and_body_tilt`](../../tests/exploration/test_camera_clearance.py#L16)
- [`test_near_column_goal_is_rejected_and_radius_change_invalidates_cached_cost`](../../tests/exploration/test_camera_clearance.py#L29)
- [`test_diagonal_gap_is_not_reachable_or_plannable`](../../tests/exploration/test_camera_clearance.py#L47)
- [`test_smoothing_cannot_cut_through_obstacle_or_clearance_zone`](../../tests/exploration/test_camera_clearance.py#L56)
- [`test_segment_boundary_and_out_of_bounds_are_not_clamped_clear`](../../tests/exploration/test_camera_clearance.py#L71)
- [`test_segment_clearance_is_checked_between_points_inside_a_passable_cell`](../../tests/exploration/test_camera_clearance.py#L78)
- [`test_invalid_clearance_is_rejected`](../../tests/exploration/test_camera_clearance.py#L91)
- [`test_corner_segments_use_one_raster_allowance`](../../tests/exploration/test_camera_clearance.py#L99)
- [`test_safe_segment_in_touched_inflated_cell_is_not_double_inflated`](../../tests/exploration/test_camera_clearance.py#L116)
- [`test_narrow_corridor_reachability_planning_and_segment_checks_agree`](../../tests/exploration/test_camera_clearance.py#L136)
- [`test_reusing_cells_at_another_resolution_rebuilds_metric_inflation`](../../tests/exploration/test_camera_clearance.py#L157)

### [tests/exploration/test_costmap.py](../../tests/exploration/test_costmap.py)

Owner: [verification](catalogue.md#verification).

- [`TestBuildCostmap`](../../tests/exploration/test_costmap.py#L24)
- [`TestBuildCostmap.test_inflation_radius_covers_obstacle_neighbors`](../../tests/exploration/test_costmap.py#L27)
- [`TestBuildCostmap.test_free_cells_far_from_obstacles_remain_navigable`](../../tests/exploration/test_costmap.py#L49)
- [`TestBuildCostmap.test_larger_inflation_radius`](../../tests/exploration/test_costmap.py#L68)
- [`TestBuildCostmap.test_edge_cells_at_grid_boundary`](../../tests/exploration/test_costmap.py#L84)
- [`TestBuildCostmap.test_obstacle_at_last_row_col`](../../tests/exploration/test_costmap.py#L100)
- [`TestBuildCostmap.test_all_free_grid_has_no_obstacle_inflation`](../../tests/exploration/test_costmap.py#L111)
- [`TestBuildCostmap.test_output_dtype_is_float32`](../../tests/exploration/test_costmap.py#L121)
- [`TestBuildCostmap.test_unknown_cells_treated_as_free`](../../tests/exploration/test_costmap.py#L130)

### [tests/exploration/test_coverage_tracker.py](../../tests/exploration/test_coverage_tracker.py)

Owner: [verification](catalogue.md#verification).

- [`TestExplorationConfig`](../../tests/exploration/test_coverage_tracker.py#L14)
- [`TestExplorationConfig.test_default_values`](../../tests/exploration/test_coverage_tracker.py#L17)
- [`TestExplorationConfig.test_custom_values`](../../tests/exploration/test_coverage_tracker.py#L32)
- [`TestCoverageTracker`](../../tests/exploration/test_coverage_tracker.py#L38)
- [`TestCoverageTracker.test_initial_coverage_zero`](../../tests/exploration/test_coverage_tracker.py#L41)
- [`TestCoverageTracker.test_coverage_increases`](../../tests/exploration/test_coverage_tracker.py#L49)
- [`TestCoverageTracker.test_frontier_exhaustion_ratio`](../../tests/exploration/test_coverage_tracker.py#L67)
- [`TestCoverageTracker.test_bbox_coverage_secondary_metric`](../../tests/exploration/test_coverage_tracker.py#L85)
- [`TestCoverageTracker.test_log_records_history`](../../tests/exploration/test_coverage_tracker.py#L102)
- [`TestCoverageTracker.test_result_returns_exploration_result`](../../tests/exploration/test_coverage_tracker.py#L113)
- [`TestCoverageTracker.test_result_empty_history`](../../tests/exploration/test_coverage_tracker.py#L133)
- [`TestCoverageTracker.test_zero_initial_frontiers`](../../tests/exploration/test_coverage_tracker.py#L143)

### [tests/exploration/test_evaluation_episode.py](../../tests/exploration/test_evaluation_episode.py)

Owner: [verification](catalogue.md#verification).

- [`episode`](../../tests/exploration/test_evaluation_episode.py#L19)
- [`run_episode`](../../tests/exploration/test_evaluation_episode.py#L27)
- [`test_collector_attachment_and_episode_order_preserve_commands_and_motion`](../../tests/exploration/test_evaluation_episode.py#L34)
- [`test_frontier_route_previews_and_trace_are_observer_invariant`](../../tests/exploration/test_evaluation_episode.py#L67)
- [`test_default_uncertainty_stop_and_body_trace_are_observer_invariant`](../../tests/exploration/test_evaluation_episode.py#L108)
- [`test_dashboard_cloud_setting_cannot_change_evaluation_maps`](../../tests/exploration/test_evaluation_episode.py#L126)
- [`test_inserted_scene_preserves_environment_geometry`](../../tests/exploration/test_evaluation_episode.py#L145)
- [`test_go2_catalog_distinguishes_feet_calf_and_base_collision_shapes`](../../tests/exploration/test_evaluation_episode.py#L157)
- [`test_resolved_heading_and_capture_pose_match_current_physics`](../../tests/exploration/test_evaluation_episode.py#L174)
- [`test_zero_initial_corridor_coverage_is_explained_by_independent_wall_rays`](../../tests/exploration/test_evaluation_episode.py#L190)
- [`test_recovery_streams_are_owned_and_turn_duration_uses_simulated_time`](../../tests/exploration/test_evaluation_episode.py#L218)
- [`test_control_exception_is_an_absorbing_algorithm_outcome`](../../tests/exploration/test_evaluation_episode.py#L233)
- [`test_global_exhaustion_freezes_observations_before_further_motion`](../../tests/exploration/test_evaluation_episode.py#L249)
- [`test_backend_loss_is_explicit_and_does_not_advance_physics`](../../tests/exploration/test_evaluation_episode.py#L262)
- [`test_renderer_failure_closes_partial_startup`](../../tests/exploration/test_evaluation_episode.py#L275)
- [`test_unexpected_runtime_error_is_invalid_and_closes_everything`](../../tests/exploration/test_evaluation_episode.py#L295)
- [`test_disabled_robot_stays_stopped_while_survivor_continues`](../../tests/exploration/test_evaluation_episode.py#L306)
- [`test_navigation_failure_is_local_and_teammate_reaches_horizon`](../../tests/exploration/test_evaluation_episode.py#L320)
- [`test_recovery_time_uses_shared_physics_clock_and_horizon`](../../tests/exploration/test_evaluation_episode.py#L335)
- [`test_all_navigation_failures_are_reported_as_failure_not_exhaustion`](../../tests/exploration/test_evaluation_episode.py#L352)
- [`test_cleanup_continues_after_a_resource_fails`](../../tests/exploration/test_evaluation_episode.py#L362)
- [`test_fractional_sensor_horizon_is_rejected_and_closed`](../../tests/exploration/test_evaluation_episode.py#L380)
- [`test_contact_observer_failure_retains_prior_samples_and_detaches_on_close`](../../tests/exploration/test_evaluation_episode.py#L388)

### [tests/exploration/test_evaluation_scenarios.py](../../tests/exploration/test_evaluation_scenarios.py)

Owner: [verification](catalogue.md#verification).

- [`scenarios`](../../tests/exploration/test_evaluation_scenarios.py#L27)
- [`_pose`](../../tests/exploration/test_evaluation_scenarios.py#L31)
- [`_copy_fixture`](../../tests/exploration/test_evaluation_scenarios.py#L35)
- [`test_reference_area_matches_hand_calculation_at_two_resolutions`](../../tests/exploration/test_evaluation_scenarios.py#L50)
- [`test_doors_connect_all_four_rooms_and_preserve_clearance`](../../tests/exploration/test_evaluation_scenarios.py#L62)
- [`test_disconnected_clear_spawn_is_rejected`](../../tests/exploration/test_evaluation_scenarios.py#L75)
- [`test_empty_reference_fails_before_an_episode`](../../tests/exploration/test_evaluation_scenarios.py#L85)
- [`test_invalid_reference_resolution_is_rejected`](../../tests/exploration/test_evaluation_scenarios.py#L93)
- [`test_invalid_seed_is_rejected`](../../tests/exploration/test_evaluation_scenarios.py#L99)
- [`test_samples_are_paired_reproducible_and_do_not_change_denominator`](../../tests/exploration/test_evaluation_scenarios.py#L104)
- [`test_sampling_does_not_consume_global_numpy_rng`](../../tests/exploration/test_evaluation_scenarios.py#L120)
- [`test_invalid_spawn_pairs_are_rejected`](../../tests/exploration/test_evaluation_scenarios.py#L141)
- [`test_invalid_metadata_fails_on_load`](../../tests/exploration/test_evaluation_scenarios.py#L154)
- [`test_mjcf_geometry_must_match_the_independent_reference`](../../tests/exploration/test_evaluation_scenarios.py#L164)
- [`test_scene_and_metadata_hashes_track_input_changes`](../../tests/exploration/test_evaluation_scenarios.py#L186)
- [`test_unknown_scenario_cannot_escape_asset_directory`](../../tests/exploration/test_evaluation_scenarios.py#L203)
- [`test_clearance_envelope_contains_rotating_go2_body`](../../tests/exploration/test_evaluation_scenarios.py#L208)
- [`test_all_spawn_headings_can_see_floor_through_the_go2_camera`](../../tests/exploration/test_evaluation_scenarios.py#L216)

### [tests/exploration/test_executable_routes.py](../../tests/exploration/test_executable_routes.py)

Owner: [verification](catalogue.md#verification).

- [`settled`](../../tests/exploration/test_executable_routes.py#L18)
- [`test_frozen_rejected_turn_selects_later_executable_reverse_route`](../../tests/exploration/test_executable_routes.py#L26)
- [`test_reverse_runner_aligns_rear_and_moves_toward_goal`](../../tests/exploration/test_executable_routes.py#L56)
- [`test_forecast_isolation_includes_runner_pose_gait_and_settling_history`](../../tests/exploration/test_executable_routes.py#L65)
- [`test_preview_preserves_live_input_rejections`](../../tests/exploration/test_executable_routes.py#L89)
- [`test_clear_first_command_is_not_enough_when_translation_crosses_unknown`](../../tests/exploration/test_executable_routes.py#L96)
- [`test_recovery_endpoint_can_enable_checked_navigation`](../../tests/exploration/test_executable_routes.py#L108)
- [`test_nearby_frontier_requires_translation_before_arrival`](../../tests/exploration/test_executable_routes.py#L123)

### [tests/exploration/test_exploration_loop.py](../../tests/exploration/test_exploration_loop.py)

Owner: [verification](catalogue.md#verification).

- [`isolate_goal_and_recovery_proposals`](../../tests/exploration/test_exploration_loop.py#L24)
- [`test_reacquired_floor_removes_stale_raw_observations_but_keeps_low_obstacle`](../../tests/exploration/test_exploration_loop.py#L43)
- [`_make_sensor_frame`](../../tests/exploration/test_exploration_loop.py#L68)
- [`MockBridge`](../../tests/exploration/test_exploration_loop.py#L81)
- [`MockBridge.__init__`](../../tests/exploration/test_exploration_loop.py#L84)
- [`MockBridge.start`](../../tests/exploration/test_exploration_loop.py#L90)
- [`MockBridge.step`](../../tests/exploration/test_exploration_loop.py#L96)
- [`MockBridge.set_velocity`](../../tests/exploration/test_exploration_loop.py#L103)
- [`MockBridge.stop`](../../tests/exploration/test_exploration_loop.py#L106)
- [`MockBridge.step_count`](../../tests/exploration/test_exploration_loop.py#L110)
- [`MockSLAM`](../../tests/exploration/test_exploration_loop.py#L114)
- [`MockSLAM.__init__`](../../tests/exploration/test_exploration_loop.py#L117)
- [`MockSLAM.process_frame`](../../tests/exploration/test_exploration_loop.py#L121)
- [`MockSLAM.get_global_cloud`](../../tests/exploration/test_exploration_loop.py#L134)
- [`MockSLAM.get_poses`](../../tests/exploration/test_exploration_loop.py#L140)
- [`MockSLAM.num_frames_processed`](../../tests/exploration/test_exploration_loop.py#L144)
- [`MockOctoMap`](../../tests/exploration/test_exploration_loop.py#L148)
- [`MockOctoMap.__init__`](../../tests/exploration/test_exploration_loop.py#L151)
- [`MockOctoMap.insert_scan`](../../tests/exploration/test_exploration_loop.py#L155)
- [`MockOctoMap.remove_plane_inliers`](../../tests/exploration/test_exploration_loop.py#L159)
- [`MockOctoMap.get_occupied_voxels`](../../tests/exploration/test_exploration_loop.py#L162)
- [`MockOctoMap.num_occupied`](../../tests/exploration/test_exploration_loop.py#L167)
- [`_make_cluster`](../../tests/exploration/test_exploration_loop.py#L171)
- [`policy_test_grid`](../../tests/exploration/test_exploration_loop.py#L181)
- [`test_failed_cell_does_not_discard_other_cells_of_the_same_cluster`](../../tests/exploration/test_exploration_loop.py#L189)
- [`test_already_reached_frontier_cells_cannot_reinstall_completed_paths`](../../tests/exploration/test_exploration_loop.py#L205)
- [`test_navigation_uses_estimated_body_pose_while_mapping_keeps_camera_origin`](../../tests/exploration/test_exploration_loop.py#L227)
- [`test_failed_rescan_discards_route_and_stays_idle_until_success`](../../tests/exploration/test_exploration_loop.py#L261)
- [`test_initial_scan_failure_stops_bootstrap_and_explicit_target_can_resume`](../../tests/exploration/test_exploration_loop.py#L313)
- [`test_scan_exception_cannot_leave_an_executable_route`](../../tests/exploration/test_exploration_loop.py#L329)
- [`test_coordinator_keeps_exhausted_robot_idle_while_teammate_moves`](../../tests/exploration/test_exploration_loop.py#L353)
- [`test_recovery_does_not_accumulate_another_stuck_timeout`](../../tests/exploration/test_exploration_loop.py#L417)
- [`test_sensor_clock_must_advance_even_without_explicit_frame_dt`](../../tests/exploration/test_exploration_loop.py#L438)
- [`TestExplorationLoop`](../../tests/exploration/test_exploration_loop.py#L451)
- [`TestExplorationLoop._make_config`](../../tests/exploration/test_exploration_loop.py#L454)
- [`TestExplorationLoop.test_termination_no_frontiers`](../../tests/exploration/test_exploration_loop.py#L466)
- [`TestExplorationLoop.test_skip_unreachable`](../../tests/exploration/test_exploration_loop.py#L493)
- [`TestExplorationLoop.test_all_unreachable`](../../tests/exploration/test_exploration_loop.py#L542)
- [`TestExplorationLoop.test_max_steps`](../../tests/exploration/test_exploration_loop.py#L563)
- [`TestExplorationLoop.test_stuck_detection`](../../tests/exploration/test_exploration_loop.py#L586)
- [`TestExplorationLoop.test_coverage_logged`](../../tests/exploration/test_exploration_loop.py#L614)
- [`TestExplorationLoop.test_result_type`](../../tests/exploration/test_exploration_loop.py#L636)
- [`test_skill_learning_disabled_preserves_baseline_score_fn`](../../tests/exploration/test_exploration_loop.py#L654)
- [`test_skill_learning_enabled_records_decision_trace`](../../tests/exploration/test_exploration_loop.py#L686)
- [`test_skill_learning_shadow_mode_records_without_changing_baseline_bias`](../../tests/exploration/test_exploration_loop.py#L715)
- [`test_skill_learning_enabled_no_frontiers_records_baseline_outcome`](../../tests/exploration/test_exploration_loop.py#L755)
- [`test_skill_learning_enabled_unreachable_frontier_records_failure_outcome`](../../tests/exploration/test_exploration_loop.py#L784)
- [`TestStuckRecovery`](../../tests/exploration/test_exploration_loop.py#L819)
- [`TestStuckRecovery.test_stuck_recovery_triggers`](../../tests/exploration/test_exploration_loop.py#L822)
- [`TestStuckRecovery.test_stuck_recovery_completes`](../../tests/exploration/test_exploration_loop.py#L864)
- [`TestStuckRecovery.test_stuck_recovery_randomizes_direction`](../../tests/exploration/test_exploration_loop.py#L887)

### [tests/exploration/test_exploration_video.py](../../tests/exploration/test_exploration_video.py)

Owner: [verification](catalogue.md#verification).

- [`history`](../../tests/exploration/test_exploration_video.py#L15)
- [`FakeBridge`](../../tests/exploration/test_exploration_video.py#L27)
- [`FakeBridge.__init__`](../../tests/exploration/test_exploration_video.py#L28)
- [`FakeBridge.set_command`](../../tests/exploration/test_exploration_video.py#L32)
- [`FakeBridge.step`](../../tests/exploration/test_exploration_video.py#L35)
- [`FakeBridge.get_body_position`](../../tests/exploration/test_exploration_video.py#L38)
- [`test_terminal_command_does_not_add_a_physics_interval`](../../tests/exploration/test_exploration_video.py#L42)
- [`test_divergent_replay_is_rejected_including_initial_state`](../../tests/exploration/test_exploration_video.py#L54)
- [`test_misaligned_timestamps_are_rejected`](../../tests/exploration/test_exploration_video.py#L62)
- [`test_horizon_without_terminal_command_is_accepted`](../../tests/exploration/test_exploration_video.py#L69)
- [`test_failure_before_first_physics_step_has_a_renderable_recorded_frame`](../../tests/exploration/test_exploration_video.py#L75)
- [`test_video_sampling_includes_terminal_state_without_looking_ahead`](../../tests/exploration/test_exploration_video.py#L94)
- [`test_invalid_playback_speed_is_rejected`](../../tests/exploration/test_exploration_video.py#L106)
- [`test_top_camera_is_orthographic_and_fits_the_room`](../../tests/exploration/test_exploration_video.py#L111)

### [tests/exploration/test_explore_mode.py](../../tests/exploration/test_explore_mode.py)

Owner: [verification](catalogue.md#verification).

- [`mock_intrinsics`](../../tests/exploration/test_explore_mode.py#L37)
- [`TestExploreModeParsing`](../../tests/exploration/test_explore_mode.py#L48)
- [`TestExploreModeParsing.test_explore_mode_parse_args`](../../tests/exploration/test_explore_mode.py#L51)
- [`TestExploreModeParsing.test_explore_rescan_distance_arg`](../../tests/exploration/test_explore_mode.py#L64)
- [`TestExplorationLoopIntegration`](../../tests/exploration/test_explore_mode.py#L80)
- [`TestExplorationLoopIntegration.test_uncertainty_failure_ends_loop_before_frontier_warmup`](../../tests/exploration/test_explore_mode.py#L83)
- [`TestExplorationLoopIntegration.test_uncertified_icp_cloud_does_not_populate_navigation_map`](../../tests/exploration/test_explore_mode.py#L116)
- [`TestExplorationLoopIntegration.test_exploration_result_has_valid_fields`](../../tests/exploration/test_explore_mode.py#L144)
- [`TestRunExploreModeFunction`](../../tests/exploration/test_explore_mode.py#L174)
- [`TestRunExploreModeFunction.test_run_explore_mode_exists`](../../tests/exploration/test_explore_mode.py#L177)

### [tests/exploration/test_floor_diagnosis.py](../../tests/exploration/test_floor_diagnosis.py)

Owner: [verification](catalogue.md#verification).

- [`test_floor_diagnostic_undoes_pose_error_and_preserves_inputs`](../../tests/exploration/test_floor_diagnosis.py#L9)

### [tests/exploration/test_floor_filter.py](../../tests/exploration/test_floor_filter.py)

Owner: [verification](catalogue.md#verification).

- [`plane`](../../tests/exploration/test_floor_filter.py#L10)
- [`test_floor_removed_before_pose_errors_spread_it_across_height_bins`](../../tests/exploration/test_floor_filter.py#L16)
- [`test_floor_need_not_be_largest_height_bin_or_majority_surface`](../../tests/exploration/test_floor_filter.py#L32)
- [`test_missing_floor_raised_surface_and_wall_are_not_erased`](../../tests/exploration/test_floor_filter.py#L42)
- [`test_floor_classification_is_independent_of_point_order`](../../tests/exploration/test_floor_filter.py#L46)
- [`test_observed_floor_creates_free_space_but_does_not_erase_low_obstacle`](../../tests/exploration/test_floor_filter.py#L54)
- [`test_projection_does_not_erase_a_dominant_obstacle_layer`](../../tests/exploration/test_floor_filter.py#L64)
- [`test_projection_and_world_queries_use_the_same_cell_convention`](../../tests/exploration/test_floor_filter.py#L70)
- [`test_real_depth_preserves_six_centimeter_obstacle`](../../tests/exploration/test_floor_filter.py#L77)
- [`test_rendered_column_edges_do_not_displace_supported_floor`](../../tests/exploration/test_floor_filter.py#L104)

### [tests/exploration/test_floor_tracker.py](../../tests/exploration/test_floor_tracker.py)

Owner: [verification](catalogue.md#verification).

- [`floor_patch`](../../tests/exploration/test_floor_tracker.py#L9)
- [`test_established_floor_survives_gait_height_changes_and_narrow_support`](../../tests/exploration/test_floor_tracker.py#L14)
- [`test_sparse_or_raised_initial_view_cannot_establish_a_floor`](../../tests/exploration/test_floor_tracker.py#L28)
- [`test_dominant_raised_plane_cannot_replace_tracked_floor`](../../tests/exploration/test_floor_tracker.py#L37)
- [`test_floor_history_is_per_robot_and_has_no_global_height_oracle`](../../tests/exploration/test_floor_tracker.py#L47)
- [`test_late_floor_acquisition_removes_raw_floor_but_preserves_shared_voxel_obstacle`](../../tests/exploration/test_floor_tracker.py#L58)
- [`test_stateless_detector_still_rejects_unverified_low_camera_view`](../../tests/exploration/test_floor_tracker.py#L70)
- [`test_fresh_broad_floor_recovers_from_attitude_drift_without_erasing_raised_plane`](../../tests/exploration/test_floor_tracker.py#L75)
- [`test_camera_height_change_cannot_promote_a_competing_raised_plane`](../../tests/exploration/test_floor_tracker.py#L90)
- [`test_gait_dip_cannot_replace_strong_floor_with_a_weaker_tilted_obstacle`](../../tests/exploration/test_floor_tracker.py#L103)
- [`test_rendered_initial_plane_does_not_tilt_into_distant_low_obstacles`](../../tests/exploration/test_floor_tracker.py#L123)

### [tests/exploration/test_frontier_detector.py](../../tests/exploration/test_frontier_detector.py)

Owner: [verification](catalogue.md#verification).

- [`_make_grid`](../../tests/exploration/test_frontier_detector.py#L14)
- [`TestFrontierDetector`](../../tests/exploration/test_frontier_detector.py#L26)
- [`TestFrontierDetector.test_empty_voxels`](../../tests/exploration/test_frontier_detector.py#L29)
- [`TestFrontierDetector.test_all_unknown_no_frontiers`](../../tests/exploration/test_frontier_detector.py#L36)
- [`TestFrontierDetector.test_all_free_no_frontiers`](../../tests/exploration/test_frontier_detector.py#L43)
- [`TestFrontierDetector.test_free_unknown_boundary`](../../tests/exploration/test_frontier_detector.py#L50)
- [`TestFrontierDetector.test_occupied_not_frontier`](../../tests/exploration/test_frontier_detector.py#L64)
- [`TestFrontierDetector.test_free_next_to_occupied_not_frontier`](../../tests/exploration/test_frontier_detector.py#L74)
- [`TestFrontierDetector.test_min_cluster_filter`](../../tests/exploration/test_frontier_detector.py#L83)
- [`TestFrontierDetector.test_two_separate_frontiers`](../../tests/exploration/test_frontier_detector.py#L93)
- [`TestFrontierDetector.test_frontier_cluster_types`](../../tests/exploration/test_frontier_detector.py#L104)

### [tests/exploration/test_frontier_navigation.py](../../tests/exploration/test_frontier_navigation.py)

Owner: [verification](catalogue.md#verification).

- [`ring`](../../tests/exploration/test_frontier_navigation.py#L11)
- [`test_occupied_centroid_does_not_discard_reachable_ring`](../../tests/exploration/test_frontier_navigation.py#L22)
- [`test_inflated_and_disconnected_members_are_not_targets`](../../tests/exploration/test_frontier_navigation.py#L33)
- [`test_candidate_order_is_stable_when_cluster_members_are_reordered`](../../tests/exploration/test_frontier_navigation.py#L48)
- [`test_updated_grid_invalidates_cached_clearance`](../../tests/exploration/test_frontier_navigation.py#L57)

### [tests/exploration/test_goal_selector.py](../../tests/exploration/test_goal_selector.py)

Owner: [verification](catalogue.md#verification).

- [`_make_cluster`](../../tests/exploration/test_goal_selector.py#L14)
- [`_make_pose`](../../tests/exploration/test_goal_selector.py#L21)
- [`TestGoalSelector`](../../tests/exploration/test_goal_selector.py#L28)
- [`TestGoalSelector.test_empty_returns_none`](../../tests/exploration/test_goal_selector.py#L31)
- [`TestGoalSelector.test_single_cluster`](../../tests/exploration/test_goal_selector.py#L38)
- [`TestGoalSelector.test_nearest_strategy`](../../tests/exploration/test_goal_selector.py#L47)
- [`TestGoalSelector.test_largest_strategy`](../../tests/exploration/test_goal_selector.py#L58)
- [`TestGoalSelector.test_returns_float64_array`](../../tests/exploration/test_goal_selector.py#L69)

### [tests/exploration/test_motion_clearance_integration.py](../../tests/exploration/test_motion_clearance_integration.py)

Owner: [verification](catalogue.md#verification).

- [`frame`](../../tests/exploration/test_motion_clearance_integration.py#L14)
- [`test_every_exploration_motion_path_uses_estimated_pose_and_guard`](../../tests/exploration/test_motion_clearance_integration.py#L23)
- [`test_missing_calibration_does_not_fall_back_to_unsafe_nominal_radius`](../../tests/exploration/test_motion_clearance_integration.py#L48)
- [`test_moving_teammate_is_not_stopped_by_another_robots_guard`](../../tests/exploration/test_motion_clearance_integration.py#L56)

### [tests/exploration/test_path_planner.py](../../tests/exploration/test_path_planner.py)

Owner: [verification](catalogue.md#verification).

- [`test_observed_only_routes_reject_unknown_shortcuts_and_smoothing`](../../tests/exploration/test_path_planner.py#L21)
- [`test_blocked_start_classification_does_not_assume_physical_presence_is_safe`](../../tests/exploration/test_path_planner.py#L35)
- [`test_obstacles_cannot_create_free_space`](../../tests/exploration/test_path_planner.py#L46)
- [`test_observed_floor_does_not_expand_into_unobserved_cells`](../../tests/exploration/test_path_planner.py#L52)
- [`test_trajectory_support_preserves_obstacles_and_has_bounded_extent`](../../tests/exploration/test_path_planner.py#L59)
- [`test_enclosed_observed_patch_retains_a_reachable_frontier`](../../tests/exploration/test_path_planner.py#L67)
- [`test_smoothed_short_path_keeps_goal_outside_arrival_radius`](../../tests/exploration/test_path_planner.py#L85)
- [`TestOccupancyGrid2D`](../../tests/exploration/test_path_planner.py#L103)
- [`TestOccupancyGrid2D.test_empty_voxels_produce_small_grid`](../../tests/exploration/test_path_planner.py#L106)
- [`TestOccupancyGrid2D.test_single_row_projects_occupied`](../../tests/exploration/test_path_planner.py#L113)
- [`TestOccupancyGrid2D.test_voxels_outside_z_range_excluded`](../../tests/exploration/test_path_planner.py#L128)
- [`TestOccupancyGrid2D.test_grid_has_correct_properties`](../../tests/exploration/test_path_planner.py#L141)
- [`TestOccupancyGrid2D.test_world_to_grid_round_trip`](../../tests/exploration/test_path_planner.py#L157)
- [`TestOccupancyGrid2D.test_is_free`](../../tests/exploration/test_path_planner.py#L176)
- [`_make_free_grid`](../../tests/exploration/test_path_planner.py#L193)
- [`_make_walled_grid`](../../tests/exploration/test_path_planner.py#L205)
- [`TestPathPlanner`](../../tests/exploration/test_path_planner.py#L221)
- [`TestPathPlanner.test_path_free_grid`](../../tests/exploration/test_path_planner.py#L224)
- [`TestPathPlanner.test_path_blocked`](../../tests/exploration/test_path_planner.py#L239)
- [`TestPathPlanner.test_path_through_gap`](../../tests/exploration/test_path_planner.py#L254)
- [`TestPathPlanner.test_start_equals_goal`](../../tests/exploration/test_path_planner.py#L266)
- [`TestPathPlanner.test_waypoints_are_world_coordinates`](../../tests/exploration/test_path_planner.py#L277)
- [`TestPathPlanner.test_start_on_occupied_finds_path`](../../tests/exploration/test_path_planner.py#L293)

### [tests/exploration/test_planning_diagnosis.py](../../tests/exploration/test_planning_diagnosis.py)

Owner: [verification](catalogue.md#verification).

- [`test_terminal_diagnosis_distinguishes_trapped_start_from_missing_frontiers`](../../tests/exploration/test_planning_diagnosis.py#L14)
- [`test_terminal_diagnosis_reports_cluster_filter_and_no_frontiers`](../../tests/exploration/test_planning_diagnosis.py#L32)
- [`test_ring_frontier_has_reachable_cells_despite_occupied_centroid`](../../tests/exploration/test_planning_diagnosis.py#L44)

### [tests/exploration/test_pose_map_replay.py](../../tests/exploration/test_pose_map_replay.py)

Owner: [verification](catalogue.md#verification).

- [`frozen`](../../tests/exploration/test_pose_map_replay.py#L16)
- [`test_frozen_translation_error_does_not_become_floor_error`](../../tests/exploration/test_pose_map_replay.py#L24)
- [`test_frozen_narrow_view_and_low_obstacles_expose_classification_separately`](../../tests/exploration/test_pose_map_replay.py#L33)
- [`test_frozen_map_history_remains_wrong_after_current_pose_recovers`](../../tests/exploration/test_pose_map_replay.py#L48)
- [`test_archive_roundtrip_is_detached_lossless_and_checks_integrity`](../../tests/exploration/test_pose_map_replay.py#L56)
- [`test_pose_correction_preserves_inputs_and_uses_full_rotation`](../../tests/exploration/test_pose_map_replay.py#L77)
- [`test_partial_archive_keeps_flushed_and_pending_frames`](../../tests/exploration/test_pose_map_replay.py#L90)
- [`test_recording_leaves_real_episode_commands_and_body_trace_unchanged`](../../tests/exploration/test_pose_map_replay.py#L100)

### [tests/exploration/test_pose_support_integration.py](../../tests/exploration/test_pose_support_integration.py)

Owner: [verification](catalogue.md#verification).

- [`setup_loop`](../../tests/exploration/test_pose_support_integration.py#L16)
- [`certificate`](../../tests/exploration/test_pose_support_integration.py#L36)
- [`test_pose_history_loss_stops_only_affected_robot_and_cannot_be_reset_by_goal`](../../tests/exploration/test_pose_support_integration.py#L42)
- [`test_required_but_missing_support_blocks_motion_and_map`](../../tests/exploration/test_pose_support_integration.py#L68)
- [`test_stale_support_blocks_without_mutating_map`](../../tests/exploration/test_pose_support_integration.py#L78)

### [tests/exploration/test_pose_uncertainty.py](../../tests/exploration/test_pose_uncertainty.py)

Owner: [verification](catalogue.md#verification).

- [`check`](../../tests/exploration/test_pose_uncertainty.py#L13)
- [`test_missing_empirical_and_malformed_bounds_cannot_authorize`](../../tests/exploration/test_pose_uncertainty.py#L37)
- [`test_bad_observation_geometry_cannot_bypass_range_check`](../../tests/exploration/test_pose_uncertainty.py#L45)
- [`test_translation_budget_counts_current_pose_and_map_together_in_3d`](../../tests/exploration/test_pose_uncertainty.py#L49)
- [`test_sensor_error_and_body_trajectory_are_part_of_map_allowance`](../../tests/exploration/test_pose_uncertainty.py#L56)
- [`test_attitude_range_amplification_and_nonzero_camera_origin`](../../tests/exploration/test_pose_uncertainty.py#L64)
- [`test_placement_formula_encloses_independent_transforms_and_is_tight`](../../tests/exploration/test_pose_uncertainty.py#L75)
- [`test_old_map_allowance_survives_smaller_current_error_and_frame_reset`](../../tests/exploration/test_pose_uncertainty.py#L87)
- [`test_stopping_path_and_preview_use_real_observation_anchor`](../../tests/exploration/test_pose_uncertainty.py#L99)
- [`test_full_rank_consumer_stops_map_floor_and_trajectory_when_uncertainty_absent`](../../tests/exploration/test_pose_uncertainty.py#L120)
- [`test_goal_cannot_erase_accumulated_allowance_and_teammate_can_continue`](../../tests/exploration/test_pose_uncertainty.py#L140)
- [`test_full_rank_frozen_biased_scan_has_good_fitness_and_wrong_absolute_pose`](../../tests/exploration/test_pose_uncertainty.py#L168)

### [tests/exploration/test_progress_monitor.py](../../tests/exploration/test_progress_monitor.py)

Owner: [verification](catalogue.md#verification).

- [`pose`](../../tests/exploration/test_progress_monitor.py#L12)
- [`test_slow_continuous_walking_does_not_trigger_recovery`](../../tests/exploration/test_progress_monitor.py#L21)
- [`test_blocked_robot_triggers_at_two_seconds_despite_vertical_motion`](../../tests/exploration/test_progress_monitor.py#L29)
- [`test_idle_and_mode_changes_get_fresh_windows`](../../tests/exploration/test_progress_monitor.py#L36)
- [`test_turning_progress_wraps_yaw_but_does_not_mask_blocked_translation`](../../tests/exploration/test_progress_monitor.py#L49)
- [`test_small_oscillations_do_not_accumulate_into_progress`](../../tests/exploration/test_progress_monitor.py#L60)
- [`test_recovery_displacement_and_turn_are_bounded_at_all_cadences`](../../tests/exploration/test_progress_monitor.py#L68)
- [`test_invalid_time_parameters_are_rejected`](../../tests/exploration/test_progress_monitor.py#L89)

### [tests/exploration/test_recovery_retry_budget.py](../../tests/exploration/test_recovery_retry_budget.py)

Owner: [verification](catalogue.md#verification).

- [`test_replan_budget_reserves_a_route_check_after_each_recovery`](../../tests/exploration/test_recovery_retry_budget.py#L10)

### [tests/exploration/test_trace_comparison.py](../../tests/exploration/test_trace_comparison.py)

Owner: [verification](catalogue.md#verification).

- [`trace`](../../tests/exploration/test_trace_comparison.py#L11)
- [`test_collector_and_wall_time_differences_do_not_change_control_comparison`](../../tests/exploration/test_trace_comparison.py#L24)
- [`test_tiny_numeric_difference_is_reported_without_tolerance`](../../tests/exploration/test_trace_comparison.py#L32)
- [`test_missing_tail_and_different_seed_are_reported`](../../tests/exploration/test_trace_comparison.py#L44)
- [`test_matching_algorithm_failures_are_repeatable_but_reported_as_failures`](../../tests/exploration/test_trace_comparison.py#L54)
- [`test_load_accepts_smoke_and_diagnosis_exports`](../../tests/exploration/test_trace_comparison.py#L63)
- [`test_load_rejects_unusable_traces`](../../tests/exploration/test_trace_comparison.py#L71)

### [tests/exploration/test_uncertainty_audit.py](../../tests/exploration/test_uncertainty_audit.py)

Owner: [verification](catalogue.md#verification).

- [`test_audit_separates_height_attitude_range_and_actual_placement`](../../tests/exploration/test_uncertainty_audit.py#L10)
- [`test_availability_replay_never_scores_missing_bounds_as_zero_exceedances`](../../tests/exploration/test_uncertainty_audit.py#L26)
- [`test_empty_all_stop_archive_still_reports_observation_availability`](../../tests/exploration/test_uncertainty_audit.py#L43)

### [tests/exploration/test_validation_video_workflow.py](../../tests/exploration/test_validation_video_workflow.py)

Owner: [verification](catalogue.md#verification).

- [`test_recorded_outcome_is_rendered_before_completion`](../../tests/exploration/test_validation_video_workflow.py#L13)
- [`test_video_failure_preserves_diagnosis_and_records_incomplete_attempt`](../../tests/exploration/test_validation_video_workflow.py#L33)
- [`test_existing_attempt_is_not_overwritten`](../../tests/exploration/test_validation_video_workflow.py#L48)
- [`test_diagnostic_error_preserves_raw_contact_history`](../../tests/exploration/test_validation_video_workflow.py#L57)

### [tests/fixtures/__init__.py](../../tests/fixtures/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/fixtures/executable_routes/source.json](../../tests/fixtures/executable_routes/source.json)

Owner: [verification](catalogue.md#verification).


### [tests/fixtures/generate_yolo_regression_fixture.py](../../tests/fixtures/generate_yolo_regression_fixture.py)

Owner: [verification](catalogue.md#verification).

- [`_generate_frame`](../../tests/fixtures/generate_yolo_regression_fixture.py#L69)
- [`_verify_yolo_detects_objects`](../../tests/fixtures/generate_yolo_regression_fixture.py#L103)
- [`main`](../../tests/fixtures/generate_yolo_regression_fixture.py#L134)

### [tests/integration/__init__.py](../../tests/integration/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/integration/test_boxer_crash_fallback.py](../../tests/integration/test_boxer_crash_fallback.py)

Owner: [verification](catalogue.md#verification).

- [`FakeStreamingViz`](../../tests/integration/test_boxer_crash_fallback.py#L60)
- [`FakeStreamingViz.__init__`](../../tests/integration/test_boxer_crash_fallback.py#L69)
- [`test_kill_nine_triggers_fallback_within_5s`](../../tests/integration/test_boxer_crash_fallback.py#L74)

### [tests/integration/test_bytetrack_e2e.py](../../tests/integration/test_bytetrack_e2e.py)

Owner: [verification](catalogue.md#verification).

- [`_populate_registries`](../../tests/integration/test_bytetrack_e2e.py#L22)
- [`_baseline_graph`](../../tests/integration/test_bytetrack_e2e.py#L46)
- [`app_with_pool`](../../tests/integration/test_bytetrack_e2e.py#L71)
- [`test_tracker_change_triggers_hot_apply_swap_tracker`](../../tests/integration/test_bytetrack_e2e.py#L87)
- [`test_tracker_swap_failure_returns_400`](../../tests/integration/test_bytetrack_e2e.py#L123)

### [tests/integration/test_detections_export.py](../../tests/integration/test_detections_export.py)

Owner: [verification](catalogue.md#verification).

- [`_mk_obb`](../../tests/integration/test_detections_export.py#L38)
- [`app_with_streaming_viz`](../../tests/integration/test_detections_export.py#L56)
- [`test_endpoint_returns_404_when_no_session`](../../tests/integration/test_detections_export.py#L83)
- [`test_endpoint_streams_ndjson_and_round_trips`](../../tests/integration/test_detections_export.py#L94)
- [`test_endpoint_content_disposition_has_session_id`](../../tests/integration/test_detections_export.py#L141)

### [tests/integration/test_download_models.py](../../tests/integration/test_download_models.py)

Owner: [verification](catalogue.md#verification).

- [`test_download_rtdetrv2`](../../tests/integration/test_download_models.py#L26)
- [`test_setup_boxer_idempotent`](../../tests/integration/test_download_models.py#L38)
- [`test_sha256_manifest_verification`](../../tests/integration/test_download_models.py#L67)
- [`test_rollback_on_partial_failure`](../../tests/integration/test_download_models.py#L85)

### [tests/integration/test_gt_extractor_attach.py](../../tests/integration/test_gt_extractor_attach.py)

Owner: [verification](catalogue.md#verification).

- [`test_scene_office1_gt_mapping_resolves`](../../tests/integration/test_gt_extractor_attach.py#L24)
- [`test_streaming_viz_attach_gt_extractor_end_to_end`](../../tests/integration/test_gt_extractor_attach.py#L64)

### [tests/integration/test_multi_mode.py](../../tests/integration/test_multi_mode.py)

Owner: [verification](catalogue.md#verification).

- [`_make_mock_transport_cls`](../../tests/integration/test_multi_mode.py#L25)
- [`viz_setup`](../../tests/integration/test_multi_mode.py#L33)
- [`no_viz_setup`](../../tests/integration/test_multi_mode.py#L70)
- [`test_coordinator_calls_viz_update`](../../tests/integration/test_multi_mode.py#L102)
- [`test_viz_update_receives_correct_keys`](../../tests/integration/test_multi_mode.py#L111)
- [`test_robot_data_has_required_fields`](../../tests/integration/test_multi_mode.py#L127)
- [`test_coordinator_without_viz`](../../tests/integration/test_multi_mode.py#L148)
- [`test_viz_update_interval`](../../tests/integration/test_multi_mode.py#L156)

### [tests/integration/test_multi_robot_integration.py](../../tests/integration/test_multi_robot_integration.py)

Owner: [verification](catalogue.md#verification).

- [`multi_robot_setup`](../../tests/integration/test_multi_robot_integration.py#L25)
- [`test_coordinator_runs_without_crash`](../../tests/integration/test_multi_robot_integration.py#L63)
- [`test_incremental_merge_during_exploration`](../../tests/integration/test_multi_robot_integration.py#L72)
- [`test_two_robots_independent_data`](../../tests/integration/test_multi_robot_integration.py#L80)
- [`test_merged_voxels_from_both_robots`](../../tests/integration/test_multi_robot_integration.py#L89)

### [tests/integration/test_obb_mujoco_scene.py](../../tests/integration/test_obb_mujoco_scene.py)

Owner: [verification](catalogue.md#verification).

- [`_build_pose_from_mujoco_camera`](../../tests/integration/test_obb_mujoco_scene.py#L32)
- [`mujoco_scene`](../../tests/integration/test_obb_mujoco_scene.py#L45)
- [`sensor_frame_from_scene`](../../tests/integration/test_obb_mujoco_scene.py#L58)
- [`_pipeline_detect_and_lift`](../../tests/integration/test_obb_mujoco_scene.py#L81)
- [`test_rotated_chair_yaw_and_center_within_tolerance`](../../tests/integration/test_obb_mujoco_scene.py#L124)
- [`test_obb_to_wire_from_wire_roundtrip`](../../tests/integration/test_obb_mujoco_scene.py#L170)
- [`test_fallback_does_not_fire_on_dense_chair_frustum`](../../tests/integration/test_obb_mujoco_scene.py#L188)

### [tests/integration/test_offline_boot.py](../../tests/integration/test_offline_boot.py)

Owner: [verification](catalogue.md#verification).

- [`test_all_backends_boot_with_hf_hub_offline`](../../tests/integration/test_offline_boot.py#L51)

### [tests/integration/test_perception_rgbd_end_to_end.py](../../tests/integration/test_perception_rgbd_end_to_end.py)

Owner: [verification](catalogue.md#verification).

- [`test_perception_rgbd_preset_end_to_end_emits_detections`](../../tests/integration/test_perception_rgbd_end_to_end.py#L19)

### [tests/integration/test_pipeline_apply_hot.py](../../tests/integration/test_pipeline_apply_hot.py)

Owner: [verification](catalogue.md#verification).

- [`_populate_registries`](../../tests/integration/test_pipeline_apply_hot.py#L28)
- [`app_with_pool`](../../tests/integration/test_pipeline_apply_hot.py#L67)
- [`_baseline_graph`](../../tests/integration/test_pipeline_apply_hot.py#L83)
- [`test_apply_baseline_sets_last_applied_config`](../../tests/integration/test_pipeline_apply_hot.py#L107)
- [`test_detector_backend_change_triggers_hot_apply`](../../tests/integration/test_pipeline_apply_hot.py#L120)
- [`test_topology_change_triggers_restart`](../../tests/integration/test_pipeline_apply_hot.py#L152)
- [`test_slam_backend_change_triggers_restart`](../../tests/integration/test_pipeline_apply_hot.py#L175)
- [`test_hot_apply_updates_last_applied_config`](../../tests/integration/test_pipeline_apply_hot.py#L196)
- [`test_hot_apply_swap_backend_failure_returns_400`](../../tests/integration/test_pipeline_apply_hot.py#L214)

### [tests/integration/test_pool_end_to_end.py](../../tests/integration/test_pool_end_to_end.py)

Owner: [verification](catalogue.md#verification).

- [`_clean_registries`](../../tests/integration/test_pool_end_to_end.py#L42)
- [`fixture_frame`](../../tests/integration/test_pool_end_to_end.py#L65)
- [`_sort_key`](../../tests/integration/test_pool_end_to_end.py#L80)
- [`test_pool_submit_latest_matches_direct_backend`](../../tests/integration/test_pool_end_to_end.py#L93)
- [`test_pool_latest_carries_envelope_pose_and_timestamp`](../../tests/integration/test_pool_end_to_end.py#L203)

### [tests/integration/test_rss_smoke_backends.py](../../tests/integration/test_rss_smoke_backends.py)

Owner: [verification](catalogue.md#verification).

- [`_rtdetrv2_artifact_present`](../../tests/integration/test_rss_smoke_backends.py#L45)
- [`_boxer_ready`](../../tests/integration/test_rss_smoke_backends.py#L50)
- [`fixture_frame`](../../tests/integration/test_rss_smoke_backends.py#L66)
- [`test_rss_growth_capped`](../../tests/integration/test_rss_smoke_backends.py#L126)

### [tests/locomotion/__init__.py](../../tests/locomotion/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/locomotion/test_argus_go2_env_action_modes.py](../../tests/locomotion/test_argus_go2_env_action_modes.py)

Owner: [verification](catalogue.md#verification).

- [`test_env_action_space_shape_follows_configured_action_mode`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L42)
- [`test_env_step_uses_one_public_api_and_reports_reproducibility_info`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L51)
- [`test_env_joint_position_config_selects_twelve_value_action_space`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L67)
- [`test_env_residual_baseline_config_selects_twelve_value_action_space`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L75)
- [`test_joint_position_step_applies_scheduled_command_after_start_time`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L83)
- [`test_env_rejects_invalid_actions_before_state_advances`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L112)
- [`test_env_rejects_invalid_non_velocity_action_after_schedule_advances_without_state_change`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L130)
- [`test_velocity_command_action_space_shape_and_bounds`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L150)
- [`test_joint_position_action_space_shape_and_bounds`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L159)
- [`test_residual_baseline_action_space_shape_and_bounds`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L202)
- [`test_velocity_command_decode_uses_trot_gait_controller`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L211)
- [`test_joint_position_decode_passes_through_caller_values`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L223)
- [`test_residual_baseline_decode_adds_clipped_residual_to_baseline`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L236)
- [`test_residual_baseline_decode_clips_residual_before_adding_baseline`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L261)
- [`test_decode_rejects_wrong_action_shape`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L292)
- [`test_decode_rejects_nan_action_values`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L301)
- [`test_decode_rejects_out_of_bounds_action_values`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L318)
- [`test_unknown_action_mode_lists_available_modes`](../../tests/locomotion/test_argus_go2_env_action_modes.py#L325)

### [tests/locomotion/test_argus_go2_env_contract.py](../../tests/locomotion/test_argus_go2_env_contract.py)

Owner: [verification](catalogue.md#verification).

- [`_skip_if_mujoco_python_unsupported`](../../tests/locomotion/test_argus_go2_env_contract.py#L17)
- [`_FakeCtrl`](../../tests/locomotion/test_argus_go2_env_contract.py#L26)
- [`_FakeCtrl.__init__`](../../tests/locomotion/test_argus_go2_env_contract.py#L27)
- [`_FakeCtrl.shape`](../../tests/locomotion/test_argus_go2_env_contract.py#L31)
- [`_FakeCtrl.__getitem__`](../../tests/locomotion/test_argus_go2_env_contract.py#L34)
- [`_FakeCtrl.__setitem__`](../../tests/locomotion/test_argus_go2_env_contract.py#L37)
- [`_FakeCtrl.copy`](../../tests/locomotion/test_argus_go2_env_contract.py#L43)
- [`_FakeData`](../../tests/locomotion/test_argus_go2_env_contract.py#L47)
- [`_FakeData.__init__`](../../tests/locomotion/test_argus_go2_env_contract.py#L48)
- [`_FakeModel`](../../tests/locomotion/test_argus_go2_env_contract.py#L56)
- [`test_import_argus_go2_env_contract_types`](../../tests/locomotion/test_argus_go2_env_contract.py#L64)
- [`test_default_config_uses_flat_ground_velocity_command`](../../tests/locomotion/test_argus_go2_env_contract.py#L70)
- [`test_unknown_controller_id_fails_during_env_construction`](../../tests/locomotion/test_argus_go2_env_contract.py#L80)
- [`test_default_model_dir_resolves_from_package_independent_of_cwd`](../../tests/locomotion/test_argus_go2_env_contract.py#L90)
- [`test_default_env_exposes_observation_and_action_spaces`](../../tests/locomotion/test_argus_go2_env_contract.py#L101)
- [`test_reset_returns_observation_and_info`](../../tests/locomotion/test_argus_go2_env_contract.py#L112)
- [`test_controller_metadata_reset_and_step_surface_covers_phase2_decisions`](../../tests/locomotion/test_argus_go2_env_contract.py#L144)
- [`test_step_returns_gymnasium_five_tuple`](../../tests/locomotion/test_argus_go2_env_contract.py#L163)
- [`test_same_seed_reset_reproduces_first_nonzero_action`](../../tests/locomotion/test_argus_go2_env_contract.py#L187)
- [`test_reset_can_initialize_and_close_mujoco_for_each_named_scenario`](../../tests/locomotion/test_argus_go2_env_contract.py#L204)
- [`test_step_advances_mujoco_sim_time_when_integration_available`](../../tests/locomotion/test_argus_go2_env_contract.py#L224)
- [`test_argus_go2_env_info_exposes_current_command_from_schedule_transition`](../../tests/locomotion/test_argus_go2_env_contract.py#L240)
- [`test_reset_rebuilds_mujoco_model_for_new_randomized_terrain_sample`](../../tests/locomotion/test_argus_go2_env_contract.py#L265)
- [`test_step_decodes_action_writes_ctrl_and_calls_mj_step_configured_count`](../../tests/locomotion/test_argus_go2_env_contract.py#L299)
- [`test_velocity_command_step_dispatches_controller_preserving_yaw_rate_and_writes_before_mj_step`](../../tests/locomotion/test_argus_go2_env_contract.py#L321)
- [`test_velocity_command_step_dispatch_uses_schedule_current_command_after_transition`](../../tests/locomotion/test_argus_go2_env_contract.py#L366)
- [`test_push_disturbance_applies_xfrc_applied_deterministically_then_clears`](../../tests/locomotion/test_argus_go2_env_contract.py#L412)
- [`test_reset_writes_spawn_position_yaw_quat_qpos_3_7_and_standing_pose`](../../tests/locomotion/test_argus_go2_env_contract.py#L442)

### [tests/locomotion/test_argus_go2_env_determinism.py](../../tests/locomotion/test_argus_go2_env_determinism.py)

Owner: [verification](catalogue.md#verification).

- [`_reset_metadata`](../../tests/locomotion/test_argus_go2_env_determinism.py#L14)
- [`test_rough_heightfield_same_seed_reproduces_reset_metadata`](../../tests/locomotion/test_argus_go2_env_determinism.py#L23)
- [`test_rough_heightfield_different_seed_changes_sampled_parameters`](../../tests/locomotion/test_argus_go2_env_determinism.py#L30)
- [`test_push_disturbance_same_seed_reproduces_reset_metadata`](../../tests/locomotion/test_argus_go2_env_determinism.py#L37)
- [`test_push_disturbance_different_seed_changes_disturbance_schedule`](../../tests/locomotion/test_argus_go2_env_determinism.py#L44)
- [`test_step_info_preserves_reset_sample_metadata_until_next_reset`](../../tests/locomotion/test_argus_go2_env_determinism.py#L51)

### [tests/locomotion/test_argus_go2_env_metrics.py](../../tests/locomotion/test_argus_go2_env_metrics.py)

Owner: [verification](catalogue.md#verification).

- [`_FakeCtrl`](../../tests/locomotion/test_argus_go2_env_metrics.py#L15)
- [`_FakeCtrl.__init__`](../../tests/locomotion/test_argus_go2_env_metrics.py#L16)
- [`_FakeCtrl.shape`](../../tests/locomotion/test_argus_go2_env_metrics.py#L20)
- [`_FakeCtrl.__getitem__`](../../tests/locomotion/test_argus_go2_env_metrics.py#L23)
- [`_FakeCtrl.__setitem__`](../../tests/locomotion/test_argus_go2_env_metrics.py#L26)
- [`_FakeCtrl.copy`](../../tests/locomotion/test_argus_go2_env_metrics.py#L32)
- [`_FakeContact`](../../tests/locomotion/test_argus_go2_env_metrics.py#L36)
- [`_FakeContact.__init__`](../../tests/locomotion/test_argus_go2_env_metrics.py#L37)
- [`_FakeData`](../../tests/locomotion/test_argus_go2_env_metrics.py#L42)
- [`_FakeData.__init__`](../../tests/locomotion/test_argus_go2_env_metrics.py#L43)
- [`_FakeModel`](../../tests/locomotion/test_argus_go2_env_metrics.py#L64)
- [`_set_yaw`](../../tests/locomotion/test_argus_go2_env_metrics.py#L72)
- [`_make_env`](../../tests/locomotion/test_argus_go2_env_metrics.py#L76)
- [`_step_once`](../../tests/locomotion/test_argus_go2_env_metrics.py#L86)
- [`test_step_info_contains_nested_locomotion_metrics`](../../tests/locomotion/test_argus_go2_env_metrics.py#L91)
- [`test_failure_threshold_sets_terminated_true`](../../tests/locomotion/test_argus_go2_env_metrics.py#L122)
- [`test_terminal_or_truncated_step_contains_episode_summary`](../../tests/locomotion/test_argus_go2_env_metrics.py#L145)
- [`test_zero_command_standing_does_not_terminate_progress_stalled`](../../tests/locomotion/test_argus_go2_env_metrics.py#L171)
- [`test_reset_starts_fresh_episode_metrics_without_clearing_baseline`](../../tests/locomotion/test_argus_go2_env_metrics.py#L204)
- [`test_metrics_record_validated_control_target_not_raw_velocity_action`](../../tests/locomotion/test_argus_go2_env_metrics.py#L234)
- [`test_measured_command_tracking_uses_world_pose_deltas_and_wrapped_yaw`](../../tests/locomotion/test_argus_go2_env_metrics.py#L258)
- [`test_last_locomotion_metrics_summary_survives_reset_until_next_completion`](../../tests/locomotion/test_argus_go2_env_metrics.py#L286)

### [tests/locomotion/test_argus_go2_env_scenarios.py](../../tests/locomotion/test_argus_go2_env_scenarios.py)

Owner: [verification](catalogue.md#verification).

- [`test_scenario_catalog_contains_required_named_scenarios`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L24)
- [`test_required_scenario_specs_have_expected_capability_flags`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L31)
- [`test_unknown_scenario_raises_with_available_names`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L40)
- [`test_sample_scenario_returns_serializable_metadata_for_required_names`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L54)
- [`test_direct_sampler_applies_flat_ground_defaults`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L65)
- [`test_direct_sampler_applies_low_friction_defaults`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L74)
- [`test_env_reset_selects_scenario_by_config_name`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L84)
- [`test_env_info_returns_defensive_metadata_copies`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L101)
- [`test_build_scenario_xml_returns_parseable_xml_and_assets_for_required_scenarios`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L120)
- [`test_build_scenario_xml_does_not_modify_go2_xml_on_disk`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L131)
- [`test_low_friction_scenario_xml_has_benchmark_floor_friction_starting_with_0_35`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L141)
- [`test_slope_scenario_xml_contains_slope_named_marker`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L151)
- [`test_slope_scenario_xml_uses_slope_without_flat_benchmark_floor`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L160)
- [`test_rough_heightfield_scenario_xml_contains_bounded_heightfield_marker`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L169)
- [`test_rough_heightfield_scenario_xml_uses_heightfield_without_flat_benchmark_floor`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L182)
- [`test_rough_heightfield_sample_contains_nonflat_deterministic_heights`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L191)
- [`test_push_disturbance_is_runtime_metadata_not_xml_force_encoding`](../../tests/locomotion/test_argus_go2_env_scenarios.py#L204)

### [tests/locomotion/test_controller_dispatch.py](../../tests/locomotion/test_controller_dispatch.py)

Owner: [verification](catalogue.md#verification).

- [`FakeData`](../../tests/locomotion/test_controller_dispatch.py#L18)
- [`FakeData.__init__`](../../tests/locomotion/test_controller_dispatch.py#L19)
- [`FakeController`](../../tests/locomotion/test_controller_dispatch.py#L23)
- [`FakeController.__init__`](../../tests/locomotion/test_controller_dispatch.py#L27)
- [`FakeController.reset`](../../tests/locomotion/test_controller_dispatch.py#L31)
- [`FakeController.compute`](../../tests/locomotion/test_controller_dispatch.py#L34)
- [`FakeController.available`](../../tests/locomotion/test_controller_dispatch.py#L47)
- [`test_command_from_velocity_preserves_bridge_defaults`](../../tests/locomotion/test_controller_dispatch.py#L51)
- [`test_command_from_velocity_preserves_metadata_copy`](../../tests/locomotion/test_controller_dispatch.py#L66)
- [`test_apply_controller_target_writes_full_ctrl_slice`](../../tests/locomotion/test_controller_dispatch.py#L74)
- [`test_apply_controller_target_writes_ctrl_indices_only`](../../tests/locomotion/test_controller_dispatch.py#L85)
- [`test_apply_controller_target_rejects_invalid_without_mutating_ctrl`](../../tests/locomotion/test_controller_dispatch.py#L109)
- [`test_apply_controller_target_rejects_wrong_ctrl_indices_count_without_mutating_ctrl`](../../tests/locomotion/test_controller_dispatch.py#L123)
- [`test_apply_controller_target_rejects_bad_ctrl_indices_without_mutating_ctrl`](../../tests/locomotion/test_controller_dispatch.py#L141)
- [`test_dispatch_controller_computes_validates_applies_and_preserves_metadata`](../../tests/locomotion/test_controller_dispatch.py#L153)
- [`test_dispatch_controller_uses_ctrl_indices_for_multi_robot_sink`](../../tests/locomotion/test_controller_dispatch.py#L167)
- [`test_dispatch_controller_rejects_invalid_result_without_mutating_ctrl`](../../tests/locomotion/test_controller_dispatch.py#L185)
- [`test_dispatch_phase2_threat_gate_blocks_non_finite_targets_before_data_ctrl_write`](../../tests/locomotion/test_controller_dispatch.py#L196)

### [tests/locomotion/test_gait_clearance.py](../../tests/locomotion/test_gait_clearance.py)

Owner: [verification](catalogue.md#verification).

- [`walk`](../../tests/locomotion/test_gait_clearance.py#L20)
- [`test_bounded_lift_removes_calf_contacts_without_disabling_forward_motion`](../../tests/locomotion/test_gait_clearance.py#L56)
- [`test_supported_exploration_commands_keep_clearance_and_make_progress`](../../tests/locomotion/test_gait_clearance.py#L69)
- [`test_walk_idle_restart_keeps_calf_clearance`](../../tests/locomotion/test_gait_clearance.py#L81)
- [`test_lift_limit_preserves_continuity_at_swing_stance_boundaries`](../../tests/locomotion/test_gait_clearance.py#L116)

### [tests/locomotion/test_gait_controller.py](../../tests/locomotion/test_gait_controller.py)

Owner: [verification](catalogue.md#verification).

- [`TestComputeOutputShape`](../../tests/locomotion/test_gait_controller.py#L15)
- [`TestComputeOutputShape.test_returns_12_element_array`](../../tests/locomotion/test_gait_controller.py#L18)
- [`TestComputeOutputShape.test_returns_12_elements_with_all_inputs_nonzero`](../../tests/locomotion/test_gait_controller.py#L26)
- [`TestComputeOutputShape.test_returns_12_elements_after_many_steps`](../../tests/locomotion/test_gait_controller.py#L33)
- [`TestStandingPose`](../../tests/locomotion/test_gait_controller.py#L46)
- [`TestStandingPose.test_zero_velocity_returns_standing_angles`](../../tests/locomotion/test_gait_controller.py#L49)
- [`TestStandingPose.test_zero_velocity_does_not_advance_phase`](../../tests/locomotion/test_gait_controller.py#L70)
- [`TestStandingPose.test_idle_after_walking_places_all_feet_in_standing_pose`](../../tests/locomotion/test_gait_controller.py#L78)
- [`TestInputClamping`](../../tests/locomotion/test_gait_controller.py#L92)
- [`TestInputClamping.test_dt_zero_gets_clamped_to_minimum`](../../tests/locomotion/test_gait_controller.py#L95)
- [`TestInputClamping.test_negative_dt_gets_clamped`](../../tests/locomotion/test_gait_controller.py#L103)
- [`TestInputClamping.test_extreme_velocity_gets_clamped`](../../tests/locomotion/test_gait_controller.py#L110)
- [`TestInputClamping.test_extreme_omega_gets_clamped`](../../tests/locomotion/test_gait_controller.py#L119)
- [`TestInputClamping.test_large_dt_gets_clamped`](../../tests/locomotion/test_gait_controller.py#L126)
- [`TestPhaseAdvancement`](../../tests/locomotion/test_gait_controller.py#L140)
- [`TestPhaseAdvancement.test_phase_advances_with_forward_velocity`](../../tests/locomotion/test_gait_controller.py#L143)
- [`TestPhaseAdvancement.test_phase_advances_with_angular_velocity_only`](../../tests/locomotion/test_gait_controller.py#L149)
- [`TestPhaseAdvancement.test_phase_wraps_around`](../../tests/locomotion/test_gait_controller.py#L155)
- [`TestPhaseAdvancement.test_phase_accumulates_proportionally_to_dt`](../../tests/locomotion/test_gait_controller.py#L165)

### [tests/locomotion/test_gait_transitions.py](../../tests/locomotion/test_gait_transitions.py)

Owner: [verification](catalogue.md#verification).

- [`ResetEveryIdleGait`](../../tests/locomotion/test_gait_transitions.py#L19)
- [`ResetEveryIdleGait.__init__`](../../tests/locomotion/test_gait_transitions.py#L21)
- [`instantaneous_gait`](../../tests/locomotion/test_gait_transitions.py#L25)
- [`run_schedule`](../../tests/locomotion/test_gait_transitions.py#L30)
- [`test_turn_to_walk_keeps_calf_clearance`](../../tests/locomotion/test_gait_transitions.py#L79)
- [`test_reduced_sequence_reproduces_original_calf_contact`](../../tests/locomotion/test_gait_transitions.py#L94)
- [`test_constant_commands_keep_existing_targets`](../../tests/locomotion/test_gait_transitions.py#L107)
- [`test_yaw_slew_uses_simulated_time_and_reaches_requested_yaw`](../../tests/locomotion/test_gait_transitions.py#L114)
- [`test_reversal_crossing_zero_keeps_phase_but_idle_stands_and_delays_restart`](../../tests/locomotion/test_gait_transitions.py#L125)
- [`test_restart_wait_counts_simulated_time_and_does_not_extend_itself`](../../tests/locomotion/test_gait_transitions.py#L144)
- [`test_reduced_idle_restart_reproduces_contact_without_settling`](../../tests/locomotion/test_gait_transitions.py#L159)
- [`test_restart_turns_preserve_clearance_and_progress`](../../tests/locomotion/test_gait_transitions.py#L175)
- [`test_invalid_restart_interval_is_rejected`](../../tests/locomotion/test_gait_transitions.py#L187)
- [`test_invalid_yaw_acceleration_is_rejected`](../../tests/locomotion/test_gait_transitions.py#L193)
- [`test_replay_clearance_uses_primitive_extent_above_floor_top`](../../tests/locomotion/test_gait_transitions.py#L208)

### [tests/locomotion/test_locomotion.py](../../tests/locomotion/test_locomotion.py)

Owner: [verification](catalogue.md#verification).

- [`TestPatchActuators`](../../tests/locomotion/test_locomotion.py#L22)
- [`TestPatchActuators.test_patch_actuators_converts_motors`](../../tests/locomotion/test_locomotion.py#L25)
- [`TestPatchActuators.test_patch_gains_by_class`](../../tests/locomotion/test_locomotion.py#L43)
- [`TestPatchActuators.test_ctrlrange_removed`](../../tests/locomotion/test_locomotion.py#L70)
- [`TestPatchActuators.test_original_xml_not_modified`](../../tests/locomotion/test_locomotion.py#L85)
- [`TestPatchActuators.test_joint_names_preserved`](../../tests/locomotion/test_locomotion.py#L100)
- [`TestPatchActuators.test_patched_xml_loads_in_mujoco`](../../tests/locomotion/test_locomotion.py#L120)
- [`TestGaitParams`](../../tests/locomotion/test_locomotion.py#L146)
- [`TestGaitParams.test_defaults`](../../tests/locomotion/test_locomotion.py#L149)
- [`_load_patched_model`](../../tests/locomotion/test_locomotion.py#L169)
- [`TestTrotGaitController`](../../tests/locomotion/test_locomotion.py#L195)
- [`TestTrotGaitController.test_standing_pose_with_zero_velocity`](../../tests/locomotion/test_locomotion.py#L198)
- [`TestTrotGaitController.test_output_within_joint_limits`](../../tests/locomotion/test_locomotion.py#L215)
- [`TestTrotGaitController.test_phase_advances_when_moving`](../../tests/locomotion/test_locomotion.py#L243)
- [`TestTrotGaitController.test_diagonal_pairs_antiphase`](../../tests/locomotion/test_locomotion.py#L259)
- [`TestBridgeGaitParity`](../../tests/locomotion/test_locomotion.py#L293)
- [`TestBridgeGaitParity.test_same_gait_output`](../../tests/locomotion/test_locomotion.py#L296)
- [`TestMuJoCoIntegration`](../../tests/locomotion/test_locomotion.py#L315)
- [`TestMuJoCoIntegration.test_robot_moves_forward`](../../tests/locomotion/test_locomotion.py#L318)
- [`TestMuJoCoIntegration.test_robot_turns`](../../tests/locomotion/test_locomotion.py#L351)
- [`TestMuJoCoIntegration.test_robot_stands_still`](../../tests/locomotion/test_locomotion.py#L394)

### [tests/locomotion/test_locomotion_baseline_regression.py](../../tests/locomotion/test_locomotion_baseline_regression.py)

Owner: [verification](catalogue.md#verification).

- [`_skip_if_mujoco_python_unsupported`](../../tests/locomotion/test_locomotion_baseline_regression.py#L25)
- [`assert_analytical_flat_ground_thresholds`](../../tests/locomotion/test_locomotion_baseline_regression.py#L34)
- [`_coerce_commanded_velocity`](../../tests/locomotion/test_locomotion_baseline_regression.py#L72)
- [`_coerce_float`](../../tests/locomotion/test_locomotion_baseline_regression.py#L80)
- [`_good_row`](../../tests/locomotion/test_locomotion_baseline_regression.py#L85)
- [`_StationaryCommandedEnv`](../../tests/locomotion/test_locomotion_baseline_regression.py#L106)
- [`_StationaryCommandedEnv.__init__`](../../tests/locomotion/test_locomotion_baseline_regression.py#L107)
- [`_StationaryCommandedEnv.reset`](../../tests/locomotion/test_locomotion_baseline_regression.py#L111)
- [`_StationaryCommandedEnv.step`](../../tests/locomotion/test_locomotion_baseline_regression.py#L125)
- [`_StationaryCommandedEnv.close`](../../tests/locomotion/test_locomotion_baseline_regression.py#L154)
- [`test_threshold_helper_accepts_bounded_successful_rows`](../../tests/locomotion/test_locomotion_baseline_regression.py#L158)
- [`test_threshold_helper_rejects_locomotion_failure`](../../tests/locomotion/test_locomotion_baseline_regression.py#L174)
- [`test_threshold_helper_rejects_tracking_degradation`](../../tests/locomotion/test_locomotion_baseline_regression.py#L179)
- [`test_threshold_helper_rejects_zero_distance_for_translational_command`](../../tests/locomotion/test_locomotion_baseline_regression.py#L184)
- [`test_stationary_controller_fails_commanded_locomotion_baseline_gate`](../../tests/locomotion/test_locomotion_baseline_regression.py#L191)
- [`test_threshold_helper_rejects_missing_command_context`](../../tests/locomotion/test_locomotion_baseline_regression.py#L217)
- [`test_threshold_helper_rejects_stability_degradation`](../../tests/locomotion/test_locomotion_baseline_regression.py#L233)
- [`test_threshold_helper_rejects_zeroed_flattened_csv_metrics_even_with_summary_fallback`](../../tests/locomotion/test_locomotion_baseline_regression.py#L238)
- [`test_analytical_trot_flat_ground_fixed_seed_regression`](../../tests/locomotion/test_locomotion_baseline_regression.py#L257)

### [tests/locomotion/test_locomotion_controller_protocol.py](../../tests/locomotion/test_locomotion_controller_protocol.py)

Owner: [verification](catalogue.md#verification).

- [`test_locomotion_command_defaults_and_metadata_are_immutable`](../../tests/locomotion/test_locomotion_controller_protocol.py#L10)
- [`test_locomotion_command_carries_velocity_and_metadata`](../../tests/locomotion/test_locomotion_controller_protocol.py#L21)
- [`test_analytical_trot_controller_matches_locomotion_controller_protocol`](../../tests/locomotion/test_locomotion_controller_protocol.py#L32)
- [`test_analytical_trot_controller_compute_matches_existing_gait_controller`](../../tests/locomotion/test_locomotion_controller_protocol.py#L38)
- [`test_analytical_trot_result_metadata_covers_protocol_decisions`](../../tests/locomotion/test_locomotion_controller_protocol.py#L57)
- [`test_analytical_trot_controller_reset_isolates_state_for_same_command_sequence`](../../tests/locomotion/test_locomotion_controller_protocol.py#L74)
- [`test_controller_result_rejects_non_finite_or_wrong_shape_actions`](../../tests/locomotion/test_locomotion_controller_protocol.py#L92)

### [tests/locomotion/test_locomotion_controller_registry.py](../../tests/locomotion/test_locomotion_controller_registry.py)

Owner: [verification](catalogue.md#verification).

- [`_entry_by_name`](../../tests/locomotion/test_locomotion_controller_registry.py#L37)
- [`_assert_required_capabilities`](../../tests/locomotion/test_locomotion_controller_registry.py#L44)
- [`test_controller_registry_import_does_not_import_heavy_dependencies`](../../tests/locomotion/test_locomotion_controller_registry.py#L52)
- [`test_controller_registry_default_is_analytical_trot`](../../tests/locomotion/test_locomotion_controller_registry.py#L69)
- [`test_controller_registry_unknown_id_lists_available_controllers`](../../tests/locomotion/test_locomotion_controller_registry.py#L75)
- [`test_controller_registry_lists_required_controller_families`](../../tests/locomotion/test_locomotion_controller_registry.py#L88)
- [`test_controller_registry_entries_expose_capabilities_and_parameter_schema`](../../tests/locomotion/test_locomotion_controller_registry.py#L97)
- [`test_controller_registry_analytical_metadata_contains_required_fields`](../../tests/locomotion/test_locomotion_controller_registry.py#L104)
- [`test_controller_registry_placeholder_controllers_are_discoverable_but_unavailable`](../../tests/locomotion/test_locomotion_controller_registry.py#L130)
- [`test_residual_placeholder_advertises_public_residual_baseline_action_mode`](../../tests/locomotion/test_locomotion_controller_registry.py#L146)
- [`test_wbc_placeholder_advertises_deferred_action_contract`](../../tests/locomotion/test_locomotion_controller_registry.py#L158)
- [`test_controller_registry_phase2_requirement_and_decision_coverage_is_explicit`](../../tests/locomotion/test_locomotion_controller_registry.py#L175)

### [tests/locomotion/test_locomotion_evaluation_exports.py](../../tests/locomotion/test_locomotion_evaluation_exports.py)

Owner: [verification](catalogue.md#verification).

- [`_FakeExportEnv`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L26)
- [`_FakeExportEnv.__init__`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L27)
- [`_FakeExportEnv.reset`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L33)
- [`_FakeExportEnv.step`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L48)
- [`_FakeExportEnv.close`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L95)
- [`_factory`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L99)
- [`_single_cell_matrix`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L106)
- [`_read_json`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L116)
- [`test_run_writes_self_contained_locomotion_eval_artifacts`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L120)
- [`test_failed_episode_still_writes_all_artifacts_before_nonzero_exit`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L214)
- [`test_completed_velocity_command_run_records_action_mode_metadata`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L230)
- [`test_rejected_action_mode_writes_no_artifacts`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L259)
- [`test_regenerate_comparison_reads_saved_artifacts_without_env`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L270)
- [`test_csv_string_cells_are_formula_safe`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L289)
- [`test_episode_export_reads_distance_xy_m_from_stability_summary`](../../tests/locomotion/test_locomotion_evaluation_exports.py#L303)

### [tests/locomotion/test_locomotion_evaluation_runner.py](../../tests/locomotion/test_locomotion_evaluation_runner.py)

Owner: [verification](catalogue.md#verification).

- [`_FakeEvaluationEnv`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L18)
- [`_FakeEvaluationEnv.__init__`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L19)
- [`_FakeEvaluationEnv.reset`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L27)
- [`_FakeEvaluationEnv.step`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L48)
- [`_FakeEvaluationEnv.close`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L80)
- [`_fake_env_factory`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L84)
- [`test_validate_matrix_accepts_repeatable_flags_before_simulation`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L91)
- [`test_unknown_controller_fails_before_env_construction`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L125)
- [`test_unavailable_placeholder_controller_fails_before_env_construction`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L140)
- [`test_unknown_scenario_fails_before_env_construction`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L155)
- [`test_unknown_action_mode_fails_before_env_construction`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L170)
- [`test_unsupported_action_modes_fail_before_env_construction`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L191)
- [`test_invalid_seed_values_fail_before_simulation`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L222)
- [`test_non_integer_json_seeds_fail_before_simulation`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L229)
- [`test_oversized_matrix_fails_before_simulation`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L240)
- [`test_runner_uses_scenario_command_schedule_and_records_command_context`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L252)
- [`test_locomotion_failure_returns_nonzero_after_rows_exist`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L277)
- [`test_runner_uses_active_current_command_after_schedule_transition`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L291)
- [`test_runner_records_each_step_commanded_velocity_from_executed_action`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L313)
- [`test_runner_synthesizes_failure_summary_when_matrix_cap_lacks_terminal_summary`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L341)
- [`test_runner_enforces_matrix_max_episode_steps_when_env_never_terminates`](../../tests/locomotion/test_locomotion_evaluation_runner.py#L422)

### [tests/locomotion/test_locomotion_metrics_collector.py](../../tests/locomotion/test_locomotion_metrics_collector.py)

Owner: [verification](catalogue.md#verification).

- [`_record_step`](../../tests/locomotion/test_locomotion_metrics_collector.py#L33)
- [`_assert_finite_payload`](../../tests/locomotion/test_locomotion_metrics_collector.py#L67)
- [`test_records_command_tracking_errors`](../../tests/locomotion/test_locomotion_metrics_collector.py#L81)
- [`test_records_stability_failure_and_distance_before_failure`](../../tests/locomotion/test_locomotion_metrics_collector.py#L104)
- [`test_zero_command_stationary_steps_do_not_progress_stall`](../../tests/locomotion/test_locomotion_metrics_collector.py#L132)
- [`test_yaw_only_stationary_steps_do_not_progress_stall`](../../tests/locomotion/test_locomotion_metrics_collector.py#L155)
- [`test_nonzero_translational_command_still_progress_stalls_when_stationary`](../../tests/locomotion/test_locomotion_metrics_collector.py#L178)
- [`test_progress_stall_does_not_reuse_zero_command_history_after_transition`](../../tests/locomotion/test_locomotion_metrics_collector.py#L201)
- [`test_records_action_quality_metrics`](../../tests/locomotion/test_locomotion_metrics_collector.py#L240)
- [`test_reset_episode_preserves_baseline_snapshot`](../../tests/locomotion/test_locomotion_metrics_collector.py#L301)
- [`test_history_is_bounded_and_payload_is_finite`](../../tests/locomotion/test_locomotion_metrics_collector.py#L314)
- [`test_rejects_malformed_metric_inputs_and_config`](../../tests/locomotion/test_locomotion_metrics_collector.py#L334)
- [`test_phase3_metrics_tests_do_not_encode_deferred_scope_terms`](../../tests/locomotion/test_locomotion_metrics_collector.py#L352)

### [tests/locomotion/test_locomotion_metrics_foot_mapping.py](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py)

Owner: [verification](catalogue.md#verification).

- [`_skip_if_mujoco_python_unsupported`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L26)
- [`_FakeMujoco`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L35)
- [`_FakeMujoco.mjtObj`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L36)
- [`_FakeMujoco.__init__`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L39)
- [`_FakeMujoco.mj_name2id`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L42)
- [`_sample`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L46)
- [`_record_contact_step`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L56)
- [`test_resolves_go2_foot_geom_mapping`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L85)
- [`test_missing_required_foot_name_raises`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L101)
- [`test_duplicate_foot_geom_id_raises`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L109)
- [`test_no_substring_heuristic_fallback`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L117)
- [`test_records_contact_slip_clearance_and_duty_factor`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L126)
- [`test_terrain_height_helper_returns_zero_for_plane_scenarios`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L182)
- [`test_terrain_height_helper_derives_slope_height_from_parameters`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L189)
- [`test_terrain_height_helper_samples_rough_heightfield_data`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L200)
- [`test_contact_terrain_rejects_incomplete_foot_inputs`](../../tests/locomotion/test_locomotion_metrics_foot_mapping.py#L218)

### [tests/mcp/__init__.py](../../tests/mcp/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/mcp/test_mcp_server.py](../../tests/mcp/test_mcp_server.py)

Owner: [verification](catalogue.md#verification).

- [`MockCoordinator`](../../tests/mcp/test_mcp_server.py#L17)
- [`MockCoordinator.__init__`](../../tests/mcp/test_mcp_server.py#L20)
- [`MockCoordinator.handle_command`](../../tests/mcp/test_mcp_server.py#L28)
- [`MockCoordinator.get_robot_status`](../../tests/mcp/test_mcp_server.py#L31)
- [`MockCoordinator.get_robot_coverage`](../../tests/mcp/test_mcp_server.py#L34)
- [`_configure_mcp`](../../tests/mcp/test_mcp_server.py#L39)
- [`_call`](../../tests/mcp/test_mcp_server.py#L54)
- [`TestMCPInitialize`](../../tests/mcp/test_mcp_server.py#L67)
- [`TestMCPInitialize.test_initialize_returns_protocol_version`](../../tests/mcp/test_mcp_server.py#L71)
- [`TestMCPToolsList`](../../tests/mcp/test_mcp_server.py#L82)
- [`TestMCPToolsList.test_tools_list_returns_all_five_tools`](../../tests/mcp/test_mcp_server.py#L86)
- [`TestMCPToolsCall`](../../tests/mcp/test_mcp_server.py#L100)
- [`TestMCPToolsCall.test_get_status_returns_robot_positions`](../../tests/mcp/test_mcp_server.py#L104)
- [`TestMCPToolsCall.test_send_command_dispatches_to_coordinator`](../../tests/mcp/test_mcp_server.py#L123)
- [`TestMCPToolsCall.test_unknown_tool_returns_error`](../../tests/mcp/test_mcp_server.py#L140)
- [`TestMCPToolsCall.test_get_coverage_returns_per_robot_data`](../../tests/mcp/test_mcp_server.py#L154)
- [`TestMCPToolsCall.test_get_detections_no_detector`](../../tests/mcp/test_mcp_server.py#L170)
- [`TestMCPToolsCall.test_get_scene_description_no_describer`](../../tests/mcp/test_mcp_server.py#L183)
- [`TestMCPMalformedRequest`](../../tests/mcp/test_mcp_server.py#L197)
- [`TestMCPMalformedRequest.test_malformed_json_returns_parse_error`](../../tests/mcp/test_mcp_server.py#L201)
- [`TestMCPMalformedRequest.test_unknown_method_returns_error`](../../tests/mcp/test_mcp_server.py#L212)

### [tests/metrics/__init__.py](../../tests/metrics/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/metrics/test_contact_metrics.py](../../tests/metrics/test_contact_metrics.py)

Owner: [verification](catalogue.md#verification).

- [`model_and_catalog`](../../tests/metrics/test_contact_metrics.py#L16)
- [`sample`](../../tests/metrics/test_contact_metrics.py#L36)
- [`collector`](../../tests/metrics/test_contact_metrics.py#L41)
- [`record_contact`](../../tests/metrics/test_contact_metrics.py#L45)
- [`test_contact_identity_is_explicit_and_order_independent`](../../tests/metrics/test_contact_metrics.py#L59)
- [`test_support_brush_sustained_contact_and_impact_have_distinct_reports`](../../tests/metrics/test_contact_metrics.py#L78)
- [`test_manifold_points_sum_force_but_do_not_multiply_duration_or_events`](../../tests/metrics/test_contact_metrics.py#L90)
- [`test_debounce_excludes_clear_gaps_from_force_integral_and_touch_duration`](../../tests/metrics/test_contact_metrics.py#L102)
- [`test_censored_brush_is_not_declared_incidental`](../../tests/metrics/test_contact_metrics.py#L120)
- [`test_raw_records_include_support_self_contacts_and_positive_distance_margins`](../../tests/metrics/test_contact_metrics.py#L133)
- [`test_fall_is_a_separate_state_transition_and_preserves_contact_events`](../../tests/metrics/test_contact_metrics.py#L144)
- [`test_invalid_step_does_not_partially_mutate_measurements`](../../tests/metrics/test_contact_metrics.py#L160)
- [`test_finished_collector_cannot_extend_contacts_beyond_termination`](../../tests/metrics/test_contact_metrics.py#L169)
- [`test_invalid_severity_policy_is_rejected`](../../tests/metrics/test_contact_metrics.py#L177)
- [`test_contradictory_thresholds_and_invalid_raw_data_are_rejected`](../../tests/metrics/test_contact_metrics.py#L182)
- [`test_real_solver_forces_are_copied_and_capture_does_not_change_physics`](../../tests/metrics/test_contact_metrics.py#L192)
- [`test_rk4_is_rejected_before_claiming_step_average_forces`](../../tests/metrics/test_contact_metrics.py#L221)
- [`test_real_wall_impact_preserves_geometry_and_measures_force`](../../tests/metrics/test_contact_metrics.py#L228)

### [tests/metrics/test_detection_export.py](../../tests/metrics/test_detection_export.py)

Owner: [verification](catalogue.md#verification).

- [`FakeOBB`](../../tests/metrics/test_detection_export.py#L43)
- [`FakeOBB.to_wire`](../../tests/metrics/test_detection_export.py#L46)
- [`test_writer_creates_session_directory`](../../tests/metrics/test_detection_export.py#L63)
- [`test_append_writes_one_line_per_call`](../../tests/metrics/test_detection_export.py#L82)
- [`test_envelope_keys`](../../tests/metrics/test_detection_export.py#L104)
- [`test_rotate_opens_new_file`](../../tests/metrics/test_detection_export.py#L139)
- [`test_round_trip_via_from_wire`](../../tests/metrics/test_detection_export.py#L173)
- [`test_rotate_is_thread_safe`](../../tests/metrics/test_detection_export.py#L214)

### [tests/metrics/test_detection_metrics_tracker.py](../../tests/metrics/test_detection_metrics_tracker.py)

Owner: [verification](catalogue.md#verification).

- [`FakeOBB`](../../tests/metrics/test_detection_metrics_tracker.py#L33)
- [`FakeDetections3D`](../../tests/metrics/test_detection_metrics_tracker.py#L40)
- [`_make_det`](../../tests/metrics/test_detection_metrics_tracker.py#L45)
- [`test_p50_p95_against_known_sequence`](../../tests/metrics/test_detection_metrics_tracker.py#L57)
- [`test_ring_buffer_eviction`](../../tests/metrics/test_detection_metrics_tracker.py#L82)
- [`test_empty_state_no_nan`](../../tests/metrics/test_detection_metrics_tracker.py#L104)
- [`test_nn_jitter_within_gate`](../../tests/metrics/test_detection_metrics_tracker.py#L143)
- [`test_stats_payload_shape`](../../tests/metrics/test_detection_metrics_tracker.py#L190)
- [`test_record_gt_match_accumulates_center_error_and_recall`](../../tests/metrics/test_detection_metrics_tracker.py#L219)
- [`test_reset_gt_clears_only_gt_state`](../../tests/metrics/test_detection_metrics_tracker.py#L243)

### [tests/metrics/test_exploration_coverage.py](../../tests/metrics/test_exploration_coverage.py)

Owner: [verification](catalogue.md#verification).

- [`scene`](../../tests/metrics/test_exploration_coverage.py#L18)
- [`reference`](../../tests/metrics/test_exploration_coverage.py#L28)
- [`observation`](../../tests/metrics/test_exploration_coverage.py#L33)
- [`rendered`](../../tests/metrics/test_exploration_coverage.py#L44)
- [`test_rendered_floor_fully_visible`](../../tests/metrics/test_exploration_coverage.py#L57)
- [`test_rendered_sub_meter_scene`](../../tests/metrics/test_exploration_coverage.py#L61)
- [`test_rendered_occluders_hide_reachable_floor`](../../tests/metrics/test_exploration_coverage.py#L75)
- [`test_oblique_render_matches_floor_despite_pixel_depth_gradient`](../../tests/metrics/test_exploration_coverage.py#L83)
- [`test_rendered_wall_hides_floor_behind_it`](../../tests/metrics/test_exploration_coverage.py#L96)
- [`test_missing_invalid_out_of_range_or_nonfloor_depth_adds_nothing`](../../tests/metrics/test_exploration_coverage.py#L109)
- [`test_out_of_view_behind_camera_and_range`](../../tests/metrics/test_exploration_coverage.py#L113)
- [`test_pixel_support_is_conservative_at_depth_edges`](../../tests/metrics/test_exploration_coverage.py#L119)
- [`test_capture_snapshots_survive_frame_reuse`](../../tests/metrics/test_exploration_coverage.py#L129)
- [`test_invalid_sensor_contract_is_rejected`](../../tests/metrics/test_exploration_coverage.py#L151)
- [`collector`](../../tests/metrics/test_exploration_coverage.py#L156)
- [`test_fixed_horizon_integral_overlap_and_absorbing_failure`](../../tests/metrics/test_exploration_coverage.py#L161)
- [`test_stationary_repeat_and_team_union_do_not_inflate_coverage`](../../tests/metrics/test_exploration_coverage.py#L191)
- [`test_empty_union_is_an_explicit_failure`](../../tests/metrics/test_exploration_coverage.py#L203)
- [`test_no_frontiers_does_not_imply_complete_coverage`](../../tests/metrics/test_exploration_coverage.py#L216)
- [`test_horizon_observations_contribute_zero_auc`](../../tests/metrics/test_exploration_coverage.py#L225)
- [`test_horizon_tolerates_floating_point_tick_roundoff`](../../tests/metrics/test_exploration_coverage.py#L236)
- [`test_one_failed_robot_freezes_while_survivor_continues`](../../tests/metrics/test_exploration_coverage.py#L244)
- [`test_bad_batches_do_not_partially_mutate_metrics`](../../tests/metrics/test_exploration_coverage.py#L259)
- [`test_duplicate_frames_rejected_and_output_arrays_are_detached`](../../tests/metrics/test_exploration_coverage.py#L267)
- [`test_invalid_coverage_config`](../../tests/metrics/test_exploration_coverage.py#L284)

### [tests/metrics/test_exploration_metrics.py](../../tests/metrics/test_exploration_metrics.py)

Owner: [verification](catalogue.md#verification).

- [`states`](../../tests/metrics/test_exploration_metrics.py#L13)
- [`collector`](../../tests/metrics/test_exploration_metrics.py#L17)
- [`test_body_xy_distance_excludes_vertical_motion_and_initial_position`](../../tests/metrics/test_exploration_metrics.py#L21)
- [`test_sustained_contacts_debounce_flicker_and_count_reentry`](../../tests/metrics/test_exploration_metrics.py#L34)
- [`test_robot_pair_order_is_canonical_and_independent_contacts_stay_separate`](../../tests/metrics/test_exploration_metrics.py#L47)
- [`test_fall_recovery_and_goals_are_transitions_not_frame_counts`](../../tests/metrics/test_exploration_metrics.py#L56)
- [`test_initial_failure_is_visible_and_input_mappings_are_copied`](../../tests/metrics/test_exploration_metrics.py#L69)
- [`test_planning_failure_deduplication_and_latency`](../../tests/metrics/test_exploration_metrics.py#L80)
- [`test_events_must_match_current_state_time`](../../tests/metrics/test_exploration_metrics.py#L102)
- [`test_invalid_samples_do_not_partially_mutate_metrics`](../../tests/metrics/test_exploration_metrics.py#L121)
- [`contact_model`](../../tests/metrics/test_exploration_metrics.py#L130)
- [`classifier`](../../tests/metrics/test_exploration_metrics.py#L148)
- [`test_real_mujoco_contacts_exclude_feet_but_keep_body_floor_and_robot_robot`](../../tests/metrics/test_exploration_metrics.py#L152)
- [`test_classifier_aggregates_composite_objects_and_ignores_self_contacts_and_margins`](../../tests/metrics/test_exploration_metrics.py#L169)
- [`test_invalid_contact_ownership_is_rejected`](../../tests/metrics/test_exploration_metrics.py#L182)
- [`test_robot_state_copies_mutable_positions`](../../tests/metrics/test_exploration_metrics.py#L187)

### [tests/metrics/test_exploration_reference.py](../../tests/metrics/test_exploration_reference.py)

Owner: [verification](catalogue.md#verification).

- [`_model`](../../tests/metrics/test_exploration_reference.py#L16)
- [`_config`](../../tests/metrics/test_exploration_reference.py#L26)
- [`test_compiled_mask_matches_independent_analytical_fixtures`](../../tests/metrics/test_exploration_reference.py#L33)
- [`test_rotated_box_does_not_block_its_entire_world_aabb`](../../tests/metrics/test_exploration_reference.py#L45)
- [`test_prism_clearance_agrees_with_mujoco_box_distance`](../../tests/metrics/test_exploration_reference.py#L54)
- [`test_rotated_square_area_converges_to_analytic_minkowski_area`](../../tests/metrics/test_exploration_reference.py#L77)
- [`test_nested_body_translation_and_quarter_turn_preserve_geometry`](../../tests/metrics/test_exploration_reference.py#L89)
- [`test_narrow_door_clearance_and_connectivity`](../../tests/metrics/test_exploration_reference.py#L106)
- [`test_thin_wall_cannot_connect_free_centers_through_an_obstacle`](../../tests/metrics/test_exploration_reference.py#L115)
- [`test_finite_floor_requires_full_footprint_support`](../../tests/metrics/test_exploration_reference.py#L126)
- [`test_plane_floor_uses_explicit_bounds_and_elevation`](../../tests/metrics/test_exploration_reference.py#L133)
- [`test_vertical_clearance_for_overhanging_boxes`](../../tests/metrics/test_exploration_reference.py#L143)
- [`test_visual_only_geometry_is_ignored_but_one_sided_collision_masks_are_not`](../../tests/metrics/test_exploration_reference.py#L149)
- [`test_unsupported_contact_geometry_and_moving_scenes_fail_explicitly`](../../tests/metrics/test_exploration_reference.py#L157)
- [`test_invalid_support_floor_is_rejected`](../../tests/metrics/test_exploration_reference.py#L173)
- [`test_disabled_contact_system_is_rejected`](../../tests/metrics/test_exploration_reference.py#L178)
- [`test_invalid_config_fails_before_grid_allocation`](../../tests/metrics/test_exploration_reference.py#L191)
- [`test_missing_or_obstructed_anchor_fails`](../../tests/metrics/test_exploration_reference.py#L196)
- [`test_hashes_capture_geometry_config_and_mask_and_arrays_are_snapshots`](../../tests/metrics/test_exploration_reference.py#L203)
- [`test_diagnostics_export_masks_metadata_and_rejected_spawns`](../../tests/metrics/test_exploration_reference.py#L223)

### [tests/metrics/test_mujoco_gt.py](../../tests/metrics/test_mujoco_gt.py)

Owner: [verification](catalogue.md#verification).

- [`mj_pair`](../../tests/metrics/test_mujoco_gt.py#L31)
- [`extractor`](../../tests/metrics/test_mujoco_gt.py#L40)
- [`test_resolves_chair_body`](../../tests/metrics/test_mujoco_gt.py#L45)
- [`test_geom_xpos_world_coords`](../../tests/metrics/test_mujoco_gt.py#L57)
- [`test_missing_body_raises`](../../tests/metrics/test_mujoco_gt.py#L69)
- [`test_center_error_known_offset`](../../tests/metrics/test_mujoco_gt.py#L78)
- [`test_per_class_recall_denominator`](../../tests/metrics/test_mujoco_gt.py#L94)

### [tests/perception/__init__.py](../../tests/perception/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/perception/fixtures/scene_rotated_chair.xml](../../tests/perception/fixtures/scene_rotated_chair.xml)

Owner: [verification](catalogue.md#verification).


### [tests/perception/fixtures/scene_rotated_chair_gt.yaml](../../tests/perception/fixtures/scene_rotated_chair_gt.yaml)

Owner: [verification](catalogue.md#verification).


### [tests/perception/test_boxer_backend.py](../../tests/perception/test_boxer_backend.py)

Owner: [verification](catalogue.md#verification).

- [`test_construct_no_spawn`](../../tests/perception/test_boxer_backend.py#L15)
- [`test_extent_halving`](../../tests/perception/test_boxer_backend.py#L28)
- [`test_quaternion_passthrough_no_handcraft`](../../tests/perception/test_boxer_backend.py#L72)
- [`test_capability_license`](../../tests/perception/test_boxer_backend.py#L89)
- [`test_capability_outputs_3d_natively`](../../tests/perception/test_boxer_backend.py#L96)
- [`test_available_when_ready_marker_missing`](../../tests/perception/test_boxer_backend.py#L103)
- [`test_available_when_ready_marker_present`](../../tests/perception/test_boxer_backend.py#L113)
- [`test_warmup_returns_3d`](../../tests/perception/test_boxer_backend.py#L125)

### [tests/perception/test_boxer_pixel_coordinates.py](../../tests/perception/test_boxer_pixel_coordinates.py)

Owner: [verification](catalogue.md#verification).

- [`test_square_model_coordinates_return_to_non_square_camera_pixels`](../../tests/perception/test_boxer_pixel_coordinates.py#L6)
- [`test_full_model_image_maps_to_full_camera_image`](../../tests/perception/test_boxer_pixel_coordinates.py#L12)

### [tests/perception/test_boxer_worker_transport.py](../../tests/perception/test_boxer_worker_transport.py)

Owner: [verification](catalogue.md#verification).

- [`test_python_worker_round_trip_over_tcp`](../../tests/perception/test_boxer_worker_transport.py#L16)
- [`test_native_3d_results_bypass_lifter_and_keep_world_coordinates`](../../tests/perception/test_boxer_worker_transport.py#L34)

### [tests/perception/test_crash_fallback.py](../../tests/perception/test_crash_fallback.py)

Owner: [verification](catalogue.md#verification).

- [`_FakeYolo`](../../tests/perception/test_crash_fallback.py#L46)
- [`_FakeYolo.__init__`](../../tests/perception/test_crash_fallback.py#L58)
- [`_FakeYolo.process_frame`](../../tests/perception/test_crash_fallback.py#L61)
- [`_FakeYolo.warmup`](../../tests/perception/test_crash_fallback.py#L64)
- [`_FakeYolo.reset`](../../tests/perception/test_crash_fallback.py#L67)
- [`_FakeYolo.get_metrics`](../../tests/perception/test_crash_fallback.py#L70)
- [`_FakeYolo.apply_params`](../../tests/perception/test_crash_fallback.py#L73)
- [`_FakeYolo.available`](../../tests/perception/test_crash_fallback.py#L77)
- [`_FakeLifter`](../../tests/perception/test_crash_fallback.py#L81)
- [`_FakeLifter.__init__`](../../tests/perception/test_crash_fallback.py#L92)
- [`_FakeLifter.lift`](../../tests/perception/test_crash_fallback.py#L95)
- [`_FakeLifter.reset`](../../tests/perception/test_crash_fallback.py#L107)
- [`_FakeLifter.get_metrics`](../../tests/perception/test_crash_fallback.py#L110)
- [`_FakeLifter.apply_params`](../../tests/perception/test_crash_fallback.py#L113)
- [`_FakeLifter.available`](../../tests/perception/test_crash_fallback.py#L117)
- [`pool_registry`](../../tests/perception/test_crash_fallback.py#L122)
- [`_dummy_frame`](../../tests/perception/test_crash_fallback.py#L167)
- [`test_bridge_hang_raises`](../../tests/perception/test_crash_fallback.py#L173)
- [`test_subprocess_died_raises`](../../tests/perception/test_crash_fallback.py#L201)
- [`test_pool_on_backend_crash_emits_ws_message`](../../tests/perception/test_crash_fallback.py#L223)
- [`test_pool_swaps_to_yolo`](../../tests/perception/test_crash_fallback.py#L259)
- [`test_pool_marks_crashed_backend_unavailable`](../../tests/perception/test_crash_fallback.py#L301)

### [tests/perception/test_detector_routes.py](../../tests/perception/test_detector_routes.py)

Owner: [verification](catalogue.md#verification).

- [`FakeYolo`](../../tests/perception/test_detector_routes.py#L35)
- [`FakeYolo.__init__`](../../tests/perception/test_detector_routes.py#L59)
- [`FakeYolo.process_frame`](../../tests/perception/test_detector_routes.py#L62)
- [`FakeYolo.reset`](../../tests/perception/test_detector_routes.py#L65)
- [`FakeYolo.warmup`](../../tests/perception/test_detector_routes.py#L68)
- [`FakeYolo.get_metrics`](../../tests/perception/test_detector_routes.py#L71)
- [`FakeYolo.apply_params`](../../tests/perception/test_detector_routes.py#L74)
- [`FakeYolo.available`](../../tests/perception/test_detector_routes.py#L78)
- [`UnavailableBackend`](../../tests/perception/test_detector_routes.py#L82)
- [`UnavailableBackend.__init__`](../../tests/perception/test_detector_routes.py#L86)
- [`UnavailableBackend.process_frame`](../../tests/perception/test_detector_routes.py#L89)
- [`UnavailableBackend.reset`](../../tests/perception/test_detector_routes.py#L92)
- [`UnavailableBackend.warmup`](../../tests/perception/test_detector_routes.py#L95)
- [`UnavailableBackend.get_metrics`](../../tests/perception/test_detector_routes.py#L98)
- [`UnavailableBackend.apply_params`](../../tests/perception/test_detector_routes.py#L101)
- [`UnavailableBackend.available`](../../tests/perception/test_detector_routes.py#L105)
- [`_clean_registries`](../../tests/perception/test_detector_routes.py#L115)
- [`register_fakes`](../../tests/perception/test_detector_routes.py#L133)
- [`app_client`](../../tests/perception/test_detector_routes.py#L156)
- [`test_list_backends_returns_fake_yolo`](../../tests/perception/test_detector_routes.py#L181)
- [`test_select_sets_pending_backend`](../../tests/perception/test_detector_routes.py#L201)
- [`test_select_unknown_backend_returns_404`](../../tests/perception/test_detector_routes.py#L210)
- [`test_select_unavailable_backend_returns_400`](../../tests/perception/test_detector_routes.py#L217)
- [`test_select_with_params_stashes_pending_params`](../../tests/perception/test_detector_routes.py#L226)
- [`test_get_active_reflects_state`](../../tests/perception/test_detector_routes.py#L241)
- [`test_patch_params_live_tunable_and_requires_restart`](../../tests/perception/test_detector_routes.py#L257)
- [`_recv_until_detector_ack`](../../tests/perception/test_detector_routes.py#L286)
- [`test_ws_detector_param_update_applied`](../../tests/perception/test_detector_routes.py#L296)
- [`test_ws_detector_param_update_requires_restart`](../../tests/perception/test_detector_routes.py#L315)
- [`test_ws_detector_param_update_unknown_parameter`](../../tests/perception/test_detector_routes.py#L331)

### [tests/perception/test_fusion_manager.py](../../tests/perception/test_fusion_manager.py)

Owner: [verification](catalogue.md#verification).

- [`_make_obb`](../../tests/perception/test_fusion_manager.py#L15)
- [`_make_detections3d`](../../tests/perception/test_fusion_manager.py#L34)
- [`TestFusionWithinRadius`](../../tests/perception/test_fusion_manager.py#L46)
- [`TestFusionWithinRadius.test_two_robots_same_chair_within_radius_fuse`](../../tests/perception/test_fusion_manager.py#L49)
- [`TestFusionWithinRadius.test_both_source_track_ids_present`](../../tests/perception/test_fusion_manager.py#L65)
- [`TestFusionBeyondRadius`](../../tests/perception/test_fusion_manager.py#L80)
- [`TestFusionBeyondRadius.test_two_robots_different_locations_no_fuse`](../../tests/perception/test_fusion_manager.py#L83)
- [`TestClassGate`](../../tests/perception/test_fusion_manager.py#L97)
- [`TestClassGate.test_class_gate_prevents_cross_class_fusion`](../../tests/perception/test_fusion_manager.py#L100)
- [`TestHighestConfidenceRepresentative`](../../tests/perception/test_fusion_manager.py#L116)
- [`TestHighestConfidenceRepresentative.test_highest_confidence_is_representative`](../../tests/perception/test_fusion_manager.py#L119)
- [`TestSingleRobotPassthrough`](../../tests/perception/test_fusion_manager.py#L134)
- [`TestSingleRobotPassthrough.test_single_robot_passthrough`](../../tests/perception/test_fusion_manager.py#L137)
- [`TestEmptyInput`](../../tests/perception/test_fusion_manager.py#L151)
- [`TestEmptyInput.test_empty_per_robot_detections`](../../tests/perception/test_fusion_manager.py#L154)
- [`TestEmptyInput.test_none_detections_ignored`](../../tests/perception/test_fusion_manager.py#L159)
- [`TestFusedTrackIdMonotonic`](../../tests/perception/test_fusion_manager.py#L165)
- [`TestFusedTrackIdMonotonic.test_monotonic_ids_across_calls`](../../tests/perception/test_fusion_manager.py#L168)
- [`TestFusedTrackIdMonotonic.test_ids_start_from_zero`](../../tests/perception/test_fusion_manager.py#L179)

### [tests/perception/test_geometry.py](../../tests/perception/test_geometry.py)

Owner: [verification](catalogue.md#verification).

- [`intrinsics`](../../tests/perception/test_geometry.py#L21)
- [`identity_pose`](../../tests/perception/test_geometry.py#L26)
- [`test_unproject_single_pixel_identity_pose_sign_convention`](../../tests/perception/test_geometry.py#L30)
- [`test_unproject_batched_matches_single_pixel`](../../tests/perception/test_geometry.py#L40)
- [`test_unproject_applies_pose_rotation_and_translation`](../../tests/perception/test_geometry.py#L58)
- [`test_legacy_parity_with_median_depth_intrinsics`](../../tests/perception/test_geometry.py#L76)
- [`test_grep_no_fov_constants_outside_geometry`](../../tests/perception/test_geometry.py#L101)
- [`test_geometry_does_not_import_cloud_config`](../../tests/perception/test_geometry.py#L124)
- [`test_geometry_module_uses_camera_intrinsics_type`](../../tests/perception/test_geometry.py#L135)
- [`test_legacy_fov_deg_absent_post_migration`](../../tests/perception/test_geometry.py#L148)
- [`test_no_math_tan_or_radians_in_perception_lifters`](../../tests/perception/test_geometry.py#L161)
- [`test_geometry_is_only_perception_module_with_executable_fov_math`](../../tests/perception/test_geometry.py#L181)

### [tests/perception/test_heterogeneous_backends.py](../../tests/perception/test_heterogeneous_backends.py)

Owner: [verification](catalogue.md#verification).

- [`_MockDetector`](../../tests/perception/test_heterogeneous_backends.py#L28)
- [`_MockDetector.__init__`](../../tests/perception/test_heterogeneous_backends.py#L40)
- [`_MockDetector.process_frame`](../../tests/perception/test_heterogeneous_backends.py#L44)
- [`_MockDetector.reset`](../../tests/perception/test_heterogeneous_backends.py#L47)
- [`_MockDetector.warmup`](../../tests/perception/test_heterogeneous_backends.py#L50)
- [`_MockDetector.get_metrics`](../../tests/perception/test_heterogeneous_backends.py#L53)
- [`_MockDetector.apply_params`](../../tests/perception/test_heterogeneous_backends.py#L56)
- [`_MockDetector.available`](../../tests/perception/test_heterogeneous_backends.py#L60)
- [`_MockDetectorAlt`](../../tests/perception/test_heterogeneous_backends.py#L64)
- [`_MockDetectorAlt.__init__`](../../tests/perception/test_heterogeneous_backends.py#L76)
- [`_MockDetectorAlt.process_frame`](../../tests/perception/test_heterogeneous_backends.py#L80)
- [`_MockDetectorAlt.reset`](../../tests/perception/test_heterogeneous_backends.py#L83)
- [`_MockDetectorAlt.warmup`](../../tests/perception/test_heterogeneous_backends.py#L86)
- [`_MockDetectorAlt.get_metrics`](../../tests/perception/test_heterogeneous_backends.py#L89)
- [`_MockDetectorAlt.apply_params`](../../tests/perception/test_heterogeneous_backends.py#L92)
- [`_MockDetectorAlt.available`](../../tests/perception/test_heterogeneous_backends.py#L96)
- [`_MockLifter`](../../tests/perception/test_heterogeneous_backends.py#L100)
- [`_MockLifter.__init__`](../../tests/perception/test_heterogeneous_backends.py#L111)
- [`_MockLifter.lift`](../../tests/perception/test_heterogeneous_backends.py#L114)
- [`_MockLifter.reset`](../../tests/perception/test_heterogeneous_backends.py#L133)
- [`_MockLifter.get_metrics`](../../tests/perception/test_heterogeneous_backends.py#L136)
- [`_MockLifter.apply_params`](../../tests/perception/test_heterogeneous_backends.py#L139)
- [`_MockLifter.available`](../../tests/perception/test_heterogeneous_backends.py#L143)
- [`_clean_and_register_fakes`](../../tests/perception/test_heterogeneous_backends.py#L153)
- [`_make_pool`](../../tests/perception/test_heterogeneous_backends.py#L186)
- [`test_swap_backend_for_robot_updates_single_worker`](../../tests/perception/test_heterogeneous_backends.py#L220)
- [`test_per_robot_backends_dict_tracks_state`](../../tests/perception/test_heterogeneous_backends.py#L235)
- [`test_swap_backend_all_robots_still_works`](../../tests/perception/test_heterogeneous_backends.py#L252)
- [`test_crash_fallback_scoped_to_crashed_robot`](../../tests/perception/test_heterogeneous_backends.py#L270)
- [`test_per_robot_backends_updated_inside_swap_lock_during_crash`](../../tests/perception/test_heterogeneous_backends.py#L295)
- [`test_swap_backend_for_robot_unknown_rid_raises`](../../tests/perception/test_heterogeneous_backends.py#L315)
- [`test_swap_backend_for_robot_emits_ws_message`](../../tests/perception/test_heterogeneous_backends.py#L323)

### [tests/perception/test_lifter_hotswap.py](../../tests/perception/test_lifter_hotswap.py)

Owner: [verification](catalogue.md#verification).

- [`dummy_frame`](../../tests/perception/test_lifter_hotswap.py#L34)
- [`_make_pool`](../../tests/perception/test_lifter_hotswap.py#L43)
- [`test_swap_lifter_replaces_every_workers_lifter_ref`](../../tests/perception/test_lifter_hotswap.py#L65)
- [`test_swap_lifter_is_fast_no_warmup`](../../tests/perception/test_lifter_hotswap.py#L77)
- [`test_swap_lifter_rejects_unknown_name`](../../tests/perception/test_lifter_hotswap.py#L86)
- [`test_hotswap_under_30hz_submit`](../../tests/perception/test_lifter_hotswap.py#L93)
- [`_FakePool`](../../tests/perception/test_lifter_hotswap.py#L131)
- [`_FakePool.__init__`](../../tests/perception/test_lifter_hotswap.py#L134)
- [`_FakePool.swap_lifter`](../../tests/perception/test_lifter_hotswap.py#L138)
- [`client_and_pool`](../../tests/perception/test_lifter_hotswap.py#L145)
- [`test_lifter_hotswap_returns_swapped`](../../tests/perception/test_lifter_hotswap.py#L156)
- [`test_lifter_hotswap_unknown_returns_404`](../../tests/perception/test_lifter_hotswap.py#L166)
- [`test_lifter_hotswap_no_pool_returns_503`](../../tests/perception/test_lifter_hotswap.py#L175)
- [`test_lifter_hotswap_calls_pool_swap_lifter`](../../tests/perception/test_lifter_hotswap.py#L190)
- [`test_lifter_hotswap_updates_active_lifter_state`](../../tests/perception/test_lifter_hotswap.py#L200)
- [`test_lifter_select_route_removed`](../../tests/perception/test_lifter_hotswap.py#L211)

### [tests/perception/test_lifter_routes.py](../../tests/perception/test_lifter_routes.py)

Owner: [verification](catalogue.md#verification).

- [`FakeLifter`](../../tests/perception/test_lifter_routes.py#L41)
- [`FakeLifter.__init__`](../../tests/perception/test_lifter_routes.py#L64)
- [`FakeLifter.lift`](../../tests/perception/test_lifter_routes.py#L67)
- [`FakeLifter.reset`](../../tests/perception/test_lifter_routes.py#L70)
- [`FakeLifter.available`](../../tests/perception/test_lifter_routes.py#L74)
- [`UnavailableLifter`](../../tests/perception/test_lifter_routes.py#L78)
- [`UnavailableLifter.__init__`](../../tests/perception/test_lifter_routes.py#L82)
- [`UnavailableLifter.lift`](../../tests/perception/test_lifter_routes.py#L85)
- [`UnavailableLifter.reset`](../../tests/perception/test_lifter_routes.py#L88)
- [`UnavailableLifter.available`](../../tests/perception/test_lifter_routes.py#L92)
- [`_clean_registries`](../../tests/perception/test_lifter_routes.py#L102)
- [`register_fakes`](../../tests/perception/test_lifter_routes.py#L139)
- [`app_client`](../../tests/perception/test_lifter_routes.py#L162)
- [`test_list_lifters_returns_fake_lifter`](../../tests/perception/test_lifter_routes.py#L185)
- [`test_list_lifters_cold_boot_triggers_registry_population`](../../tests/perception/test_lifter_routes.py#L200)
- [`test_lifter_select_route_removed`](../../tests/perception/test_lifter_routes.py#L246)
- [`test_get_active_lifter_reflects_state`](../../tests/perception/test_lifter_routes.py#L262)
- [`test_patch_lifter_params_live_restart_unknown`](../../tests/perception/test_lifter_routes.py#L278)

### [tests/perception/test_median_depth_lifter.py](../../tests/perception/test_median_depth_lifter.py)

Owner: [verification](catalogue.md#verification).

- [`lifter`](../../tests/perception/test_median_depth_lifter.py#L31)
- [`synthetic_frame`](../../tests/perception/test_median_depth_lifter.py#L39)
- [`_make_det`](../../tests/perception/test_median_depth_lifter.py#L48)
- [`test_lifter_registered_under_median_depth`](../../tests/perception/test_median_depth_lifter.py#L52)
- [`test_project_center_median_depth_takes_intrinsics_arg`](../../tests/perception/test_median_depth_lifter.py#L60)
- [`test_lift_consumes_intrinsics_not_legacy_fov`](../../tests/perception/test_median_depth_lifter.py#L80)
- [`test_lifter_satisfies_detection_3d_protocol`](../../tests/perception/test_median_depth_lifter.py#L104)
- [`test_capabilities_locked`](../../tests/perception/test_median_depth_lifter.py#L110)
- [`test_available_returns_true_none`](../../tests/perception/test_median_depth_lifter.py#L122)
- [`test_lift_identity_pose_center_depth`](../../tests/perception/test_median_depth_lifter.py#L128)
- [`test_lift_skips_detection_with_no_valid_depth`](../../tests/perception/test_median_depth_lifter.py#L154)
- [`test_lift_ignores_slam_cloud`](../../tests/perception/test_median_depth_lifter.py#L170)
- [`test_lift_handles_none_depth_frame`](../../tests/perception/test_median_depth_lifter.py#L181)
- [`test_apply_params_live_tunable`](../../tests/perception/test_median_depth_lifter.py#L195)
- [`test_apply_params_rejects_unknown_key`](../../tests/perception/test_median_depth_lifter.py#L211)
- [`test_get_metrics_reports_last_call`](../../tests/perception/test_median_depth_lifter.py#L216)
- [`test_project_center_median_depth_parity_on_identity_pose`](../../tests/perception/test_median_depth_lifter.py#L228)

### [tests/perception/test_no_focal_math_frontend.py](../../tests/perception/test_no_focal_math_frontend.py)

Owner: [verification](catalogue.md#verification).

- [`test_detection_boxes_has_no_focal_math`](../../tests/perception/test_no_focal_math_frontend.py#L20)
- [`test_legacy_fov_deg_absent_from_perception`](../../tests/perception/test_no_focal_math_frontend.py#L39)
- [`test_cloud_configs_absent_from_perception_modules`](../../tests/perception/test_no_focal_math_frontend.py#L48)
- [`test_math_tan_radians_in_geometry_only`](../../tests/perception/test_no_focal_math_frontend.py#L73)

### [tests/perception/test_no_inline_quaternion.py](../../tests/perception/test_no_inline_quaternion.py)

Owner: [verification](catalogue.md#verification).

- [`test_no_inline_quaternion_literal`](../../tests/perception/test_no_inline_quaternion.py#L19)

### [tests/perception/test_obb_round_trip.py](../../tests/perception/test_obb_round_trip.py)

Owner: [verification](catalogue.md#verification).

- [`_quaternion_equivalent`](../../tests/perception/test_obb_round_trip.py#L44)
- [`_generate_random_obbs`](../../tests/perception/test_obb_round_trip.py#L51)
- [`test_round_trip_1000_boxes`](../../tests/perception/test_obb_round_trip.py#L99)
- [`test_wire_shape_matches_d09`](../../tests/perception/test_obb_round_trip.py#L138)
- [`test_from_wire_rejects_negative_qw`](../../tests/perception/test_obb_round_trip.py#L177)
- [`test_from_wire_rejects_missing_required_keys`](../../tests/perception/test_obb_round_trip.py#L191)
- [`test_edge_cases_identity_and_180_yaw`](../../tests/perception/test_obb_round_trip.py#L208)
- [`test_track_id_omitted_when_none`](../../tests/perception/test_obb_round_trip.py#L238)
- [`test_bbox_xyxy_optional_field`](../../tests/perception/test_obb_round_trip.py#L258)
- [`test_detections3d_envelope_round_trip`](../../tests/perception/test_obb_round_trip.py#L286)
- [`test_detections3d_envelope_rejects_non_4x4_pose`](../../tests/perception/test_obb_round_trip.py#L355)
- [`test_generator_is_deterministic_under_seed`](../../tests/perception/test_obb_round_trip.py#L372)

### [tests/perception/test_point_cluster_lifter.py](../../tests/perception/test_point_cluster_lifter.py)

Owner: [verification](catalogue.md#verification).

- [`intrinsics`](../../tests/perception/test_point_cluster_lifter.py#L33)
- [`identity_pose`](../../tests/perception/test_point_cluster_lifter.py#L38)
- [`uniform_depth_frame`](../../tests/perception/test_point_cluster_lifter.py#L43)
- [`lifter`](../../tests/perception/test_point_cluster_lifter.py#L52)
- [`_make_det`](../../tests/perception/test_point_cluster_lifter.py#L60)
- [`test_point_cluster_lifter_registered`](../../tests/perception/test_point_cluster_lifter.py#L66)
- [`test_point_cluster_composes_median_depth_fallback`](../../tests/perception/test_point_cluster_lifter.py#L77)
- [`test_capabilities_dict_shape`](../../tests/perception/test_point_cluster_lifter.py#L82)
- [`test_parameter_schema_has_dbscan_params`](../../tests/perception/test_point_cluster_lifter.py#L90)
- [`_build_depth_with_cluster`](../../tests/perception/test_point_cluster_lifter.py#L97)
- [`test_fit_synthetic_rotated_cluster_yaw_within_tolerance`](../../tests/perception/test_point_cluster_lifter.py#L105)
- [`test_dbscan_rejects_background`](../../tests/perception/test_point_cluster_lifter.py#L132)
- [`test_fallback_below_50_pixels`](../../tests/perception/test_point_cluster_lifter.py#L156)
- [`test_depth_none_delegates_to_fallback`](../../tests/perception/test_point_cluster_lifter.py#L186)
- [`test_open3d_extent_divided_by_two`](../../tests/perception/test_point_cluster_lifter.py#L210)
- [`test_all_noise_cluster_returns_no_item`](../../tests/perception/test_point_cluster_lifter.py#L217)

### [tests/perception/test_protocol_contracts.py](../../tests/perception/test_protocol_contracts.py)

Owner: [verification](catalogue.md#verification).

- [`test_perception_types_import_does_not_load_heavy_deps`](../../tests/perception/test_protocol_contracts.py#L25)
- [`test_perception_protocol_import_does_not_load_heavy_deps`](../../tests/perception/test_protocol_contracts.py#L63)
- [`test_detector_input_enum`](../../tests/perception/test_protocol_contracts.py#L94)
- [`test_detection_2d_dataclass_contract`](../../tests/perception/test_protocol_contracts.py#L103)
- [`test_detections_2d_dataclass_contract`](../../tests/perception/test_protocol_contracts.py#L113)
- [`test_oriented_box_3d_skeleton_contract`](../../tests/perception/test_protocol_contracts.py#L122)
- [`test_oriented_box_3d_has_to_wire_and_from_wire`](../../tests/perception/test_protocol_contracts.py#L138)
- [`test_detections_3d_dataclass_contract`](../../tests/perception/test_protocol_contracts.py#L150)
- [`test_detector_protocol_is_runtime_checkable`](../../tests/perception/test_protocol_contracts.py#L165)
- [`test_detection_3d_protocol_is_runtime_checkable`](../../tests/perception/test_protocol_contracts.py#L173)
- [`test_detector_protocol_method_set_locked`](../../tests/perception/test_protocol_contracts.py#L179)
- [`test_detector_protocol_runtime_checkable_with_stub`](../../tests/perception/test_protocol_contracts.py#L196)
- [`test_detector_protocol_process_frame_no_text_prompt`](../../tests/perception/test_protocol_contracts.py#L235)
- [`test_detection_3d_protocol_lift_signature_locked`](../../tests/perception/test_protocol_contracts.py#L248)
- [`test_detection_3d_protocol_slam_cloud_annotation_optional`](../../tests/perception/test_protocol_contracts.py#L257)
- [`test_torch_backend_mixin_enforces_eval_and_freeze`](../../tests/perception/test_protocol_contracts.py#L272)
- [`test_torch_backend_mixin_raises_when_model_unset`](../../tests/perception/test_protocol_contracts.py#L292)
- [`test_torch_backend_mixin_inference_contextmanager`](../../tests/perception/test_protocol_contracts.py#L303)

### [tests/perception/test_registry.py](../../tests/perception/test_registry.py)

Owner: [verification](catalogue.md#verification).

- [`_DetectorInput`](../../tests/perception/test_registry.py#L17)
- [`_clean_registries`](../../tests/perception/test_registry.py#L42)
- [`_full_det_caps`](../../tests/perception/test_registry.py#L91)
- [`_full_lifter_caps`](../../tests/perception/test_registry.py#L105)
- [`test_registry_module_does_not_import_heavy_deps`](../../tests/perception/test_registry.py#L116)
- [`test_detector_registry_default_is_yolov11`](../../tests/perception/test_registry.py#L137)
- [`test_detection_3d_registry_default_is_median_depth`](../../tests/perception/test_registry.py#L143)
- [`test_register_rejects_missing_capabilities_dict`](../../tests/perception/test_registry.py#L149)
- [`test_register_lists_all_missing_keys_in_sorted_order`](../../tests/perception/test_registry.py#L159)
- [`test_register_rejects_wrong_input_type_type`](../../tests/perception/test_registry.py#L173)
- [`test_register_accepts_full_capabilities`](../../tests/perception/test_registry.py#L184)
- [`test_list_backends_uses_available_probe`](../../tests/perception/test_registry.py#L201)
- [`test_list_backends_tolerates_missing_available_classmethod`](../../tests/perception/test_registry.py#L224)
- [`test_list_backends_handles_unloadable_class_path`](../../tests/perception/test_registry.py#L239)
- [`test_probe_exception_marks_unavailable_without_crash`](../../tests/perception/test_registry.py#L255)
- [`test_detector_backend_decorator_registers_at_class_definition`](../../tests/perception/test_registry.py#L275)
- [`test_detection_3d_registry_mandatory_keys`](../../tests/perception/test_registry.py#L288)
- [`test_detection_3d_decorator_registers`](../../tests/perception/test_registry.py#L301)
- [`test_registries_are_independent`](../../tests/perception/test_registry.py#L312)
- [`test_create_unknown_name_raises_valueerror`](../../tests/perception/test_registry.py#L329)
- [`test_set_available_overrides_probe_result`](../../tests/perception/test_registry.py#L341)
- [`test_set_available_raises_on_unknown_backend`](../../tests/perception/test_registry.py#L371)
- [`test_set_available_can_restore_availability`](../../tests/perception/test_registry.py#L378)
- [`test_set_available_with_none_reason_uses_default_message`](../../tests/perception/test_registry.py#L401)

### [tests/perception/test_rtdetrv2_backend.py](../../tests/perception/test_rtdetrv2_backend.py)

Owner: [verification](catalogue.md#verification).

- [`_fake_session`](../../tests/perception/test_rtdetrv2_backend.py#L22)
- [`_install_fake_session`](../../tests/perception/test_rtdetrv2_backend.py#L37)
- [`test_construct_no_onnx_file_raises`](../../tests/perception/test_rtdetrv2_backend.py#L59)
- [`test_construct_with_onnx_file_succeeds`](../../tests/perception/test_rtdetrv2_backend.py#L70)
- [`test_preprocess_letterbox_480x640_to_320x320`](../../tests/perception/test_rtdetrv2_backend.py#L79)
- [`test_warmup_runs_one_inference`](../../tests/perception/test_rtdetrv2_backend.py#L93)
- [`test_capabilities_include_framework_and_license`](../../tests/perception/test_rtdetrv2_backend.py#L109)
- [`test_thread_budget_inherits_from_thread_config`](../../tests/perception/test_rtdetrv2_backend.py#L120)
- [`test_construct_registers_in_registry`](../../tests/perception/test_rtdetrv2_backend.py#L149)
- [`test_latency_p95_under_250ms`](../../tests/perception/test_rtdetrv2_backend.py#L158)

### [tests/perception/test_semantic_map.py](../../tests/perception/test_semantic_map.py)

Owner: [verification](catalogue.md#verification).

- [`_make_fused_detection`](../../tests/perception/test_semantic_map.py#L14)
- [`TestInsertAndRetrieve`](../../tests/perception/test_semantic_map.py#L33)
- [`TestInsertAndRetrieve.test_insert_object_and_retrieve`](../../tests/perception/test_semantic_map.py#L36)
- [`TestInsertAndRetrieve.test_wire_format_completeness`](../../tests/perception/test_semantic_map.py#L46)
- [`TestTTLExpiry`](../../tests/perception/test_semantic_map.py#L62)
- [`TestTTLExpiry.test_expired_object_in_expired_ids`](../../tests/perception/test_semantic_map.py#L65)
- [`TestTTLExpiry.test_not_expired_before_ttl`](../../tests/perception/test_semantic_map.py#L72)
- [`TestRefreshResetsTTL`](../../tests/perception/test_semantic_map.py#L80)
- [`TestRefreshResetsTTL.test_refresh_resets_ttl`](../../tests/perception/test_semantic_map.py#L83)
- [`TestRefreshResetsTTL.test_refresh_updates_fields`](../../tests/perception/test_semantic_map.py#L93)
- [`TestExpiredRemovedAfterDelta`](../../tests/perception/test_semantic_map.py#L109)
- [`TestExpiredRemovedAfterDelta.test_expired_removed_from_internal_dict`](../../tests/perception/test_semantic_map.py#L112)
- [`TestGetDeltaExpiredBeforeCleanup`](../../tests/perception/test_semantic_map.py#L124)
- [`TestGetDeltaExpiredBeforeCleanup.test_expired_ids_in_response_before_cleanup`](../../tests/perception/test_semantic_map.py#L127)
- [`TestDefaultTTL`](../../tests/perception/test_semantic_map.py#L136)
- [`TestDefaultTTL.test_default_ttl_10_seconds`](../../tests/perception/test_semantic_map.py#L139)
- [`TestCustomTTL`](../../tests/perception/test_semantic_map.py#L144)
- [`TestCustomTTL.test_custom_ttl`](../../tests/perception/test_semantic_map.py#L147)
- [`TestCustomTTL.test_custom_ttl_expiry`](../../tests/perception/test_semantic_map.py#L151)

### [tests/perception/test_subprocess_bridge.py](../../tests/perception/test_subprocess_bridge.py)

Owner: [verification](catalogue.md#verification).

- [`_make_bridge`](../../tests/perception/test_subprocess_bridge.py#L65)
- [`_dummy_frame`](../../tests/perception/test_subprocess_bridge.py#L85)
- [`bridge`](../../tests/perception/test_subprocess_bridge.py#L92)
- [`test_endpoint_prefix_distinct_from_slam`](../../tests/perception/test_subprocess_bridge.py#L109)
- [`test_spawn_send_recv_round_trip`](../../tests/perception/test_subprocess_bridge.py#L121)
- [`test_msgpack_header_fidelity`](../../tests/perception/test_subprocess_bridge.py#L143)
- [`test_slow_backend_still_returns_before_timeout`](../../tests/perception/test_subprocess_bridge.py#L162)
- [`test_kill_triggers_none_reply_within_timeout`](../../tests/perception/test_subprocess_bridge.py#L186)
- [`test_shutdown_cleans_up_ipc_socket_file`](../../tests/perception/test_subprocess_bridge.py#L223)
- [`test_shutdown_closes_context_and_socket_handles`](../../tests/perception/test_subprocess_bridge.py#L250)
- [`test_send_frame_before_start_raises_subprocess_died`](../../tests/perception/test_subprocess_bridge.py#L270)
- [`test_wait_for_handshake_returns_on_socket_ready`](../../tests/perception/test_subprocess_bridge.py#L278)
- [`test_wait_for_handshake_raises_on_dead_worker`](../../tests/perception/test_subprocess_bridge.py#L290)
- [`test_stdout_drain_does_not_block_on_verbose_worker`](../../tests/perception/test_subprocess_bridge.py#L307)

### [tests/perception/test_subprocess_bridge_skeleton.py](../../tests/perception/test_subprocess_bridge_skeleton.py)

Owner: [verification](catalogue.md#verification).

- [`_make_bridge`](../../tests/perception/test_subprocess_bridge_skeleton.py#L32)
- [`TestD16ClassSeparation`](../../tests/perception/test_subprocess_bridge_skeleton.py#L38)
- [`TestD16ClassSeparation.test_not_subclass_of_slam_bridge`](../../tests/perception/test_subprocess_bridge_skeleton.py#L41)
- [`TestD16ClassSeparation.test_slam_bridge_not_subclass_of_detector_bridge`](../../tests/perception/test_subprocess_bridge_skeleton.py#L44)
- [`TestEndpointPattern`](../../tests/perception/test_subprocess_bridge_skeleton.py#L48)
- [`TestEndpointPattern.test_default_endpoint_has_detector_prefix`](../../tests/perception/test_subprocess_bridge_skeleton.py#L51)
- [`TestEndpointPattern.test_default_endpoint_does_not_collide_with_slam_prefix`](../../tests/perception/test_subprocess_bridge_skeleton.py#L55)
- [`TestEndpointPattern.test_default_endpoint_includes_pid_and_id`](../../tests/perception/test_subprocess_bridge_skeleton.py#L59)
- [`TestEndpointPattern.test_two_instances_get_different_endpoints`](../../tests/perception/test_subprocess_bridge_skeleton.py#L65)
- [`TestEndpointPattern.test_ipc_endpoint_override_is_respected`](../../tests/perception/test_subprocess_bridge_skeleton.py#L70)
- [`TestClassConstants`](../../tests/perception/test_subprocess_bridge_skeleton.py#L76)
- [`TestClassConstants.test_hang_timeout_ms_is_5000`](../../tests/perception/test_subprocess_bridge_skeleton.py#L79)
- [`TestInitialState`](../../tests/perception/test_subprocess_bridge_skeleton.py#L83)
- [`TestInitialState.test_alive_starts_false`](../../tests/perception/test_subprocess_bridge_skeleton.py#L86)
- [`TestInitialState.test_endpoint_property_matches_init`](../../tests/perception/test_subprocess_bridge_skeleton.py#L90)
- [`TestInitialState.test_send_frame_before_start_raises_subprocess_died`](../../tests/perception/test_subprocess_bridge_skeleton.py#L94)
- [`TestInitialState.test_shutdown_before_start_is_safe`](../../tests/perception/test_subprocess_bridge_skeleton.py#L104)
- [`TestAPISurface`](../../tests/perception/test_subprocess_bridge_skeleton.py#L111)
- [`TestAPISurface.test_method_exists`](../../tests/perception/test_subprocess_bridge_skeleton.py#L117)

### [tests/perception/test_swap_backend.py](../../tests/perception/test_swap_backend.py)

Owner: [verification](catalogue.md#verification).

- [`FakeDetector`](../../tests/perception/test_swap_backend.py#L38)
- [`FakeDetector.__init__`](../../tests/perception/test_swap_backend.py#L50)
- [`FakeDetector.process_frame`](../../tests/perception/test_swap_backend.py#L55)
- [`FakeDetector.reset`](../../tests/perception/test_swap_backend.py#L58)
- [`FakeDetector.warmup`](../../tests/perception/test_swap_backend.py#L61)
- [`FakeDetector.get_metrics`](../../tests/perception/test_swap_backend.py#L64)
- [`FakeDetector.apply_params`](../../tests/perception/test_swap_backend.py#L67)
- [`FakeDetector.available`](../../tests/perception/test_swap_backend.py#L71)
- [`FakeLifter`](../../tests/perception/test_swap_backend.py#L75)
- [`FakeLifter.__init__`](../../tests/perception/test_swap_backend.py#L86)
- [`FakeLifter.lift`](../../tests/perception/test_swap_backend.py#L89)
- [`FakeLifter.reset`](../../tests/perception/test_swap_backend.py#L108)
- [`FakeLifter.get_metrics`](../../tests/perception/test_swap_backend.py#L111)
- [`FakeLifter.apply_params`](../../tests/perception/test_swap_backend.py#L114)
- [`FakeLifter.available`](../../tests/perception/test_swap_backend.py#L118)
- [`_clean_and_register_fakes`](../../tests/perception/test_swap_backend.py#L128)
- [`_make_pool`](../../tests/perception/test_swap_backend.py#L155)
- [`test_swap_backend_atomic_rebind`](../../tests/perception/test_swap_backend.py#L189)
- [`test_swap_backend_per_worker_instance_separation`](../../tests/perception/test_swap_backend.py#L205)
- [`test_swap_backend_emits_detector_swap_complete_ws`](../../tests/perception/test_swap_backend.py#L215)
- [`test_swap_backend_warmup_failure_rollback`](../../tests/perception/test_swap_backend.py#L234)
- [`test_swap_backend_unknown_name_raises_before_mutation`](../../tests/perception/test_swap_backend.py#L259)

### [tests/perception/test_thread_config.py](../../tests/perception/test_thread_config.py)

Owner: [verification](catalogue.md#verification).

- [`_iter_python_files`](../../tests/perception/test_thread_config.py#L31)
- [`test_no_module_scope_set_num_threads`](../../tests/perception/test_thread_config.py#L36)
- [`test_thread_config_module_actually_calls_set_num_threads`](../../tests/perception/test_thread_config.py#L56)
- [`test_get_default_budget_returns_int`](../../tests/perception/test_thread_config.py#L73)

### [tests/perception/test_worker_backpressure.py](../../tests/perception/test_worker_backpressure.py)

Owner: [verification](catalogue.md#verification).

- [`SlowDetector`](../../tests/perception/test_worker_backpressure.py#L39)
- [`SlowDetector.warmup`](../../tests/perception/test_worker_backpressure.py#L45)
- [`SlowDetector.reset`](../../tests/perception/test_worker_backpressure.py#L48)
- [`SlowDetector.process_frame`](../../tests/perception/test_worker_backpressure.py#L51)
- [`SlowDetector.get_metrics`](../../tests/perception/test_worker_backpressure.py#L55)
- [`SlowDetector.apply_params`](../../tests/perception/test_worker_backpressure.py#L58)
- [`FlakyDetector`](../../tests/perception/test_worker_backpressure.py#L62)
- [`FlakyDetector.process_frame`](../../tests/perception/test_worker_backpressure.py#L65)
- [`DummyLifter`](../../tests/perception/test_worker_backpressure.py#L69)
- [`DummyLifter.lift`](../../tests/perception/test_worker_backpressure.py#L80)
- [`DummyLifter.reset`](../../tests/perception/test_worker_backpressure.py#L99)
- [`DummyLifter.get_metrics`](../../tests/perception/test_worker_backpressure.py#L102)
- [`DummyLifter.apply_params`](../../tests/perception/test_worker_backpressure.py#L105)
- [`_make_frame`](../../tests/perception/test_worker_backpressure.py#L114)
- [`_intrinsics`](../../tests/perception/test_worker_backpressure.py#L126)
- [`test_backpressure_drops_stale_frames`](../../tests/perception/test_worker_backpressure.py#L135)
- [`test_worker_never_dies_on_inference_exception`](../../tests/perception/test_worker_backpressure.py#L180)
- [`test_defensive_pose_copy`](../../tests/perception/test_worker_backpressure.py#L202)
- [`test_worker_module_does_not_import_torch`](../../tests/perception/test_worker_backpressure.py#L239)
- [`test_opt_in_timing_records_completed_dropped_and_failed_submissions`](../../tests/perception/test_worker_backpressure.py#L263)

### [tests/perception/test_worker_capture_pose.py](../../tests/perception/test_worker_capture_pose.py)

Owner: [verification](catalogue.md#verification).

- [`SlowDetector`](../../tests/perception/test_worker_capture_pose.py#L54)
- [`SlowDetector.warmup`](../../tests/perception/test_worker_capture_pose.py#L66)
- [`SlowDetector.reset`](../../tests/perception/test_worker_capture_pose.py#L69)
- [`SlowDetector.process_frame`](../../tests/perception/test_worker_capture_pose.py#L72)
- [`SlowDetector.get_metrics`](../../tests/perception/test_worker_capture_pose.py#L76)
- [`SlowDetector.apply_params`](../../tests/perception/test_worker_capture_pose.py#L79)
- [`EmptyLifter`](../../tests/perception/test_worker_capture_pose.py#L83)
- [`EmptyLifter.lift`](../../tests/perception/test_worker_capture_pose.py#L96)
- [`EmptyLifter.reset`](../../tests/perception/test_worker_capture_pose.py#L115)
- [`ItemsLifter`](../../tests/perception/test_worker_capture_pose.py#L119)
- [`ItemsLifter.lift`](../../tests/perception/test_worker_capture_pose.py#L131)
- [`ItemsLifter.reset`](../../tests/perception/test_worker_capture_pose.py#L162)
- [`_make_frame`](../../tests/perception/test_worker_capture_pose.py#L171)
- [`_intrinsics`](../../tests/perception/test_worker_capture_pose.py#L182)
- [`test_capture_pose_snapshotted_at_submit`](../../tests/perception/test_worker_capture_pose.py#L197)
- [`test_capture_timestamp_from_frame_sim_time`](../../tests/perception/test_worker_capture_pose.py#L243)
- [`test_envelope_level_not_per_box`](../../tests/perception/test_worker_capture_pose.py#L274)

### [tests/perception/test_worker_pool.py](../../tests/perception/test_worker_pool.py)

Owner: [verification](catalogue.md#verification).

- [`_clean_registries`](../../tests/perception/test_worker_pool.py#L53)
- [`FakeDetector`](../../tests/perception/test_worker_pool.py#L68)
- [`FakeDetector.__init__`](../../tests/perception/test_worker_pool.py#L89)
- [`FakeDetector.process_frame`](../../tests/perception/test_worker_pool.py#L94)
- [`FakeDetector.reset`](../../tests/perception/test_worker_pool.py#L97)
- [`FakeDetector.warmup`](../../tests/perception/test_worker_pool.py#L100)
- [`FakeDetector.get_metrics`](../../tests/perception/test_worker_pool.py#L103)
- [`FakeDetector.apply_params`](../../tests/perception/test_worker_pool.py#L106)
- [`FakeDetector.available`](../../tests/perception/test_worker_pool.py#L110)
- [`FakeLifter`](../../tests/perception/test_worker_pool.py#L114)
- [`FakeLifter.__init__`](../../tests/perception/test_worker_pool.py#L125)
- [`FakeLifter.lift`](../../tests/perception/test_worker_pool.py#L128)
- [`FakeLifter.reset`](../../tests/perception/test_worker_pool.py#L147)
- [`FakeLifter.get_metrics`](../../tests/perception/test_worker_pool.py#L150)
- [`FakeLifter.apply_params`](../../tests/perception/test_worker_pool.py#L153)
- [`FakeLifter.available`](../../tests/perception/test_worker_pool.py#L157)
- [`register_fakes`](../../tests/perception/test_worker_pool.py#L162)
- [`_make_frame`](../../tests/perception/test_worker_pool.py#L192)
- [`_make_pool`](../../tests/perception/test_worker_pool.py#L203)
- [`test_pool_constructs_one_worker_per_robot`](../../tests/perception/test_worker_pool.py#L222)
- [`test_submit_dispatches_to_correct_worker`](../../tests/perception/test_worker_pool.py#L238)
- [`test_unknown_rid_safe_noop`](../../tests/perception/test_worker_pool.py#L255)
- [`test_warmup_all_is_synchronous`](../../tests/perception/test_worker_pool.py#L269)
- [`test_warmup_all_tolerates_missing_rid`](../../tests/perception/test_worker_pool.py#L291)
- [`test_inspect_worker_queues_has_entry_per_robot`](../../tests/perception/test_worker_pool.py#L309)
- [`test_instance_separation_backend_mutations_do_not_leak`](../../tests/perception/test_worker_pool.py#L328)
- [`test_reset_all_clears_every_worker`](../../tests/perception/test_worker_pool.py#L345)
- [`test_pool_exposes_backend_and_lifter_names_as_public_attrs`](../../tests/perception/test_worker_pool.py#L365)
- [`test_pool_module_does_not_import_torch`](../../tests/perception/test_worker_pool.py#L375)

### [tests/perception/test_worker_pool_lifter_params.py](../../tests/perception/test_worker_pool_lifter_params.py)

Owner: [verification](catalogue.md#verification).

- [`FakeYolo`](../../tests/perception/test_worker_pool_lifter_params.py#L19)
- [`FakeYolo.__init__`](../../tests/perception/test_worker_pool_lifter_params.py#L31)
- [`FakeYolo.process_frame`](../../tests/perception/test_worker_pool_lifter_params.py#L34)
- [`FakeYolo.reset`](../../tests/perception/test_worker_pool_lifter_params.py#L37)
- [`FakeYolo.warmup`](../../tests/perception/test_worker_pool_lifter_params.py#L40)
- [`FakeYolo.get_metrics`](../../tests/perception/test_worker_pool_lifter_params.py#L43)
- [`FakeYolo.apply_params`](../../tests/perception/test_worker_pool_lifter_params.py#L46)
- [`FakeYolo.available`](../../tests/perception/test_worker_pool_lifter_params.py#L50)
- [`FakeLifter`](../../tests/perception/test_worker_pool_lifter_params.py#L54)
- [`FakeLifter.__init__`](../../tests/perception/test_worker_pool_lifter_params.py#L66)
- [`FakeLifter.lift`](../../tests/perception/test_worker_pool_lifter_params.py#L70)
- [`FakeLifter.reset`](../../tests/perception/test_worker_pool_lifter_params.py#L73)
- [`FakeLifter.available`](../../tests/perception/test_worker_pool_lifter_params.py#L77)
- [`_registries`](../../tests/perception/test_worker_pool_lifter_params.py#L82)
- [`_fake_intrinsics`](../../tests/perception/test_worker_pool_lifter_params.py#L104)
- [`test_lifter_params_forwarded_to_create`](../../tests/perception/test_worker_pool_lifter_params.py#L117)
- [`test_lifter_params_defaults_to_empty_dict`](../../tests/perception/test_worker_pool_lifter_params.py#L134)
- [`test_lifter_params_none_treated_as_empty`](../../tests/perception/test_worker_pool_lifter_params.py#L147)
- [`test_per_robot_fresh_lifter_instance`](../../tests/perception/test_worker_pool_lifter_params.py#L161)

### [tests/representation/__init__.py](../../tests/representation/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/representation/test_belief_graph.py](../../tests/representation/test_belief_graph.py)

Owner: [verification](catalogue.md#verification).

- [`make_claim`](../../tests/representation/test_belief_graph.py#L16)
- [`test_next_ids_increment_deterministically`](../../tests/representation/test_belief_graph.py#L38)
- [`test_entities_and_claims_accessors_filter_by_type_and_predicate`](../../tests/representation/test_belief_graph.py#L47)
- [`test_add_and_get_entity_and_claim`](../../tests/representation/test_belief_graph.py#L66)
- [`test_same_subject_predicate_object_supersedes_older_active_claim`](../../tests/representation/test_belief_graph.py#L79)
- [`test_same_subject_predicate_different_object_marks_both_conflicted`](../../tests/representation/test_belief_graph.py#L91)
- [`test_superseded_claim_is_removed_from_live_conflicts`](../../tests/representation/test_belief_graph.py#L105)
- [`test_set_claim_status_cleans_up_conflicts_and_reactivates_remaining_live_claim`](../../tests/representation/test_belief_graph.py#L123)
- [`test_refresh_stale_marks_expired_active_claims_stale`](../../tests/representation/test_belief_graph.py#L140)
- [`test_refresh_stale_skips_expired_superseded_claims`](../../tests/representation/test_belief_graph.py#L155)
- [`test_refresh_stale_reactivates_nonexpired_claims_after_conflict_expires`](../../tests/representation/test_belief_graph.py#L169)
- [`test_add_and_get_commitment_and_commitments`](../../tests/representation/test_belief_graph.py#L187)
- [`test_active_claims_excludes_superseded_stale_rejected_and_conflicted`](../../tests/representation/test_belief_graph.py#L204)

### [tests/representation/test_ingestion.py](../../tests/representation/test_ingestion.py)

Owner: [verification](catalogue.md#verification).

- [`test_ingest_observation_batch_creates_entities_and_claims`](../../tests/representation/test_ingestion.py#L8)
- [`test_ingest_copies_metadata_and_propagates_frame_and_expiry`](../../tests/representation/test_ingestion.py#L38)
- [`test_ingest_assigns_sequential_claim_ids_for_multiple_facts`](../../tests/representation/test_ingestion.py#L74)
- [`test_ingest_updates_existing_entity_label_when_non_none_label_arrives`](../../tests/representation/test_ingestion.py#L111)
- [`test_ingest_preserves_scalar_object_values_without_creating_object_entities`](../../tests/representation/test_ingestion.py#L140)
- [`test_ingest_creates_object_entities_only_when_object_type_is_provided`](../../tests/representation/test_ingestion.py#L201)
- [`test_observation_batch_converts_facts_to_tuple`](../../tests/representation/test_ingestion.py#L238)
- [`test_ingest_conflicting_robot_reports_keeps_conflict_visible`](../../tests/representation/test_ingestion.py#L260)

### [tests/representation/test_models.py](../../tests/representation/test_models.py)

Owner: [verification](catalogue.md#verification).

- [`test_entity_and_relation_type_values_match_design_spec`](../../tests/representation/test_models.py#L17)
- [`test_claim_serializes_required_metadata`](../../tests/representation/test_models.py#L29)
- [`test_claim_serializes_scalar_object_values`](../../tests/representation/test_models.py#L64)
- [`test_claim_rejects_confidence_outside_unit_interval`](../../tests/representation/test_models.py#L81)
- [`test_entity_keeps_label_and_attributes`](../../tests/representation/test_models.py#L98)
- [`test_claim_status_values_are_explicit`](../../tests/representation/test_models.py#L114)
- [`test_commitment_serializes_iso_timestamps_and_overlap_boundaries`](../../tests/representation/test_models.py#L124)

### [tests/representation/test_query_api.py](../../tests/representation/test_query_api.py)

Owner: [verification](catalogue.md#verification).

- [`build_graph`](../../tests/representation/test_query_api.py#L9)
- [`test_find_objects_filters_by_label_and_min_confidence`](../../tests/representation/test_query_api.py#L47)
- [`test_find_hazards_returns_hazard_claims_for_region`](../../tests/representation/test_query_api.py#L68)
- [`test_summarize_region_counts_objects_hazards_and_claims`](../../tests/representation/test_query_api.py#L78)
- [`test_summarize_region_ignores_stale_contains_for_presence_counts`](../../tests/representation/test_query_api.py#L93)
- [`test_retrieve_evidence_returns_claim_evidence`](../../tests/representation/test_query_api.py#L110)
- [`test_belief_queries_report_confidence_staleness_and_confirmation_request`](../../tests/representation/test_query_api.py#L121)
- [`test_navigation_queries_reject_blocked_path_and_suggest_alternatives`](../../tests/representation/test_query_api.py#L144)
- [`test_get_frontiers_filters_by_region_and_robot_type`](../../tests/representation/test_query_api.py#L182)
- [`test_allocate_task_selects_robot_with_required_capability_and_best_battery`](../../tests/representation/test_query_api.py#L221)
- [`test_reserve_resource_and_detect_conflicts_for_overlapping_commitments`](../../tests/representation/test_query_api.py#L258)
- [`test_overlapping_commitments_for_different_resources_are_not_conflicts`](../../tests/representation/test_query_api.py#L282)

### [tests/representation/test_scenarios.py](../../tests/representation/test_scenarios.py)

Owner: [verification](catalogue.md#verification).

- [`test_minimum_demo_two_robot_conflict_and_four_query_families`](../../tests/representation/test_scenarios.py#L9)
- [`test_stale_blockage_degrades_route_recommendation_to_confirmation`](../../tests/representation/test_scenarios.py#L102)

### [tests/slam/__init__.py](../../tests/slam/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/slam/test_box_scene_bounds.py](../../tests/slam/test_box_scene_bounds.py)

Owner: [verification](catalogue.md#verification).

- [`arguments`](../../tests/slam/test_box_scene_bounds.py#L18)
- [`exact_array`](../../tests/slam/test_box_scene_bounds.py#L36)
- [`exact_map`](../../tests/slam/test_box_scene_bounds.py#L41)
- [`independently_squared`](../../tests/slam/test_box_scene_bounds.py#L46)
- [`save`](../../tests/slam/test_box_scene_bounds.py#L51)
- [`test_all_exact_grid_points_and_independent_corner_maximum_are_enclosed`](../../tests/slam/test_box_scene_bounds.py#L62)
- [`test_invalid_or_unrepresentable_affine_inputs_fail_closed`](../../tests/slam/test_box_scene_bounds.py#L95)
- [`test_exact_float32_value_is_distinct_from_nominal_binary64_decimal`](../../tests/slam/test_box_scene_bounds.py#L105)
- [`test_archived_box_fields_are_only_a_diagnostic_ideal_transform_budget`](../../tests/slam/test_box_scene_bounds.py#L114)
- [`test_ideal_subcomponent_cannot_authorize_metric_consumer_or_promote_record`](../../tests/slam/test_box_scene_bounds.py#L145)

### [tests/slam/test_compiled_radial.py](../../tests/slam/test_compiled_radial.py)

Owner: [verification](catalogue.md#verification).

- [`test_adjacent_float_bits_match_numpy_on_extremes_and_random_patterns`](../../tests/slam/test_compiled_radial.py#L35)
- [`test_compiled_elementary_operations_enclose_exact_fraction_extremes`](../../tests/slam/test_compiled_radial.py#L49)
- [`test_guarded_dot_encloses_reference_exact_arithmetic_and_overflow_refusal`](../../tests/slam/test_compiled_radial.py#L63)
- [`test_shared_coefficient_tape_and_native_jacobian_match_reference`](../../tests/slam/test_compiled_radial.py#L94)
- [`compiled_cases`](../../tests/slam/test_compiled_radial.py#L116)
- [`test_paired_frozen_cases_keep_accuracy_enclosures_and_all_operational_refusals`](../../tests/slam/test_compiled_radial.py#L191)
- [`test_compiled_ambiguity_numeric_failures_and_successful_consumer_refusal`](../../tests/slam/test_compiled_radial.py#L203)
- [`test_compiled_retains_64_feasible_poses_with_common_calibration_and_pixel_errors`](../../tests/slam/test_compiled_radial.py#L221)
- [`test_compiled_weak_contact_zero_radius_and_impossible_inputs`](../../tests/slam/test_compiled_radial.py#L247)
- [`test_missing_optional_compiler_and_changed_weights_never_create_permission`](../../tests/slam/test_compiled_radial.py#L271)

### [tests/slam/test_drift_metrics.py](../../tests/slam/test_drift_metrics.py)

Owner: [verification](catalogue.md#verification).

- [`test_ate_rpe`](../../tests/slam/test_drift_metrics.py#L11)
- [`test_ate_rpe_with_offset`](../../tests/slam/test_drift_metrics.py#L36)

### [tests/slam/test_enclosure_intervals.py](../../tests/slam/test_enclosure_intervals.py)

Owner: [verification](catalogue.md#verification).

- [`exact`](../../tests/slam/test_enclosure_intervals.py#L11)
- [`test_elementary_results_enclose_exact_fraction_extremes`](../../tests/slam/test_enclosure_intervals.py#L19)
- [`test_square_cancellation_subnormal_and_contact_are_outward`](../../tests/slam/test_enclosure_intervals.py#L32)
- [`test_mean_value_midpoint_stays_inside_subnormal_and_extreme_boxes`](../../tests/slam/test_enclosure_intervals.py#L48)
- [`test_invalid_or_inexact_integer_inputs_are_rejected`](../../tests/slam/test_enclosure_intervals.py#L61)
- [`test_unsupported_arithmetic_refuses_instead_of_returning_unsafe_bounds`](../../tests/slam/test_enclosure_intervals.py#L66)

### [tests/slam/test_icp_backend.py](../../tests/slam/test_icp_backend.py)

Owner: [verification](catalogue.md#verification).

- [`mock_intrinsics`](../../tests/slam/test_icp_backend.py#L12)
- [`synthetic_frame`](../../tests/slam/test_icp_backend.py#L17)
- [`_fresh_registry`](../../tests/slam/test_icp_backend.py#L27)
- [`backend`](../../tests/slam/test_icp_backend.py#L39)
- [`TestICPBackendProtocol`](../../tests/slam/test_icp_backend.py#L44)
- [`TestICPBackendProtocol.test_icp_backend_isinstance_protocol`](../../tests/slam/test_icp_backend.py#L45)
- [`TestICPBackendProtocol.test_icp_capabilities`](../../tests/slam/test_icp_backend.py#L49)
- [`TestICPBackendProtocol.test_icp_parameter_schema`](../../tests/slam/test_icp_backend.py#L60)
- [`TestICPBackendBehavior`](../../tests/slam/test_icp_backend.py#L68)
- [`TestICPBackendBehavior.test_process_frame_returns_slam_result`](../../tests/slam/test_icp_backend.py#L69)
- [`TestICPBackendBehavior.test_reset_clears_state`](../../tests/slam/test_icp_backend.py#L76)
- [`TestICPBackendBehavior.test_get_global_cloud_returns_tuple`](../../tests/slam/test_icp_backend.py#L84)
- [`TestICPBackendBehavior.test_num_frames_processed`](../../tests/slam/test_icp_backend.py#L91)
- [`TestICPBackendRegistry`](../../tests/slam/test_icp_backend.py#L98)
- [`TestICPBackendRegistry.test_registry_auto_registration`](../../tests/slam/test_icp_backend.py#L99)
- [`TestICPBackendRegistry.test_create_via_registry`](../../tests/slam/test_icp_backend.py#L103)

### [tests/slam/test_icp_motion.py](../../tests/slam/test_icp_motion.py)

Owner: [verification](catalogue.md#verification).

- [`room_frame`](../../tests/slam/test_icp_motion.py#L11)
- [`test_tracks_room_motion_without_live_ground_truth`](../../tests/slam/test_icp_motion.py#L27)
- [`test_offset_camera_turn_does_not_translate_stationary_body`](../../tests/slam/test_icp_motion.py#L60)
- [`test_pinned_axes_ignore_dashboard_configuration`](../../tests/slam/test_icp_motion.py#L94)
- [`test_rejected_frame_keeps_reference_and_does_not_insert_unlocalized_points`](../../tests/slam/test_icp_motion.py#L107)
- [`test_near_wall_keeps_dense_depth_support_for_tracking`](../../tests/slam/test_icp_motion.py#L136)
- [`test_near_wall_refinement_cannot_manufacture_tracking_support`](../../tests/slam/test_icp_motion.py#L159)

### [tests/slam/test_independent_evidence_analysis.py](../../tests/slam/test_independent_evidence_analysis.py)

Owner: [verification](catalogue.md#verification).

- [`test_reference_triangle_encloses_actual_unchanged_estimate_in_3d`](../../tests/slam/test_independent_evidence_analysis.py#L15)
- [`test_attitude_triangle_encloses_truth_with_wrapping_and_noncommuting_axes`](../../tests/slam/test_independent_evidence_analysis.py#L28)
- [`test_point_formula_encloses_bias_and_ray_error_together`](../../tests/slam/test_independent_evidence_analysis.py#L42)
- [`test_touching_closed_evidence_sets_cannot_select_a_world`](../../tests/slam/test_independent_evidence_analysis.py#L51)
- [`test_clock_uncertainty_counts_and_boundary_is_inclusive`](../../tests/slam/test_independent_evidence_analysis.py#L57)
- [`test_malformed_assumed_bounds_are_rejected`](../../tests/slam/test_independent_evidence_analysis.py#L65)
- [`test_shared_bias_does_not_shrink_with_repeated_references`](../../tests/slam/test_independent_evidence_analysis.py#L76)
- [`test_budget_has_room_but_is_not_an_operational_certificate`](../../tests/slam/test_independent_evidence_analysis.py#L90)
- [`test_all_thirteen_mechanisms_have_conditional_witness_but_no_actual_evidence`](../../tests/slam/test_independent_evidence_analysis.py#L99)

### [tests/slam/test_landmark_edges.py](../../tests/slam/test_landmark_edges.py)

Owner: [verification](catalogue.md#verification).

- [`area_rectangle`](../../tests/slam/test_landmark_edges.py#L28)
- [`test_known_pixel_area_model_refines_rectangle_phase`](../../tests/slam/test_landmark_edges.py#L37)
- [`test_point_sampled_raster_cannot_certify_point1_pixel_edges`](../../tests/slam/test_landmark_edges.py#L47)
- [`test_unsupported_images_geometry_and_clipped_profiles_are_rejected`](../../tests/slam/test_landmark_edges.py#L61)
- [`test_failed_opt_in_refinement_has_no_seed_fallback`](../../tests/slam/test_landmark_edges.py#L80)
- [`score_method`](../../tests/slam/test_landmark_edges.py#L100)
- [`comparison_report`](../../tests/slam/test_landmark_edges.py#L130)
- [`_authored_pose`](../../tests/slam/test_landmark_edges.py#L184)
- [`test_frozen_comparison_reports_every_acceptance_or_rejection`](../../tests/slam/test_landmark_edges.py#L191)

### [tests/slam/test_landmark_error_model.py](../../tests/slam/test_landmark_error_model.py)

Owner: [verification](catalogue.md#verification).

- [`acquisition_requirements`](../../tests/slam/test_landmark_error_model.py#L32)
- [`normalized_rays`](../../tests/slam/test_landmark_error_model.py#L37)
- [`test_joint_ray_inequality_encloses_simultaneous_shared_calibration_errors`](../../tests/slam/test_landmark_error_model.py#L42)
- [`test_survey_model_encloses_common_rigid_error_and_local_error`](../../tests/slam/test_landmark_error_model.py#L66)
- [`test_malformed_assumptions_are_rejected`](../../tests/slam/test_landmark_error_model.py#L82)
- [`test_bad_focal_intervals_points_and_origins_are_rejected`](../../tests/slam/test_landmark_error_model.py#L89)
- [`resolution_requirements_and_witnesses`](../../tests/slam/test_landmark_error_model.py#L105)
- [`test_model_outputs_are_requirements_with_unavailable_pose_evidence`](../../tests/slam/test_landmark_error_model.py#L129)
- [`higher_resolution_report`](../../tests/slam/test_landmark_error_model.py#L141)
- [`test_frozen_resolution_experiment_reports_all_targets_and_retains_unavailability`](../../tests/slam/test_landmark_error_model.py#L217)

### [tests/slam/test_landmark_image_response.py](../../tests/slam/test_landmark_image_response.py)

Owner: [verification](catalogue.md#verification).

- [`test_half_decode_maps_pixel_centers_and_uses_full_size_measurement`](../../tests/slam/test_landmark_image_response.py#L32)
- [`test_half_decode_refuses_odd_dimensions_and_unsupported_edges`](../../tests/slam/test_landmark_image_response.py#L64)
- [`test_half_decode_retains_id_refusals`](../../tests/slam/test_landmark_image_response.py#L82)
- [`image_artifacts`](../../tests/slam/test_landmark_image_response.py#L96)
- [`rendered_frames`](../../tests/slam/test_landmark_image_response.py#L104)
- [`save_image`](../../tests/slam/test_landmark_image_response.py#L120)
- [`save_report`](../../tests/slam/test_landmark_image_response.py#L125)
- [`fast_report`](../../tests/slam/test_landmark_image_response.py#L131)
- [`test_frozen_fast_comparison_retains_all_cases_and_timings`](../../tests/slam/test_landmark_image_response.py#L167)
- [`response_report`](../../tests/slam/test_landmark_image_response.py#L185)
- [`test_renderer_response_sweep_reports_all_settings_frames_and_rejections`](../../tests/slam/test_landmark_image_response.py#L227)

### [tests/slam/test_landmark_oblique_performance.py](../../tests/slam/test_landmark_oblique_performance.py)

Owner: [verification](catalogue.md#verification).

- [`cv_workers`](../../tests/slam/test_landmark_oblique_performance.py#L35)
- [`test_worker_scope_restores_on_normal_and_exceptional_exit`](../../tests/slam/test_landmark_oblique_performance.py#L45)
- [`oblique_artifacts`](../../tests/slam/test_landmark_oblique_performance.py#L58)
- [`development_profile`](../../tests/slam/test_landmark_oblique_performance.py#L67)
- [`test_profile_is_development_only_and_preserves_worker_state`](../../tests/slam/test_landmark_oblique_performance.py#L117)
- [`compare_worker_outputs`](../../tests/slam/test_landmark_oblique_performance.py#L130)
- [`oblique_report`](../../tests/slam/test_landmark_oblique_performance.py#L148)
- [`test_frozen_oblique_comparison_reports_all_configs_and_preserves_evidence`](../../tests/slam/test_landmark_oblique_performance.py#L203)

### [tests/slam/test_landmark_reference.py](../../tests/slam/test_landmark_reference.py)

Owner: [verification](catalogue.md#verification).

- [`survey`](../../tests/slam/test_landmark_reference.py#L40)
- [`pose`](../../tests/slam/test_landmark_reference.py#L46)
- [`project`](../../tests/slam/test_landmark_reference.py#L53)
- [`observations`](../../tests/slam/test_landmark_reference.py#L60)
- [`pose_errors`](../../tests/slam/test_landmark_reference.py#L65)
- [`ambiguity_witnesses`](../../tests/slam/test_landmark_reference.py#L70)
- [`depth_calibration_checks`](../../tests/slam/test_landmark_reference.py#L88)
- [`panel_model`](../../tests/slam/test_landmark_reference.py#L109)
- [`rendered_report`](../../tests/slam/test_landmark_reference.py#L135)
- [`test_actual_rendered_rgb_recovers_candidates_without_truth_or_depth`](../../tests/slam/test_landmark_reference.py#L199)
- [`test_exact_analytic_pixels_check_camera_convention_without_rendering`](../../tests/slam/test_landmark_reference.py#L210)
- [`test_missing_duplicate_unknown_and_degenerate_landmarks_are_unavailable`](../../tests/slam/test_landmark_reference.py#L218)
- [`test_malformed_calibration_is_unavailable`](../../tests/slam/test_landmark_reference.py#L233)
- [`test_malformed_pixels_survey_and_image_fail_conservatively`](../../tests/slam/test_landmark_reference.py#L238)
- [`test_excess_residual_and_solver_failure_are_unavailable`](../../tests/slam/test_landmark_reference.py#L250)
- [`test_behind_camera_and_multiple_returned_candidates_are_unavailable`](../../tests/slam/test_landmark_reference.py#L259)
- [`test_one_pixel_premise_admits_poses_too_far_apart_for_useful_targets`](../../tests/slam/test_landmark_reference.py#L270)
- [`test_wrong_room_survey_and_frozen_image_are_not_detected_by_a_good_fit`](../../tests/slam/test_landmark_reference.py#L280)
- [`test_intrinsic_bias_cannot_be_treated_as_independent_pose_evidence`](../../tests/slam/test_landmark_reference.py#L290)
- [`test_depth_against_independently_authored_frontal_plane`](../../tests/slam/test_landmark_reference.py#L300)
- [`test_authored_mount_check_remains_nominal_and_production_bounds_unavailable`](../../tests/slam/test_landmark_reference.py#L310)

### [tests/slam/test_landmark_tls.py](../../tests/slam/test_landmark_tls.py)

Owner: [verification](catalogue.md#verification).

- [`test_analytic_and_svd_tls_normals_spread_and_residual_are_equivalent`](../../tests/slam/test_landmark_tls.py#L30)
- [`test_analytic_corner_fit_matches_svd_and_known_area_model`](../../tests/slam/test_landmark_tls.py#L48)
- [`test_invalid_fit_and_unsupported_input_are_refused_without_lowered_checks`](../../tests/slam/test_landmark_tls.py#L59)
- [`test_analytic_half_path_refuses_unsupported_edge_without_seed_fallback`](../../tests/slam/test_landmark_tls.py#L70)
- [`assert_method_equivalence`](../../tests/slam/test_landmark_tls.py#L82)
- [`tls_report`](../../tests/slam/test_landmark_tls.py#L99)
- [`test_frozen_tls_comparison_retains_every_case_and_accuracy_timing_result`](../../tests/slam/test_landmark_tls.py#L151)

### [tests/slam/test_octomap_builder.py](../../tests/slam/test_octomap_builder.py)

Owner: [verification](catalogue.md#verification).

- [`test_occupancy_grid`](../../tests/slam/test_octomap_builder.py#L15)
- [`test_cached_queries_match_full_rebuild_after_changing_bounds`](../../tests/slam/test_octomap_builder.py#L38)
- [`test_queries_share_voxelization_until_insertion_or_reset`](../../tests/slam/test_octomap_builder.py#L55)
- [`test_returned_arrays_cannot_corrupt_cached_geometry`](../../tests/slam/test_octomap_builder.py#L75)

### [tests/slam/test_openvins_backend.py](../../tests/slam/test_openvins_backend.py)

Owner: [verification](catalogue.md#verification).

- [`mock_intrinsics`](../../tests/slam/test_openvins_backend.py#L25)
- [`synthetic_frame`](../../tests/slam/test_openvins_backend.py#L30)
- [`synthetic_frame_2`](../../tests/slam/test_openvins_backend.py#L47)
- [`mock_bridge`](../../tests/slam/test_openvins_backend.py#L67)
- [`backend`](../../tests/slam/test_openvins_backend.py#L83)
- [`TestOpenVINSCapabilities`](../../tests/slam/test_openvins_backend.py#L105)
- [`TestOpenVINSCapabilities.test_supports_imu_true`](../../tests/slam/test_openvins_backend.py#L108)
- [`TestOpenVINSCapabilities.test_outputs_dense_true`](../../tests/slam/test_openvins_backend.py#L112)
- [`TestOpenVINSCapabilities.test_supports_loop_closure_false`](../../tests/slam/test_openvins_backend.py#L116)
- [`TestOpenVINSParameterSchema`](../../tests/slam/test_openvins_backend.py#L126)
- [`TestOpenVINSParameterSchema.test_max_cameras_property`](../../tests/slam/test_openvins_backend.py#L129)
- [`TestOpenVINSParameterSchema.test_num_pts_property`](../../tests/slam/test_openvins_backend.py#L134)
- [`TestOpenVINSParameterSchema.test_hang_timeout_ms_property`](../../tests/slam/test_openvins_backend.py#L139)
- [`TestOpenVINSProcessFrame`](../../tests/slam/test_openvins_backend.py#L150)
- [`TestOpenVINSProcessFrame.test_sends_frame_with_imu`](../../tests/slam/test_openvins_backend.py#L153)
- [`TestOpenVINSProcessFrame.test_returns_slam_result`](../../tests/slam/test_openvins_backend.py#L163)
- [`TestOpenVINSGTOffset`](../../tests/slam/test_openvins_backend.py#L176)
- [`TestOpenVINSGTOffset.test_gt_offset_seeded_on_first_frame`](../../tests/slam/test_openvins_backend.py#L179)
- [`TestOpenVINSGTOffsetApplication`](../../tests/slam/test_openvins_backend.py#L194)
- [`TestOpenVINSGTOffsetApplication.test_gt_offset_applied_to_pose`](../../tests/slam/test_openvins_backend.py#L197)
- [`TestOpenVINSDenseCloud`](../../tests/slam/test_openvins_backend.py#L224)
- [`TestOpenVINSDenseCloud.test_dense_cloud_from_depth`](../../tests/slam/test_openvins_backend.py#L227)
- [`TestOpenVINSInitializing`](../../tests/slam/test_openvins_backend.py#L239)
- [`TestOpenVINSInitializing.test_initializing_status_with_gt_pose`](../../tests/slam/test_openvins_backend.py#L242)
- [`TestOpenVINSReset`](../../tests/slam/test_openvins_backend.py#L257)
- [`TestOpenVINSReset.test_reset_calls_shutdown_and_start`](../../tests/slam/test_openvins_backend.py#L260)
- [`TestOpenVINSGlobalCloud`](../../tests/slam/test_openvins_backend.py#L282)
- [`TestOpenVINSGlobalCloud.test_returns_tuple_of_arrays`](../../tests/slam/test_openvins_backend.py#L285)
- [`TestOpenVINSGlobalCloud.test_accumulates_across_frames`](../../tests/slam/test_openvins_backend.py#L292)
- [`TestOpenVINSCrash`](../../tests/slam/test_openvins_backend.py#L310)
- [`TestOpenVINSCrash.test_lost_status_on_crash`](../../tests/slam/test_openvins_backend.py#L313)
- [`TestOpenVINSRegistration`](../../tests/slam/test_openvins_backend.py#L332)
- [`TestOpenVINSRegistration.test_registered_as_openvins`](../../tests/slam/test_openvins_backend.py#L335)

### [tests/slam/test_orbslam3_backend.py](../../tests/slam/test_orbslam3_backend.py)

Owner: [verification](catalogue.md#verification).

- [`mock_intrinsics`](../../tests/slam/test_orbslam3_backend.py#L27)
- [`synthetic_frame`](../../tests/slam/test_orbslam3_backend.py#L32)
- [`mock_orbslam3_module`](../../tests/slam/test_orbslam3_backend.py#L42)
- [`_orbslam3_patched`](../../tests/slam/test_orbslam3_backend.py#L70)
- [`backend`](../../tests/slam/test_orbslam3_backend.py#L106)
- [`TestORBSlam3Protocol`](../../tests/slam/test_orbslam3_backend.py#L121)
- [`TestORBSlam3Protocol.test_isinstance_protocol`](../../tests/slam/test_orbslam3_backend.py#L124)
- [`TestORBSlam3Protocol.test_capabilities`](../../tests/slam/test_orbslam3_backend.py#L128)
- [`TestORBSlam3Protocol.test_parameter_schema`](../../tests/slam/test_orbslam3_backend.py#L138)
- [`TestORBSlam3Behavior`](../../tests/slam/test_orbslam3_backend.py#L147)
- [`TestORBSlam3Behavior.test_process_frame_returns_slam_result`](../../tests/slam/test_orbslam3_backend.py#L150)
- [`TestORBSlam3Behavior.test_process_frame_dense_points_from_depth`](../../tests/slam/test_orbslam3_backend.py#L157)
- [`TestORBSlam3Behavior.test_sparse_feature_count_in_metrics`](../../tests/slam/test_orbslam3_backend.py#L167)
- [`TestORBSlam3Behavior.test_reset_clears_state`](../../tests/slam/test_orbslam3_backend.py#L173)
- [`TestORBSlam3Behavior.test_get_global_cloud_returns_tuple`](../../tests/slam/test_orbslam3_backend.py#L181)
- [`TestORBSlam3Behavior.test_num_frames_processed_increments`](../../tests/slam/test_orbslam3_backend.py#L188)
- [`TestORBSlam3Behavior.test_tracking_lost_returns_last_pose`](../../tests/slam/test_orbslam3_backend.py#L196)
- [`TestORBSlam3Behavior.test_monocular_mode`](../../tests/slam/test_orbslam3_backend.py#L213)
- [`TestORBSlam3Registry`](../../tests/slam/test_orbslam3_backend.py#L229)
- [`TestORBSlam3Registry.test_registry_registration`](../../tests/slam/test_orbslam3_backend.py#L232)
- [`TestORBSlam3Registry.test_create_via_registry`](../../tests/slam/test_orbslam3_backend.py#L236)
- [`TestORBSlam3CoordinateTransform`](../../tests/slam/test_orbslam3_backend.py#L246)
- [`TestORBSlam3CoordinateTransform.test_convert_pose_known_rotation`](../../tests/slam/test_orbslam3_backend.py#L249)
- [`TestORBSlam3Config`](../../tests/slam/test_orbslam3_backend.py#L263)
- [`TestORBSlam3Config.test_write_config_content`](../../tests/slam/test_orbslam3_backend.py#L266)
- [`TestORBSlam3Unavailable`](../../tests/slam/test_orbslam3_backend.py#L283)
- [`TestORBSlam3Unavailable.test_unavailable_raises_import_error`](../../tests/slam/test_orbslam3_backend.py#L286)

### [tests/slam/test_pose_contraction.py](../../tests/slam/test_pose_contraction.py)

Owner: [verification](catalogue.md#verification).

- [`exact_equations`](../../tests/slam/test_pose_contraction.py#L26)
- [`test_outward_tree_sum_encloses_exact_cancellation_and_odd_tails`](../../tests/slam/test_pose_contraction.py#L46)
- [`test_polynomial_derivatives_enclose_independent_exact_cubic_stencil`](../../tests/slam/test_pose_contraction.py#L55)
- [`test_contraction_retains_64_feasible_poses_with_simultaneous_common_nuisance_perturbations`](../../tests/slam/test_pose_contraction.py#L82)
- [`test_arbitrary_preconditioner_cannot_manufacture_information_or_unsafe_arithmetic`](../../tests/slam/test_pose_contraction.py#L102)
- [`test_exact_feasibility_and_separation_checks_refuse_spurious_numerical_witnesses`](../../tests/slam/test_pose_contraction.py#L125)
- [`test_closed_contact_zero_crossing_and_failed_proof_remain_conservative`](../../tests/slam/test_pose_contraction.py#L140)
- [`feasibility_cases`](../../tests/slam/test_pose_contraction.py#L159)
- [`test_frozen_feasibility_cases_keep_all_known_poses_and_operational_refusal`](../../tests/slam/test_pose_contraction.py#L231)
- [`test_contracted_conditional_result_still_cannot_authorize_navigation`](../../tests/slam/test_pose_contraction.py#L261)

### [tests/slam/test_pose_enclosure.py](../../tests/slam/test_pose_enclosure.py)

Owner: [verification](catalogue.md#verification).

- [`around`](../../tests/slam/test_pose_enclosure.py#L26)
- [`rational_project`](../../tests/slam/test_pose_enclosure.py#L30)
- [`nominal_intrinsics`](../../tests/slam/test_pose_enclosure.py#L52)
- [`domains`](../../tests/slam/test_pose_enclosure.py#L57)
- [`make_problem`](../../tests/slam/test_pose_enclosure.py#L63)
- [`witness_in_outer`](../../tests/slam/test_pose_enclosure.py#L78)
- [`test_rotation_and_projection_intervals_never_prune_constructed_feasible_witnesses`](../../tests/slam/test_pose_enclosure.py#L85)
- [`test_chart_atlas_covers_unit_quaternions_with_bounded_gibbs_coordinates`](../../tests/slam/test_pose_enclosure.py#L111)
- [`test_rotation_entries_enclose_exact_quaternion_action_at_chart_boundaries`](../../tests/slam/test_pose_enclosure.py#L122)
- [`test_positive_depth_crossing_and_closed_contact_do_not_prune_feasible_subsets`](../../tests/slam/test_pose_enclosure.py#L142)
- [`test_invalid_budgets_are_rejected`](../../tests/slam/test_pose_enclosure.py#L156)
- [`test_missing_malformed_domains_calibration_and_unsupported_arithmetic_stay_unavailable`](../../tests/slam/test_pose_enclosure.py#L161)
- [`enclosure_cases`](../../tests/slam/test_pose_enclosure.py#L183)
- [`test_frozen_positive_and_reserved_cases_finish_with_useful_conditional_enclosures`](../../tests/slam/test_pose_enclosure.py#L245)
- [`test_ambiguity_budget_inconsistency_and_counts_never_hide_remaining_poses`](../../tests/slam/test_pose_enclosure.py#L257)
- [`test_conditional_success_cannot_authorize_map_or_erase_rank_history`](../../tests/slam/test_pose_enclosure.py#L288)

### [tests/slam/test_pose_support.py](../../tests/slam/test_pose_support.py)

Owner: [verification](catalogue.md#verification).

- [`test_rejected_frame_can_recover_but_accepted_rank_loss_cannot`](../../tests/slam/test_pose_support.py#L10)
- [`test_malformed_time_cannot_hide_accepted_rank_loss`](../../tests/slam/test_pose_support.py#L32)
- [`test_consumer_rejects_missing_stale_and_inconsistent_evidence`](../../tests/slam/test_pose_support.py#L54)
- [`test_accepted_inaccurate_plane_motion_stops_map_insertion`](../../tests/slam/test_pose_support.py#L61)

### [tests/slam/test_protocol.py](../../tests/slam/test_protocol.py)

Owner: [verification](catalogue.md#verification).

- [`TestTrackingStatus`](../../tests/slam/test_protocol.py#L9)
- [`TestTrackingStatus.test_tracking_status_values`](../../tests/slam/test_protocol.py#L10)
- [`TestSLAMResult`](../../tests/slam/test_protocol.py#L19)
- [`TestSLAMResult.test_slam_result_construction`](../../tests/slam/test_protocol.py#L20)
- [`TestSLAMResult.test_slam_result_default_tracking_status`](../../tests/slam/test_protocol.py#L38)
- [`TestSLAMProtocol`](../../tests/slam/test_protocol.py#L49)
- [`TestSLAMProtocol.test_protocol_runtime_check`](../../tests/slam/test_protocol.py#L50)
- [`TestSLAMProtocol.test_protocol_rejects_incomplete`](../../tests/slam/test_protocol.py#L76)

### [tests/slam/test_radial_pose.py](../../tests/slam/test_radial_pose.py)

Owner: [verification](catalogue.md#verification).

- [`model_for`](../../tests/slam/test_radial_pose.py#L27)
- [`test_joint_support_encloses_exact_disk_assignments_without_averaging`](../../tests/slam/test_radial_pose.py#L36)
- [`test_cube_cover_has_analytical_cosine_margin_for_exact_test_vectors`](../../tests/slam/test_radial_pose.py#L58)
- [`test_malformed_missing_radius_center_and_rectangle_bindings_refuse`](../../tests/slam/test_radial_pose.py#L72)
- [`fixed_point_model`](../../tests/slam/test_radial_pose.py#L89)
- [`test_diagonal_disk_exclusion_closed_contact_zero_radius_and_depth_crossing`](../../tests/slam/test_radial_pose.py#L97)
- [`test_failed_arithmetic_and_preconditioner_cannot_authorize_or_erase_feasible_points`](../../tests/slam/test_radial_pose.py#L114)
- [`test_old_coordinate_box_counterexample_is_not_a_radial_witness`](../../tests/slam/test_radial_pose.py#L133)
- [`test_joint_contraction_and_directional_radii_retain_64_perturbed_feasible_poses`](../../tests/slam/test_radial_pose.py#L142)
- [`radial_cases`](../../tests/slam/test_radial_pose.py#L173)
- [`test_frozen_cases_preserve_all_known_feasible_poses_and_refuse_operational_bounds`](../../tests/slam/test_radial_pose.py#L254)
- [`test_joint_result_still_cannot_authorize_motion_or_clear_rank_loss`](../../tests/slam/test_radial_pose.py#L283)

### [tests/slam/test_radial_pose_refinement.py](../../tests/slam/test_radial_pose_refinement.py)

Owner: [verification](catalogue.md#verification).

- [`test_complete_cubic_coefficients_enclose_independent_exact_quaternion_polynomial`](../../tests/slam/test_radial_pose_refinement.py#L28)
- [`test_sharper_cube_face_cover_and_coefficient_packet_validation`](../../tests/slam/test_radial_pose_refinement.py#L62)
- [`test_zero_weights_and_invalid_arithmetic_cannot_manufacture_tight_bounds`](../../tests/slam/test_radial_pose_refinement.py#L79)
- [`refined_cases`](../../tests/slam/test_radial_pose_refinement.py#L95)
- [`test_fixed_cache_rechecks_every_case_and_preserves_every_scoring_pose`](../../tests/slam/test_radial_pose_refinement.py#L165)
- [`test_refined_pose_proof_is_still_not_navigation_evidence`](../../tests/slam/test_radial_pose_refinement.py#L190)

### [tests/slam/test_reference_evidence.py](../../tests/slam/test_reference_evidence.py)

Owner: [verification](catalogue.md#verification).

- [`pack`](../../tests/slam/test_reference_evidence.py#L18)
- [`inputs`](../../tests/slam/test_reference_evidence.py#L22)
- [`put_artifact`](../../tests/slam/test_reference_evidence.py#L50)
- [`artifact`](../../tests/slam/test_reference_evidence.py#L57)
- [`inspect`](../../tests/slam/test_reference_evidence.py#L61)
- [`test_complete_metadata_is_consistent_but_every_claim_class_remains_unavailable`](../../tests/slam/test_reference_evidence.py#L73)
- [`test_each_missing_role_or_payload_is_reported_unavailable`](../../tests/slam/test_reference_evidence.py#L89)
- [`test_missing_bundle_remains_unavailable_without_manufacturing_a_seed`](../../tests/slam/test_reference_evidence.py#L101)
- [`test_audit_record_cannot_serialize_an_invalid_age_diagnostic`](../../tests/slam/test_reference_evidence.py#L110)
- [`test_corrupt_payload_latches_invalid_and_later_good_packet_cannot_repair`](../../tests/slam/test_reference_evidence.py#L117)
- [`test_supporting_documents_are_required_and_content_bound_but_not_trusted`](../../tests/slam/test_reference_evidence.py#L130)
- [`test_cross_identity_binding_is_invalid_even_when_artifact_hash_is_correct`](../../tests/slam/test_reference_evidence.py#L148)
- [`test_invalid_artifact_schema_claim_units_or_extra_bounds_are_rejected`](../../tests/slam/test_reference_evidence.py#L168)
- [`test_invalid_capture_numbers_are_rejected_and_snapshot_stays_json_safe`](../../tests/slam/test_reference_evidence.py#L178)
- [`test_invalid_decision_time_is_json_safe`](../../tests/slam/test_reference_evidence.py#L185)
- [`test_capture_sequence_must_be_nonnegative_integer`](../../tests/slam/test_reference_evidence.py#L192)
- [`test_inclusive_ten_ms_age_boundary_includes_clock_uncertainty`](../../tests/slam/test_reference_evidence.py#L202)
- [`test_artifact_validity_covers_earliest_exposure_through_decision`](../../tests/slam/test_reference_evidence.py#L215)
- [`test_invalid_artifact_validity_numbers_are_rejected`](../../tests/slam/test_reference_evidence.py#L226)
- [`test_future_exposure_receive_order_and_backward_decision_are_rejected`](../../tests/slam/test_reference_evidence.py#L234)
- [`test_replayed_capture_id_is_detected_after_an_intervening_fresh_packet`](../../tests/slam/test_reference_evidence.py#L243)
- [`test_nonincreasing_capture_counter_and_exposure_are_rejected`](../../tests/slam/test_reference_evidence.py#L253)
- [`test_stationary_or_relabelled_frozen_rgb_cannot_be_distinguished_by_metadata`](../../tests/slam/test_reference_evidence.py#L264)
- [`test_image_hash_binds_pixels_shape_dtype_and_channel_convention`](../../tests/slam/test_reference_evidence.py#L280)
- [`test_duplicate_json_keys_nonfinite_constants_and_invalid_utf8_are_rejected`](../../tests/slam/test_reference_evidence.py#L294)
- [`test_context_and_configuration_identity_are_explicit_and_do_not_reset_maps_or_rank`](../../tests/slam/test_reference_evidence.py#L305)
- [`test_reproducible_synthetic_audit_report`](../../tests/slam/test_reference_evidence.py#L335)

### [tests/slam/test_registry.py](../../tests/slam/test_registry.py)

Owner: [verification](catalogue.md#verification).

- [`clear_registry`](../../tests/slam/test_registry.py#L12)
- [`_MockBackend`](../../tests/slam/test_registry.py#L19)
- [`_MockBackend.__init__`](../../tests/slam/test_registry.py#L25)
- [`_MockBackend.process_frame`](../../tests/slam/test_registry.py#L28)
- [`_MockBackend.reset`](../../tests/slam/test_registry.py#L34)
- [`_MockBackend.get_global_cloud`](../../tests/slam/test_registry.py#L37)
- [`_MockBackend.get_poses`](../../tests/slam/test_registry.py#L40)
- [`_MockBackend.num_frames_processed`](../../tests/slam/test_registry.py#L44)
- [`test_register_and_list`](../../tests/slam/test_registry.py#L48)
- [`test_create_backend`](../../tests/slam/test_registry.py#L61)
- [`test_create_default`](../../tests/slam/test_registry.py#L72)
- [`test_create_unknown_raises`](../../tests/slam/test_registry.py#L82)
- [`test_decorator_registers`](../../tests/slam/test_registry.py#L88)
- [`test_unavailable_backend`](../../tests/slam/test_registry.py#L100)
- [`test_parameter_schema_in_listing`](../../tests/slam/test_registry.py#L110)
- [`test_capabilities_in_listing`](../../tests/slam/test_registry.py#L120)

### [tests/slam/test_rgb_proof_diagnostic.py](../../tests/slam/test_rgb_proof_diagnostic.py)

Owner: [verification](catalogue.md#verification).

- [`premises`](../../tests/slam/test_rgb_proof_diagnostic.py#L37)
- [`context`](../../tests/slam/test_rgb_proof_diagnostic.py#L43)
- [`metadata`](../../tests/slam/test_rgb_proof_diagnostic.py#L48)
- [`candidate`](../../tests/slam/test_rgb_proof_diagnostic.py#L67)
- [`test_measured_corner_order_and_all_branches_are_transferred_without_pose_prior`](../../tests/slam/test_rgb_proof_diagnostic.py#L72)
- [`test_missing_or_malformed_measured_corners_are_not_replaced`](../../tests/slam/test_rgb_proof_diagnostic.py#L92)
- [`Clock`](../../tests/slam/test_rgb_proof_diagnostic.py#L111)
- [`Clock.__init__`](../../tests/slam/test_rgb_proof_diagnostic.py#L112)
- [`Clock.__call__`](../../tests/slam/test_rgb_proof_diagnostic.py#L115)
- [`fake_run`](../../tests/slam/test_rgb_proof_diagnostic.py#L119)
- [`assert_unavailable`](../../tests/slam/test_rgb_proof_diagnostic.py#L170)
- [`test_fresh_synthetic_metadata_and_successful_proof_still_cannot_authorize`](../../tests/slam/test_rgb_proof_diagnostic.py#L181)
- [`test_exact_decimal_10ms_boundary_without_timing_epsilon`](../../tests/slam/test_rgb_proof_diagnostic.py#L199)
- [`test_audit_overhead_can_expire_an_otherwise_fresh_proof`](../../tests/slam/test_rgb_proof_diagnostic.py#L205)
- [`test_artifact_must_cover_the_end_of_audit_as_well_as_the_proof`](../../tests/slam/test_rgb_proof_diagnostic.py#L215)
- [`test_missing_metadata_and_source_algorithm_failures_keep_null_bounds`](../../tests/slam/test_rgb_proof_diagnostic.py#L225)
- [`test_expired_inputs_and_replay_are_never_carried_forward`](../../tests/slam/test_rgb_proof_diagnostic.py#L231)
- [`test_invalid_or_backward_clock_cannot_report_a_timely_result`](../../tests/slam/test_rgb_proof_diagnostic.py#L242)
- [`test_replay_label_does_not_establish_acquisition_or_exposure_trust`](../../tests/slam/test_rgb_proof_diagnostic.py#L248)
- [`test_mismatched_numerical_world_is_rejected_before_acquisition`](../../tests/slam/test_rgb_proof_diagnostic.py#L260)
- [`test_slow_wall_work_with_zero_simulated_age_is_only_declared_fresh`](../../tests/slam/test_rgb_proof_diagnostic.py#L271)
- [`test_fast_wall_work_cannot_make_a_stale_simulation_capture_fresh`](../../tests/slam/test_rgb_proof_diagnostic.py#L282)
- [`test_simulation_clock_error_counts_toward_exact_10ms_limit`](../../tests/slam/test_rgb_proof_diagnostic.py#L293)
- [`test_bad_simulation_clock_never_falls_back_to_valid_wall_time`](../../tests/slam/test_rgb_proof_diagnostic.py#L300)
- [`test_invalid_simulation_clock_at_start_prevents_acquisition`](../../tests/slam/test_rgb_proof_diagnostic.py#L310)
- [`test_only_simulation_time_advancing_during_audit_expires_capture`](../../tests/slam/test_rgb_proof_diagnostic.py#L317)
- [`test_renderer_acquisition_through_conditional_proof_reports_every_timed_outcome`](../../tests/slam/test_rgb_proof_diagnostic.py#L327)

### [tests/slam/test_simulator_sensor_bounds.py](../../tests/slam/test_simulator_sensor_bounds.py)

Owner: [verification](catalogue.md#verification).

- [`assert_unavailable`](../../tests/slam/test_simulator_sensor_bounds.py#L26)
- [`static_frustum`](../../tests/slam/test_simulator_sensor_bounds.py#L34)
- [`budgets`](../../tests/slam/test_simulator_sensor_bounds.py#L51)
- [`test_every_frozen_budget_is_reported_without_operational_permission`](../../tests/slam/test_simulator_sensor_bounds.py#L84)
- [`test_exact_generated_depths_cover_adverse_raw_errors_and_host_source_arithmetic`](../../tests/slam/test_simulator_sensor_bounds.py#L96)
- [`test_actual_clip_development_budget_encloses_adverse_endpoint_and_interior_values`](../../tests/slam/test_simulator_sensor_bounds.py#L102)
- [`check_exact_depth`](../../tests/slam/test_simulator_sensor_bounds.py#L106)
- [`test_pinned_installed_renderer_is_exercised_with_mocked_raw_readback`](../../tests/slam/test_simulator_sensor_bounds.py#L141)
- [`test_unknown_raw_error_is_missing_rather_than_assumed_zero`](../../tests/slam/test_simulator_sensor_bounds.py#L160)
- [`test_even_exact_ideal_subcomponent_results_are_refused_by_navigation`](../../tests/slam/test_simulator_sensor_bounds.py#L170)
- [`test_invalid_or_singular_depth_premises_cannot_publish_bounds`](../../tests/slam/test_simulator_sensor_bounds.py#L187)
- [`test_subnormal_coefficient_regime_and_raw_singularity_are_explicit`](../../tests/slam/test_simulator_sensor_bounds.py#L193)
- [`test_actual_frustum_ray_radius_encloses_independent_grid_computations`](../../tests/slam/test_simulator_sensor_bounds.py#L203)
- [`test_unsupported_frustum_domains_have_no_numeric_ray_bound`](../../tests/slam/test_simulator_sensor_bounds.py#L223)
- [`test_asymmetric_frustum_is_retained_as_an_explicit_discrepancy`](../../tests/slam/test_simulator_sensor_bounds.py#L231)
- [`test_open3d_float_depth_unprojection_preserves_metric_units_and_integer_centers`](../../tests/slam/test_simulator_sensor_bounds.py#L240)

### [tests/slam/test_slam_pipeline.py](../../tests/slam/test_slam_pipeline.py)

Owner: [verification](catalogue.md#verification).

- [`_make_frame`](../../tests/slam/test_slam_pipeline.py#L12)
- [`test_slam_processes_frames`](../../tests/slam/test_slam_pipeline.py#L23)
- [`test_point_cloud_output`](../../tests/slam/test_slam_pipeline.py#L46)

### [tests/slam/test_subprocess_bridge.py](../../tests/slam/test_subprocess_bridge.py)

Owner: [verification](catalogue.md#verification).

- [`_FakeIMU`](../../tests/slam/test_subprocess_bridge.py#L22)
- [`_make_bridge`](../../tests/slam/test_subprocess_bridge.py#L29)
- [`_make_reply`](../../tests/slam/test_subprocess_bridge.py#L39)
- [`TestStartProcess`](../../tests/slam/test_subprocess_bridge.py#L50)
- [`TestStartProcess.test_start_creates_zmq_pair_and_spawns`](../../tests/slam/test_subprocess_bridge.py#L54)
- [`TestSendFrameMultipart`](../../tests/slam/test_subprocess_bridge.py#L72)
- [`TestSendFrameMultipart.test_multipart_structure`](../../tests/slam/test_subprocess_bridge.py#L76)
- [`TestSendFrameResult`](../../tests/slam/test_subprocess_bridge.py#L111)
- [`TestSendFrameResult.test_returns_slam_result`](../../tests/slam/test_subprocess_bridge.py#L115)
- [`TestTimeout`](../../tests/slam/test_subprocess_bridge.py#L143)
- [`TestTimeout.test_timeout_returns_none`](../../tests/slam/test_subprocess_bridge.py#L147)
- [`TestZMQError`](../../tests/slam/test_subprocess_bridge.py#L170)
- [`TestZMQError.test_zmq_error_returns_none`](../../tests/slam/test_subprocess_bridge.py#L174)
- [`TestKillProcess`](../../tests/slam/test_subprocess_bridge.py#L197)
- [`TestKillProcess.test_kill_cleans_socket`](../../tests/slam/test_subprocess_bridge.py#L202)
- [`TestUniqueEndpoint`](../../tests/slam/test_subprocess_bridge.py#L226)
- [`TestUniqueEndpoint.test_default_endpoint_contains_pid`](../../tests/slam/test_subprocess_bridge.py#L230)
- [`TestUniqueEndpoint.test_two_bridges_have_different_endpoints`](../../tests/slam/test_subprocess_bridge.py#L236)
- [`TestIMUPacking`](../../tests/slam/test_subprocess_bridge.py#L248)
- [`TestIMUPacking.test_imu_packed_as_part3`](../../tests/slam/test_subprocess_bridge.py#L252)
- [`TestNoIMU`](../../tests/slam/test_subprocess_bridge.py#L289)
- [`TestNoIMU.test_no_imu_none`](../../tests/slam/test_subprocess_bridge.py#L293)
- [`TestShutdown`](../../tests/slam/test_subprocess_bridge.py#L320)
- [`TestShutdown.test_shutdown_cleans_everything`](../../tests/slam/test_subprocess_bridge.py#L324)
- [`TestPortableTransport`](../../tests/slam/test_subprocess_bridge.py#L340)
- [`TestPortableTransport.test_default_falls_back_to_bound_loopback`](../../tests/slam/test_subprocess_bridge.py#L343)
- [`TestPortableTransport.test_explicit_unsupported_ipc_is_actionable`](../../tests/slam/test_subprocess_bridge.py#L359)
- [`TestPortableTransport.test_bind_failure_closes_resources`](../../tests/slam/test_subprocess_bridge.py#L367)
- [`TestPortableTransport.test_spawn_failure_closes_resources`](../../tests/slam/test_subprocess_bridge.py#L382)
- [`TestPortableTransport.test_spawn_failure_removes_ipc_file`](../../tests/slam/test_subprocess_bridge.py#L397)
- [`TestPortableTransport.test_failed_bind_does_not_unlink_unowned_ipc_file`](../../tests/slam/test_subprocess_bridge.py#L404)
- [`TestPortableTransport.test_tcp_round_trip_with_real_worker`](../../tests/slam/test_subprocess_bridge.py#L415)
- [`TestPortableTransport.test_unconnected_worker_times_out_on_send`](../../tests/slam/test_subprocess_bridge.py#L450)

### [tests/slam/test_surface_odometry.py](../../tests/slam/test_surface_odometry.py)

Owner: [verification](catalogue.md#verification).

- [`plane_cloud`](../../tests/slam/test_surface_odometry.py#L11)
- [`test_wall_rotation_does_not_invent_sideways_camera_motion`](../../tests/slam/test_surface_odometry.py#L19)
- [`test_wall_tangent_translation_remains_unobserved`](../../tests/slam/test_surface_odometry.py#L31)
- [`test_surface_preparation_preserves_input_and_rejects_lines`](../../tests/slam/test_surface_odometry.py#L40)
- [`test_missing_correspondences_do_not_claim_a_pose_update`](../../tests/slam/test_surface_odometry.py#L52)

### [tests/slam/test_svopro_backend.py](../../tests/slam/test_svopro_backend.py)

Owner: [verification](catalogue.md#verification).

- [`mock_intrinsics`](../../tests/slam/test_svopro_backend.py#L25)
- [`synthetic_frame`](../../tests/slam/test_svopro_backend.py#L30)
- [`mock_bridge`](../../tests/slam/test_svopro_backend.py#L40)
- [`backend`](../../tests/slam/test_svopro_backend.py#L56)
- [`TestSVOProCapabilities`](../../tests/slam/test_svopro_backend.py#L73)
- [`TestSVOProCapabilities.test_supports_imu_false`](../../tests/slam/test_svopro_backend.py#L76)
- [`TestSVOProCapabilities.test_outputs_dense_true`](../../tests/slam/test_svopro_backend.py#L80)
- [`TestSVOProCapabilities.test_supports_loop_closure_false`](../../tests/slam/test_svopro_backend.py#L84)
- [`TestSVOProCapabilities.test_supports_stereo_false`](../../tests/slam/test_svopro_backend.py#L88)
- [`TestSVOProCapabilities.test_parameter_schema_has_mode`](../../tests/slam/test_svopro_backend.py#L92)
- [`TestSVOProCapabilities.test_parameter_schema_has_hang_timeout`](../../tests/slam/test_svopro_backend.py#L98)
- [`TestSVOProProcessFrame`](../../tests/slam/test_svopro_backend.py#L104)
- [`TestSVOProProcessFrame.test_sends_frame_without_imu`](../../tests/slam/test_svopro_backend.py#L107)
- [`TestSVOProProcessFrame.test_seeds_gt_offset_from_first_frame`](../../tests/slam/test_svopro_backend.py#L118)
- [`TestSVOProProcessFrame.test_applies_mujoco_from_optical_transform`](../../tests/slam/test_svopro_backend.py#L125)
- [`TestSVOProProcessFrame.test_generates_dense_cloud_from_depth`](../../tests/slam/test_svopro_backend.py#L135)
- [`TestSVOProProcessFrame.test_crash_returns_lost`](../../tests/slam/test_svopro_backend.py#L143)
- [`TestSVOProProcessFrame.test_returns_slam_result`](../../tests/slam/test_svopro_backend.py#L149)
- [`TestSVOProReset`](../../tests/slam/test_svopro_backend.py#L156)
- [`TestSVOProReset.test_reset_restarts_bridge`](../../tests/slam/test_svopro_backend.py#L159)
- [`TestSVOProRegistry`](../../tests/slam/test_svopro_backend.py#L169)
- [`TestSVOProRegistry.test_svopro_in_init`](../../tests/slam/test_svopro_backend.py#L172)

### [tests/slam/test_uncertainty.py](../../tests/slam/test_uncertainty.py)

Owner: [verification](catalogue.md#verification).

- [`observe`](../../tests/slam/test_uncertainty.py#L11)
- [`test_seed_rejection_recovery_and_reset_preserve_provenance_without_bounds`](../../tests/slam/test_uncertainty.py#L15)
- [`test_invalid_time_is_json_safe_and_cannot_recover_from_later_good_match`](../../tests/slam/test_uncertainty.py#L35)
- [`test_rank_loss_and_correlated_repetitions_never_create_accuracy_evidence`](../../tests/slam/test_uncertainty.py#L46)
- [`test_provider_adapter_is_rejected_by_map_consumer`](../../tests/slam/test_uncertainty.py#L58)
- [`test_unseeded_accepted_transform_does_not_create_absolute_reference`](../../tests/slam/test_uncertainty.py#L67)
- [`test_pipeline_tracks_real_rejection_and_reset_without_reading_live_truth`](../../tests/slam/test_uncertainty.py#L72)
- [`test_paired_world_counterexamples_and_real_solver`](../../tests/slam/test_uncertainty.py#L96)

### [tests/slam/test_visibility_enclosure.py](../../tests/slam/test_visibility_enclosure.py)

Owner: [verification](catalogue.md#verification).

- [`fixed`](../../tests/slam/test_visibility_enclosure.py#L25)
- [`evaluate`](../../tests/slam/test_visibility_enclosure.py#L29)
- [`contains`](../../tests/slam/test_visibility_enclosure.py#L33)
- [`exact_first_hit`](../../tests/slam/test_visibility_enclosure.py#L37)
- [`save_report`](../../tests/slam/test_visibility_enclosure.py#L56)
- [`test_missing_complete_cover_erases_first_depth_and_free_prefix_claims`](../../tests/slam/test_visibility_enclosure.py#L66)
- [`test_optional_foreground_retains_both_branches_despite_exact_wall_point`](../../tests/slam/test_visibility_enclosure.py#L76)
- [`test_full_foreground_caps_all_first_hits_and_excludes_wall_branch`](../../tests/slam/test_visibility_enclosure.py#L89)
- [`test_definitely_missed_foreground_does_not_remove_wall`](../../tests/slam/test_visibility_enclosure.py#L95)
- [`test_inner_occupancy_caps_uncertain_front_without_using_outer_as_guaranteed`](../../tests/slam/test_visibility_enclosure.py#L100)
- [`test_individually_insufficient_inner_witness_does_not_claim_a_miss_exists`](../../tests/slam/test_visibility_enclosure.py#L111)
- [`test_empty_cover_and_objects_past_limit_retain_no_hit_and_domain_boundary`](../../tests/slam/test_visibility_enclosure.py#L124)
- [`test_signed_and_zero_slopes_closed_grazing_and_next_float`](../../tests/slam/test_visibility_enclosure.py#L133)
- [`test_rounding_encloses_exact_depth_and_shortens_open_prefix`](../../tests/slam/test_visibility_enclosure.py#L144)
- [`test_union_merges_overlaps_but_preserves_disjoint_branches`](../../tests/slam/test_visibility_enclosure.py#L158)
- [`test_invalid_occupancy_envelopes_are_rejected`](../../tests/slam/test_visibility_enclosure.py#L174)
- [`test_invalid_ray_domain_or_cover_premise_produces_no_claim`](../../tests/slam/test_visibility_enclosure.py#L188)
- [`test_exact_grid_of_worlds_never_escapes_outer_union_or_enters_clear_prefix`](../../tests/slam/test_visibility_enclosure.py#L194)
- [`test_archived_geometry_pair_retains_visibility_branches_without_rendering`](../../tests/slam/test_visibility_enclosure.py#L223)
- [`test_conditional_complete_cover_cannot_promote_metric_evidence_or_consumer`](../../tests/slam/test_visibility_enclosure.py#L283)

### [tests/smoke/__init__.py](../../tests/smoke/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/smoke/test_detector_rss.py](../../tests/smoke/test_detector_rss.py)

Owner: [verification](catalogue.md#verification).

- [`_psutil_available`](../../tests/smoke/test_detector_rss.py#L35)
- [`_iter_available_backends`](../../tests/smoke/test_detector_rss.py#L49)
- [`fixture_frame`](../../tests/smoke/test_detector_rss.py#L60)
- [`test_rss_growth_bounded`](../../tests/smoke/test_detector_rss.py#L74)

### [tests/test_licenses_md.py](../../tests/test_licenses_md.py)

Owner: [verification](catalogue.md#verification).

- [`test_licenses_md_exists`](../../tests/test_licenses_md.py#L14)
- [`test_boxer_cc_by_nc_present`](../../tests/test_licenses_md.py#L18)
- [`test_agpl_apache_mit_entries_present`](../../tests/test_licenses_md.py#L24)
- [`test_nc_compliance_section_present`](../../tests/test_licenses_md.py#L32)

### [tests/test_locomotion_benchmark_docs.py](../../tests/test_locomotion_benchmark_docs.py)

Owner: [verification](catalogue.md#verification).

- [`test_readme_links_locomotion_benchmark_guide_and_artifacts`](../../tests/test_locomotion_benchmark_docs.py#L23)
- [`test_locomotion_benchmark_guide_required_content`](../../tests/test_locomotion_benchmark_docs.py#L32)
- [`test_controller_family_matrix_required_content`](../../tests/test_locomotion_benchmark_docs.py#L58)
- [`test_locomotion_rationale_link_and_current_method`](../../tests/test_locomotion_benchmark_docs.py#L77)
- [`test_residual_policy_documentation_matches_registry_action_mode`](../../tests/test_locomotion_benchmark_docs.py#L91)
- [`test_wbc_documentation_matches_registry_deferred_action_contract`](../../tests/test_locomotion_benchmark_docs.py#L109)
- [`test_locomotion_benchmark_guide_states_evaluator_action_mode_contract`](../../tests/test_locomotion_benchmark_docs.py#L133)
- [`test_doc_guard_source_stays_content_only`](../../tests/test_locomotion_benchmark_docs.py#L144)

### [tests/test_main_args.py](../../tests/test_main_args.py)

Owner: [verification](catalogue.md#verification).

- [`_FakePlatformMetadata`](../../tests/test_main_args.py#L23)
- [`_FakePlatformMetadata.to_wire`](../../tests/test_main_args.py#L27)
- [`_FakeBridge`](../../tests/test_main_args.py#L31)
- [`_FakeBridge.__init__`](../../tests/test_main_args.py#L34)
- [`_FakeBridge.stop`](../../tests/test_main_args.py#L37)
- [`_FakeCoordinator`](../../tests/test_main_args.py#L41)
- [`_FakeCoordinator.__init__`](../../tests/test_main_args.py#L46)
- [`_FakeCoordinator.handle_command`](../../tests/test_main_args.py#L51)
- [`_FakeCoordinator.reset_merger`](../../tests/test_main_args.py#L54)
- [`_FakeCoordinator.set_viz`](../../tests/test_main_args.py#L57)
- [`_FakeCoordinator.set_freeze_motion`](../../tests/test_main_args.py#L60)
- [`_FakeCoordinator.run`](../../tests/test_main_args.py#L63)
- [`_FakeCoordinator.request_stop`](../../tests/test_main_args.py#L66)
- [`test_parser_accepts_boxer_at_startup`](../../tests/test_main_args.py#L70)
- [`test_web_mode_passes_bridge_platform_metadata_to_create_app`](../../tests/test_main_args.py#L80)
- [`test_web_mode_registers_builtin_slam_backends_before_robot_creation`](../../tests/test_main_args.py#L201)
- [`test_eval_locomotion_parser_accepts_repeatable_matrix_flags`](../../tests/test_main_args.py#L272)
- [`test_eval_locomotion_parser_uses_none_for_scalar_overrides_until_explicit`](../../tests/test_main_args.py#L301)
- [`test_eval_locomotion_help_lists_artifact_flags`](../../tests/test_main_args.py#L316)
- [`test_eval_locomotion_help_lists_action_mode_contract`](../../tests/test_main_args.py#L346)
- [`test_eval_locomotion_matrix_config_action_mode_fails_fast_before_artifacts`](../../tests/test_main_args.py#L368)
- [`test_eval_locomotion_matrix_config_scalars_are_honored_without_cli_overrides`](../../tests/test_main_args.py#L411)
- [`test_eval_locomotion_explicit_cli_scalars_override_matrix_config`](../../tests/test_main_args.py#L492)
- [`test_eval_locomotion_is_not_a_control_choice`](../../tests/test_main_args.py#L575)
- [`test_labeled_eval_set_flag_raises_not_implemented`](../../tests/test_main_args.py#L596)

### [tests/test_main_platform_args.py](../../tests/test_main_platform_args.py)

Owner: [verification](catalogue.md#verification).

- [`test_platform_arg_parses_agibot_x2`](../../tests/test_main_platform_args.py#L7)
- [`test_platform_arg_parses_agibot_x2_custom_paths`](../../tests/test_main_platform_args.py#L15)
- [`test_platform_arg_defaults_to_go2`](../../tests/test_main_platform_args.py#L41)
- [`test_platform_config_is_empty_for_go2`](../../tests/test_main_platform_args.py#L49)
- [`test_platform_config_for_agibot_x2_includes_model_dir_only_by_default`](../../tests/test_main_platform_args.py#L55)
- [`test_platform_config_for_agibot_x2_includes_controller_when_provided`](../../tests/test_main_platform_args.py#L61)

### [tests/test_provenance.py](../../tests/test_provenance.py)

Owner: [verification](catalogue.md#verification).

- [`ProvenanceTests`](../../tests/test_provenance.py#L14)
- [`ProvenanceTests.setUp`](../../tests/test_provenance.py#L15)
- [`ProvenanceTests.cleanup`](../../tests/test_provenance.py#L41)
- [`ProvenanceTests.component`](../../tests/test_provenance.py#L48)
- [`ProvenanceTests.errors`](../../tests/test_provenance.py#L55)
- [`ProvenanceTests.save`](../../tests/test_provenance.py#L58)
- [`ProvenanceTests.test_valid_inventory_and_methods`](../../tests/test_provenance.py#L62)
- [`ProvenanceTests.test_numerical_change_with_same_symbol_requires_review`](../../tests/test_provenance.py#L66)
- [`ProvenanceTests.test_new_file_is_not_silently_owned_by_directory`](../../tests/test_provenance.py#L70)
- [`ProvenanceTests.test_cpp_and_workflow_changes_are_in_scope`](../../tests/test_provenance.py#L76)
- [`ProvenanceTests.test_deleted_file_and_receipt_are_reported`](../../tests/test_provenance.py#L84)
- [`ProvenanceTests.test_missing_evidence_is_reported`](../../tests/test_provenance.py#L90)
- [`ProvenanceTests.test_missing_symbol_is_reported_even_with_fresh_digest`](../../tests/test_provenance.py#L94)
- [`ProvenanceTests.test_missing_and_misclassified_sources_are_reported`](../../tests/test_provenance.py#L98)
- [`ProvenanceTests.test_duplicate_owner_and_reassignment_require_review`](../../tests/test_provenance.py#L104)
- [`ProvenanceTests.test_dependency_cycle_is_reported`](../../tests/test_provenance.py#L110)
- [`ProvenanceTests.test_line_endings_do_not_create_false_drift`](../../tests/test_provenance.py#L115)
- [`ProvenanceTests.test_repository_path_escape_is_rejected`](../../tests/test_provenance.py#L120)
- [`ProvenanceTests.test_render_is_deterministic_and_keeps_unknown_publication_explicit`](../../tests/test_provenance.py#L125)
- [`ProvenanceTests.test_render_and_check_cannot_refresh_stale_source`](../../tests/test_provenance.py#L133)
- [`ProvenanceTests.test_generated_documentation_drift_is_reported`](../../tests/test_provenance.py#L145)
- [`ProvenanceTests.test_review_updates_only_explicitly_selected_component`](../../tests/test_provenance.py#L154)

### [tests/tracking/__init__.py](../../tests/tracking/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/tracking/test_bytetrack_association.py](../../tests/tracking/test_bytetrack_association.py)

Owner: [verification](catalogue.md#verification).

- [`_repopulate_registry`](../../tests/tracking/test_bytetrack_association.py#L19)
- [`_make_box`](../../tests/tracking/test_bytetrack_association.py#L30)
- [`_make_envelope`](../../tests/tracking/test_bytetrack_association.py#L47)
- [`test_within_gate_match`](../../tests/tracking/test_bytetrack_association.py#L60)
- [`test_cross_gate_miss`](../../tests/tracking/test_bytetrack_association.py#L76)
- [`test_class_gate_prevents_cross_class_match`](../../tests/tracking/test_bytetrack_association.py#L93)
- [`test_multi_object_disambiguation`](../../tests/tracking/test_bytetrack_association.py#L107)
- [`test_empty_detections`](../../tests/tracking/test_bytetrack_association.py#L128)
- [`test_hungarian_optimal_assignment`](../../tests/tracking/test_bytetrack_association.py#L136)

### [tests/tracking/test_bytetrack_tracker.py](../../tests/tracking/test_bytetrack_tracker.py)

Owner: [verification](catalogue.md#verification).

- [`_repopulate_registry`](../../tests/tracking/test_bytetrack_tracker.py#L20)
- [`_make_box`](../../tests/tracking/test_bytetrack_tracker.py#L32)
- [`_make_envelope`](../../tests/tracking/test_bytetrack_tracker.py#L49)
- [`test_stationary_chair_keeps_single_track_id_100_frames`](../../tests/tracking/test_bytetrack_tracker.py#L62)
- [`test_track_creation_respects_track_thresh`](../../tests/tracking/test_bytetrack_tracker.py#L78)
- [`test_track_deletion_after_frame_gap`](../../tests/tracking/test_bytetrack_tracker.py#L88)
- [`test_geometry_fields_not_mutated`](../../tests/tracking/test_bytetrack_tracker.py#L110)
- [`test_capture_pose_timestamp_preserved`](../../tests/tracking/test_bytetrack_tracker.py#L126)
- [`test_reset_clears_all_tracks`](../../tests/tracking/test_bytetrack_tracker.py#L140)
- [`test_parameter_schema_keys`](../../tests/tracking/test_bytetrack_tracker.py#L158)
- [`test_capabilities`](../../tests/tracking/test_bytetrack_tracker.py#L171)
- [`test_bytetrack_in_registry_list_backends`](../../tests/tracking/test_bytetrack_tracker.py#L180)

### [tests/tracking/test_tracker_registry.py](../../tests/tracking/test_tracker_registry.py)

Owner: [verification](catalogue.md#verification).

- [`_repopulate_registry`](../../tests/tracking/test_tracker_registry.py#L20)
- [`_make_envelope`](../../tests/tracking/test_tracker_registry.py#L34)
- [`test_tracker_registry_lists_none`](../../tests/tracking/test_tracker_registry.py#L64)
- [`test_none_tracker_stamps_monotonic_ids`](../../tests/tracking/test_tracker_registry.py#L76)
- [`test_none_tracker_preserves_capture_pose_and_timestamp`](../../tests/tracking/test_tracker_registry.py#L91)
- [`test_tracker_registry_create_unknown_raises`](../../tests/tracking/test_tracker_registry.py#L104)
- [`test_tracker_registry_reload_after_clear`](../../tests/tracking/test_tracker_registry.py#L109)

### [tests/web/__init__.py](../../tests/web/__init__.py)

Owner: [verification](catalogue.md#verification).


### [tests/web/test_merge_routes.py](../../tests/web/test_merge_routes.py)

Owner: [verification](catalogue.md#verification).

- [`_ensure_icp_union_registered`](../../tests/web/test_merge_routes.py#L14)
- [`client`](../../tests/web/test_merge_routes.py#L24)
- [`test_list_merge_strategies`](../../tests/web/test_merge_routes.py#L39)
- [`test_list_merge_strategies_icp_union_fields`](../../tests/web/test_merge_routes.py#L49)
- [`test_select_merge_strategy_valid`](../../tests/web/test_merge_routes.py#L59)
- [`test_select_merge_strategy_unknown_returns_404`](../../tests/web/test_merge_routes.py#L68)
- [`test_select_merge_strategy_unavailable_returns_400`](../../tests/web/test_merge_routes.py#L74)
- [`test_get_active_merge_strategy`](../../tests/web/test_merge_routes.py#L82)
- [`test_patch_merge_params`](../../tests/web/test_merge_routes.py#L92)
- [`test_select_merge_strategy_sets_pending_and_calls_callback`](../../tests/web/test_merge_routes.py#L102)

### [tests/web/test_mesh_reconstruction.py](../../tests/web/test_mesh_reconstruction.py)

Owner: [verification](catalogue.md#verification).

- [`TestReconstructMeshHappyPath`](../../tests/web/test_mesh_reconstruction.py#L25)
- [`TestReconstructMeshHappyPath.test_reconstruct_mesh_returns_vertices_and_faces`](../../tests/web/test_mesh_reconstruction.py#L28)
- [`TestReconstructMeshHappyPath.test_reconstruct_mesh_too_few_points_returns_empty`](../../tests/web/test_mesh_reconstruction.py#L48)
- [`TestReconstructMeshHappyPath.test_reconstruct_mesh_available_returns_true`](../../tests/web/test_mesh_reconstruction.py#L58)
- [`TestReconstructMeshUnavailable`](../../tests/web/test_mesh_reconstruction.py#L63)
- [`TestReconstructMeshUnavailable.test_reconstruct_mesh_raises_when_unavailable`](../../tests/web/test_mesh_reconstruction.py#L66)
- [`TestReconstructMeshUnavailable.test_reconstruct_mesh_available_false_when_unavailable`](../../tests/web/test_mesh_reconstruction.py#L89)

### [tests/web/test_metrics_tracker.py](../../tests/web/test_metrics_tracker.py)

Owner: [verification](catalogue.md#verification).

- [`TestMetricsTracker`](../../tests/web/test_metrics_tracker.py#L15)
- [`TestMetricsTracker.test_record_frame_stores_ms_and_status`](../../tests/web/test_metrics_tracker.py#L16)
- [`TestMetricsTracker.test_record_drift_appends_to_ring_buffer`](../../tests/web/test_metrics_tracker.py#L24)
- [`TestMetricsTracker.test_ring_buffer_evicts_oldest`](../../tests/web/test_metrics_tracker.py#L33)
- [`TestMetricsTracker.test_get_robot_metrics_returns_full_dict`](../../tests/web/test_metrics_tracker.py#L45)
- [`TestMetricsTracker.test_get_histories_returns_per_robot_arrays`](../../tests/web/test_metrics_tracker.py#L64)
- [`TestMetricsTracker.test_capture_baseline_snapshots_metrics`](../../tests/web/test_metrics_tracker.py#L79)
- [`TestMetricsTracker.test_get_stats_payload_structure`](../../tests/web/test_metrics_tracker.py#L89)
- [`TestMetricsTracker.test_capture_baseline_none_when_no_metrics`](../../tests/web/test_metrics_tracker.py#L102)
- [`TestMetricsTracker.test_record_frame_unknown_robot_initializes`](../../tests/web/test_metrics_tracker.py#L108)

### [tests/web/test_multi_robot_viz.py](../../tests/web/test_multi_robot_viz.py)

Owner: [verification](catalogue.md#verification).

- [`_make_robot_data`](../../tests/web/test_multi_robot_viz.py#L40)
- [`_find_log_call`](../../tests/web/test_multi_robot_viz.py#L62)
- [`_find_all_log_calls`](../../tests/web/test_multi_robot_viz.py#L71)
- [`_reset_mocks`](../../tests/web/test_multi_robot_viz.py#L82)
- [`TestBlueprintLayout`](../../tests/web/test_multi_robot_viz.py#L96)
- [`TestBlueprintLayout.test_blueprint_layout`](../../tests/web/test_multi_robot_viz.py#L97)
- [`TestMergedMap`](../../tests/web/test_multi_robot_viz.py#L128)
- [`TestMergedMap.test_log_merged_map`](../../tests/web/test_multi_robot_viz.py#L129)
- [`TestRobotPose`](../../tests/web/test_multi_robot_viz.py#L150)
- [`TestRobotPose.test_log_robot_pose`](../../tests/web/test_multi_robot_viz.py#L151)
- [`TestFadingTrail`](../../tests/web/test_multi_robot_viz.py#L173)
- [`TestFadingTrail.test_fading_trail`](../../tests/web/test_multi_robot_viz.py#L174)
- [`TestHeatmap`](../../tests/web/test_multi_robot_viz.py#L196)
- [`TestHeatmap.test_heatmap_removed`](../../tests/web/test_multi_robot_viz.py#L197)
- [`TestStatsHUD`](../../tests/web/test_multi_robot_viz.py#L214)
- [`TestStatsHUD.test_stats_hud`](../../tests/web/test_multi_robot_viz.py#L215)
- [`TestVoronoiPlane`](../../tests/web/test_multi_robot_viz.py#L244)
- [`TestVoronoiPlane.test_voronoi_plane`](../../tests/web/test_multi_robot_viz.py#L245)
- [`TestRobotPanels`](../../tests/web/test_multi_robot_viz.py#L275)
- [`TestRobotPanels.test_robot_panel_camera`](../../tests/web/test_multi_robot_viz.py#L276)
- [`TestRobotPanels.test_robot_panel_local_cloud`](../../tests/web/test_multi_robot_viz.py#L295)

### [tests/web/test_pipeline_routes.py](../../tests/web/test_pipeline_routes.py)

Owner: [verification](catalogue.md#verification).

- [`_reset_registries`](../../tests/web/test_pipeline_routes.py#L14)
- [`tmp_presets`](../../tests/web/test_pipeline_routes.py#L31)
- [`client`](../../tests/web/test_pipeline_routes.py#L61)
- [`_valid_graph`](../../tests/web/test_pipeline_routes.py#L71)
- [`test_apply_valid_config`](../../tests/web/test_pipeline_routes.py#L108)
- [`test_reject_cycle`](../../tests/web/test_pipeline_routes.py#L116)
- [`test_reject_unconnected`](../../tests/web/test_pipeline_routes.py#L132)
- [`test_preset_crud`](../../tests/web/test_pipeline_routes.py#L149)
- [`test_node_catalog`](../../tests/web/test_pipeline_routes.py#L171)
- [`test_builtin_presets`](../../tests/web/test_pipeline_routes.py#L181)

### [tests/web/test_platform_metadata_stream.py](../../tests/web/test_platform_metadata_stream.py)

Owner: [verification](catalogue.md#verification).

- [`test_stats_payload_contains_platform_runtime_state`](../../tests/web/test_platform_metadata_stream.py#L9)

### [tests/web/test_slam_routes.py](../../tests/web/test_slam_routes.py)

Owner: [verification](catalogue.md#verification).

- [`_ensure_icp_registered`](../../tests/web/test_slam_routes.py#L12)
- [`client`](../../tests/web/test_slam_routes.py#L23)
- [`test_list_backends`](../../tests/web/test_slam_routes.py#L34)
- [`test_list_backends_icp_capabilities`](../../tests/web/test_slam_routes.py#L44)
- [`test_list_backends_icp_parameter_schema`](../../tests/web/test_slam_routes.py#L52)
- [`test_select_valid_backend`](../../tests/web/test_slam_routes.py#L61)
- [`test_select_unknown_backend`](../../tests/web/test_slam_routes.py#L70)
- [`test_get_active`](../../tests/web/test_slam_routes.py#L76)
- [`test_patch_params_startup_only`](../../tests/web/test_slam_routes.py#L86)
- [`test_patch_params_unknown`](../../tests/web/test_slam_routes.py#L94)

### [tests/web/test_spawn_routes.py](../../tests/web/test_spawn_routes.py)

Owner: [verification](catalogue.md#verification).

- [`client_for`](../../tests/web/test_spawn_routes.py#L10)
- [`test_confirmation_preserves_platform_height_and_releases_startup_once`](../../tests/web/test_spawn_routes.py#L18)
- [`test_invalid_selection_does_not_release_simulation`](../../tests/web/test_spawn_routes.py#L31)
- [`test_overlapping_robots_are_rejected`](../../tests/web/test_spawn_routes.py#L37)
- [`test_non_finite_positions_cannot_release_simulation`](../../tests/web/test_spawn_routes.py#L44)
- [`test_restart_selection_works_without_startup_picker_and_preserves_height`](../../tests/web/test_spawn_routes.py#L51)
- [`test_restart_rejects_overlap_and_pending_startup`](../../tests/web/test_spawn_routes.py#L68)
- [`test_spawn_status_previews_match_bridge_heading_order_and_remain_available`](../../tests/web/test_spawn_routes.py#L80)
- [`test_scene_library_selection_is_atomic_until_confirmation`](../../tests/web/test_spawn_routes.py#L95)
- [`test_restart_scene_change_and_invalid_scene_rejection`](../../tests/web/test_spawn_routes.py#L108)
- [`test_geometry_endpoint_is_compiled_and_unknown_scene_is_404`](../../tests/web/test_spawn_routes.py#L125)

### [tests/web/test_streaming_viz.py](../../tests/web/test_streaming_viz.py)

Owner: [verification](catalogue.md#verification).

- [`TestWSMessage`](../../tests/web/test_streaming_viz.py#L35)
- [`TestWSMessage.test_robot_list_serializes`](../../tests/web/test_streaming_viz.py#L36)
- [`TestWSMessage.test_pose_update_includes_robot_id`](../../tests/web/test_streaming_viz.py#L43)
- [`TestWSMessage.test_robot_list_payload_contains_ids`](../../tests/web/test_streaming_viz.py#L53)
- [`TestConnectionManager`](../../tests/web/test_streaming_viz.py#L62)
- [`TestConnectionManager.test_broadcast_json_sends_to_all`](../../tests/web/test_streaming_viz.py#L64)
- [`TestConnectionManager.test_disconnect_removes_websocket`](../../tests/web/test_streaming_viz.py#L76)
- [`TestCameraFrame`](../../tests/web/test_streaming_viz.py#L88)
- [`TestCameraFrame.test_encode_produces_header_bytes`](../../tests/web/test_streaming_viz.py#L89)
- [`TestCameraFrame.test_encode_decode_roundtrip`](../../tests/web/test_streaming_viz.py#L100)
- [`TestCloudDelta`](../../tests/web/test_streaming_viz.py#L114)
- [`TestCloudDelta.test_new_voxels_returned`](../../tests/web/test_streaming_viz.py#L115)
- [`TestCloudDelta.test_no_new_voxels_returns_empty`](../../tests/web/test_streaming_viz.py#L122)
- [`TestCloudDelta.test_identical_input_empty_on_second_call`](../../tests/web/test_streaming_viz.py#L128)
- [`TestColorPalette`](../../tests/web/test_streaming_viz.py#L139)
- [`TestColorPalette.test_okabe_ito_index_0`](../../tests/web/test_streaming_viz.py#L140)
- [`TestColorPalette.test_okabe_ito_index_1`](../../tests/web/test_streaming_viz.py#L143)
- [`TestColorPalette.test_palette_wraps_around`](../../tests/web/test_streaming_viz.py#L146)
- [`TestColorPalette.test_color_array_robot_tint_mode`](../../tests/web/test_streaming_viz.py#L149)
- [`TestColorPalette.test_color_array_true_rgb_passthrough`](../../tests/web/test_streaming_viz.py#L157)
- [`TestTrajectoryMessage`](../../tests/web/test_streaming_viz.py#L167)
- [`TestTrajectoryMessage.test_trajectory_positions_and_alphas`](../../tests/web/test_streaming_viz.py#L168)
- [`_make_robot_data`](../../tests/web/test_streaming_viz.py#L188)
- [`TestWebStreamingViz`](../../tests/web/test_streaming_viz.py#L208)
- [`TestWebStreamingViz._make_viz`](../../tests/web/test_streaming_viz.py#L209)
- [`TestWebStreamingViz.test_update_produces_cloud_delta`](../../tests/web/test_streaming_viz.py#L217)
- [`TestWebStreamingViz.test_update_second_call_sends_delta_only`](../../tests/web/test_streaming_viz.py#L229)
- [`TestWebStreamingViz.test_update_sends_pose_per_robot`](../../tests/web/test_streaming_viz.py#L243)
- [`TestWebStreamingViz.test_update_sends_stats`](../../tests/web/test_streaming_viz.py#L256)
- [`TestWebStreamingViz.test_update_sends_trajectory_per_robot`](../../tests/web/test_streaming_viz.py#L269)
- [`TestWebStreamingViz.test_true_rgb_color_mode`](../../tests/web/test_streaming_viz.py#L290)
- [`TestWebStreamingViz.test_full_sync_after_interval`](../../tests/web/test_streaming_viz.py#L306)
- [`TestWebStreamingViz.test_stats_includes_slam_metrics`](../../tests/web/test_streaming_viz.py#L322)

### [tests/web/test_web_server.py](../../tests/web/test_web_server.py)

Owner: [verification](catalogue.md#verification).

- [`TestWebSocketServer`](../../tests/web/test_web_server.py#L17)
- [`TestWebSocketServer.test_ws_connect_receives_robot_list`](../../tests/web/test_web_server.py#L18)
- [`TestWebSocketServer.test_ws_connect_receives_platform_metadata_when_configured`](../../tests/web/test_web_server.py#L27)
- [`TestWebSocketServer.test_command_handling`](../../tests/web/test_web_server.py#L40)

## Scene fixtures, robot model XML and pipeline presets

### [data/benchmarks/exploration/branching_corridor.json](../../data/benchmarks/exploration/branching_corridor.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/benchmarks/exploration/branching_corridor.xml](../../data/benchmarks/exploration/branching_corridor.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/benchmarks/exploration/cluttered_room.json](../../data/benchmarks/exploration/cluttered_room.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/benchmarks/exploration/cluttered_room.xml](../../data/benchmarks/exploration/cluttered_room.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/benchmarks/exploration/connected_rooms.json](../../data/benchmarks/exploration/connected_rooms.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/benchmarks/exploration/connected_rooms.xml](../../data/benchmarks/exploration/connected_rooms.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/comparison_mode.json](../../data/presets/builtin/comparison_mode.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/default_icp.json](../../data/presets/builtin/default_icp.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/denoised_orbslam3.json](../../data/presets/builtin/denoised_orbslam3.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/gtsam_incremental.json](../../data/presets/builtin/gtsam_incremental.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/icp_vs_orbslam3.json](../../data/presets/builtin/icp_vs_orbslam3.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/openvins_gtsam.json](../../data/presets/builtin/openvins_gtsam.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/openvins_vio.json](../../data/presets/builtin/openvins_vio.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/orbslam3_pgo.json](../../data/presets/builtin/orbslam3_pgo.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/perception_rgbd.json](../../data/presets/builtin/perception_rgbd.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/pgo_high_quality.json](../../data/presets/builtin/pgo_high_quality.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/presets/builtin/svopro_fast.json](../../data/presets/builtin/svopro_fast.json)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_chemistry_lab.xml](../../data/scene_library/prompt/scene_chemistry_lab.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_chess.xml](../../data/scene_library/prompt/scene_chess.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_coffee_shop.xml](../../data/scene_library/prompt/scene_coffee_shop.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_gym.xml](../../data/scene_library/prompt/scene_gym.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_living_room.xml](../../data/scene_library/prompt/scene_living_room.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_office.xml](../../data/scene_library/prompt/scene_office.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_playground.xml](../../data/scene_library/prompt/scene_playground.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_restaurant.xml](../../data/scene_library/prompt/scene_restaurant.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scene_library/prompt/scene_workbench.xml](../../data/scene_library/prompt/scene_workbench.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scenes/scene_office1.xml](../../data/scenes/scene_office1.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [data/scenes/scene_office1_gt.yaml](../../data/scenes/scene_office1_gt.yaml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [models/unitree_go2/go2.xml](../../models/unitree_go2/go2.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [models/unitree_go2/go2_mjx.xml](../../models/unitree_go2/go2_mjx.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [models/unitree_go2/scene.xml](../../models/unitree_go2/scene.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


### [models/unitree_go2/scene_mjx.xml](../../models/unitree_go2/scene_mjx.xml)

Owner: [scenes-models-presets](catalogue.md#scenes-models-presets).


## Dependency locks and build/runtime configuration

### [.github/workflows/provenance.yml](../../.github/workflows/provenance.yml)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [Makefile](../../Makefile)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [flake.lock](../../flake.lock)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [flake.nix](../../flake.nix)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [frontend/package-lock.json](../../frontend/package-lock.json)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [frontend/package.json](../../frontend/package.json)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [frontend/tsconfig.json](../../frontend/tsconfig.json)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [frontend/vite.config.ts](../../frontend/vite.config.ts)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [frontend/vitest.config.ts](../../frontend/vitest.config.ts)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [pyproject.toml](../../pyproject.toml)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [run.sh](../../run.sh)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


### [uv.lock](../../uv.lock)

Owner: [dependency-configuration](catalogue.md#dependency-configuration).


## Empirical simulator source fixture validation

### [src/slam/empirical_sensor_validation.py](../../src/slam/empirical_sensor_validation.py)

Owner: [empirical-source-validation](catalogue.md#empirical-source-validation).

- [`_number`](../../src/slam/empirical_sensor_validation.py#L19)
- [`_vector`](../../src/slam/empirical_sensor_validation.py#L28)
- [`ReferencePlane`](../../src/slam/empirical_sensor_validation.py#L36)
- [`ReferencePlane.__post_init__`](../../src/slam/empirical_sensor_validation.py#L40)
- [`ReferencePlane.distances`](../../src/slam/empirical_sensor_validation.py#L48)
- [`ReferenceSphere`](../../src/slam/empirical_sensor_validation.py#L53)
- [`ReferenceSphere.__post_init__`](../../src/slam/empirical_sensor_validation.py#L57)
- [`ReferenceSphere.distances`](../../src/slam/empirical_sensor_validation.py#L64)
- [`ReferenceBox`](../../src/slam/empirical_sensor_validation.py#L69)
- [`ReferenceBox.__post_init__`](../../src/slam/empirical_sensor_validation.py#L74)
- [`ReferenceBox.distances`](../../src/slam/empirical_sensor_validation.py#L86)
- [`_segment_distance`](../../src/slam/empirical_sensor_validation.py#L93)
- [`ReferenceTriangles`](../../src/slam/empirical_sensor_validation.py#L100)
- [`ReferenceTriangles.__post_init__`](../../src/slam/empirical_sensor_validation.py#L103)
- [`ReferenceTriangles.distances`](../../src/slam/empirical_sensor_validation.py#L116)
- [`EmpiricalCaseAssessment`](../../src/slam/empirical_sensor_validation.py#L142)
- [`EmpiricalCaseAssessment.__post_init__`](../../src/slam/empirical_sensor_validation.py#L150)
- [`EmpiricalCaseAssessment.snapshot`](../../src/slam/empirical_sensor_validation.py#L155)
- [`assess_surface_case`](../../src/slam/empirical_sensor_validation.py#L163)

### [tests/slam/test_empirical_sensor_validation.py](../../tests/slam/test_empirical_sensor_validation.py)

Owner: [empirical-source-validation](catalogue.md#empirical-source-validation).

- [`Fixture`](../../tests/slam/test_empirical_sensor_validation.py#L37)
- [`_numbers`](../../tests/slam/test_empirical_sensor_validation.py#L73)
- [`fixture_xml_and_references`](../../tests/slam/test_empirical_sensor_validation.py#L77)
- [`test_plane_and_sphere_oracles_at_known_surface_and_displacements`](../../tests/slam/test_empirical_sensor_validation.py#L111)
- [`test_rotated_box_oracle_uses_distance_to_boundary_inside_and_outside`](../../tests/slam/test_empirical_sensor_validation.py#L119)
- [`test_triangle_oracle_checks_interior_edges_vertices_and_transform`](../../tests/slam/test_empirical_sensor_validation.py#L128)
- [`test_invalid_reference_geometry_is_rejected`](../../tests/slam/test_empirical_sensor_validation.py#L143)
- [`test_missing_points_and_foreground_cannot_be_hidden_by_background_fit`](../../tests/slam/test_empirical_sensor_validation.py#L147)
- [`test_outliers_are_counted_and_nearest_surface_does_not_prove_association`](../../tests/slam/test_empirical_sensor_validation.py#L159)
- [`test_invalid_fixture_inputs_do_not_emit_success`](../../tests/slam/test_empirical_sensor_validation.py#L174)
- [`test_zero_empirical_error_cannot_authorize_or_become_certified`](../../tests/slam/test_empirical_sensor_validation.py#L178)
- [`test_surface_consistency_does_not_detect_tangential_or_common_reference_bias`](../../tests/slam/test_empirical_sensor_validation.py#L190)
- [`test_frozen_fixture_models_compile_and_reference_rays_are_in_range`](../../tests/slam/test_empirical_sensor_validation.py#L201)
- [`test_frozen_empirical_source_campaign`](../../tests/slam/test_empirical_sensor_validation.py#L216)

## Source-side occupied/free evidence preflight

### [src/slam/source_map_contract.py](../../src/slam/source_map_contract.py)

Owner: [source-map-contract](catalogue.md#source-map-contract).

- [`_finite`](../../src/slam/source_map_contract.py#L20)
- [`_text`](../../src/slam/source_map_contract.py#L25)
- [`_digest`](../../src/slam/source_map_contract.py#L29)
- [`ObservationIdentity`](../../src/slam/source_map_contract.py#L34)
- [`ObservationIdentity.__post_init__`](../../src/slam/source_map_contract.py#L52)
- [`AdmittedDomain`](../../src/slam/source_map_contract.py#L65)
- [`AdmittedDomain.__post_init__`](../../src/slam/source_map_contract.py#L75)
- [`AdmittedDomain.admits`](../../src/slam/source_map_contract.py#L85)
- [`EmptyVolume`](../../src/slam/source_map_contract.py#L94)
- [`EmptyVolume.__post_init__`](../../src/slam/source_map_contract.py#L103)
- [`EmptyVolume.contains`](../../src/slam/source_map_contract.py#L112)
- [`Claim`](../../src/slam/source_map_contract.py#L119)
- [`Claim.__post_init__`](../../src/slam/source_map_contract.py#L124)
- [`SourceMapHandoff`](../../src/slam/source_map_contract.py#L133)
- [`SourceMapHandoff.__post_init__`](../../src/slam/source_map_contract.py#L151)
- [`SourceMapHandoff.snapshot`](../../src/slam/source_map_contract.py#L178)
- [`current_source_map_handoff`](../../src/slam/source_map_contract.py#L185)
- [`MapPreflight`](../../src/slam/source_map_contract.py#L201)
- [`MapPreflight.__post_init__`](../../src/slam/source_map_contract.py#L208)
- [`MapPreflight.snapshot`](../../src/slam/source_map_contract.py#L216)
- [`assess_map_request`](../../src/slam/source_map_contract.py#L222)

### [tests/slam/test_source_map_contract.py](../../tests/slam/test_source_map_contract.py)

Owner: [source-map-contract](catalogue.md#source-map-contract).

- [`synthetic`](../../tests/slam/test_source_map_contract.py#L26)
- [`request`](../../tests/slam/test_source_map_contract.py#L36)
- [`test_actual_provider_seed_rank_loss_rejection_reset_are_unavailable_not_zero_bounds`](../../tests/slam/test_source_map_contract.py#L45)
- [`test_empirical_and_conditional_diagnostics_cannot_be_promoted_to_actual_evidence`](../../tests/slam/test_source_map_contract.py#L78)
- [`test_synthetic_surface_support_is_neither_full_cell_occupancy_nor_motion_permission`](../../tests/slam/test_source_map_contract.py#L101)
- [`test_occluded_back_wall_surface_match_does_not_clear_foreground`](../../tests/slam/test_source_map_contract.py#L113)
- [`test_empty_region_contains_whole_cell_and_excludes_endpoint_behind_surface_and_gaps`](../../tests/slam/test_source_map_contract.py#L132)
- [`test_sensing_collision_mismatch_never_turns_sensing_free_into_physical_free`](../../tests/slam/test_source_map_contract.py#L151)
- [`test_every_capture_identity_and_frame_field_is_checked`](../../tests/slam/test_source_map_contract.py#L183)
- [`test_age_boundary_includes_declared_clock_uncertainty`](../../tests/slam/test_source_map_contract.py#L198)
- [`test_full_viewport_and_actual_axial_domain_no_invented_point_two_metre_gate`](../../tests/slam/test_source_map_contract.py#L215)
- [`test_far_sanitisation_and_configuration_binding_are_not_optional`](../../tests/slam/test_source_map_contract.py#L222)
- [`test_floor_trajectory_missing_return_and_unsupported_probability_cannot_clear`](../../tests/slam/test_source_map_contract.py#L235)
- [`test_surface_store_capabilities_match_actual_origin_independence_and_accumulation`](../../tests/slam/test_source_map_contract.py#L247)
- [`test_malformed_contract_records_are_rejected`](../../tests/slam/test_source_map_contract.py#L279)
- [`test_actual_static_benchmark_domain_and_visual_collision_split`](../../tests/slam/test_source_map_contract.py#L285)

## Offline simulated Go2 camera surface transfer

### [src/slam/mesh_surface_diagnostic.py](../../src/slam/mesh_surface_diagnostic.py)

Owner: [go2-surface-transfer](catalogue.md#go2-surface-transfer).

- [`_points`](../../src/slam/mesh_surface_diagnostic.py#L12)
- [`corresponding_triangle_distances`](../../src/slam/mesh_surface_diagnostic.py#L19)
- [`box_triangles`](../../src/slam/mesh_surface_diagnostic.py#L60)
- [`compiled_sensing_reference`](../../src/slam/mesh_surface_diagnostic.py#L72)
- [`TriangleSurfaceIndex`](../../src/slam/mesh_surface_diagnostic.py#L111)
- [`TriangleSurfaceIndex.__init__`](../../src/slam/mesh_surface_diagnostic.py#L113)
- [`TriangleSurfaceIndex.witnesses`](../../src/slam/mesh_surface_diagnostic.py#L133)

### [tests/slam/test_go2_camera_transfer.py](../../tests/slam/test_go2_camera_transfer.py)

Owner: [go2-surface-transfer](catalogue.md#go2-surface-transfer).

- [`TransferCase`](../../tests/slam/test_go2_camera_transfer.py#L40)
- [`_hash`](../../tests/slam/test_go2_camera_transfer.py#L66)
- [`_boundary`](../../tests/slam/test_go2_camera_transfer.py#L70)
- [`test_triangle_projection_oracle_and_transform_including_degenerate_edges`](../../tests/slam/test_go2_camera_transfer.py#L81)
- [`test_box_reference_index_matches_independent_analytic_distance_and_world_transform`](../../tests/slam/test_go2_camera_transfer.py#L98)
- [`test_malformed_reference_is_refused`](../../tests/slam/test_go2_camera_transfer.py#L118)
- [`test_empty_and_nonfinite_observations_and_bad_corresponding_triangles_are_refused`](../../tests/slam/test_go2_camera_transfer.py#L123)
- [`test_compiled_mesh_transform_is_applied_once_against_authored_vertices`](../../tests/slam/test_go2_camera_transfer.py#L133)
- [`test_checker_diagnosis_exact_rational_and_scale_without_source_changes`](../../tests/slam/test_go2_camera_transfer.py#L156)
- [`test_frozen_simulated_go2_camera_transfer`](../../tests/slam/test_go2_camera_transfer.py#L174)

### [scripts/check_go2_transfer_archive.py](../../scripts/check_go2_transfer_archive.py)

Owner: [go2-surface-transfer](catalogue.md#go2-surface-transfer).

- [`exact_squared_triangle_distance`](../../scripts/check_go2_transfer_archive.py#L19)
- [`zero_tolerance_distances`](../../scripts/check_go2_transfer_archive.py#L47)
- [`verify_archive`](../../scripts/check_go2_transfer_archive.py#L65)
- [`main`](../../scripts/check_go2_transfer_archive.py#L125)

## Owned capture RGB landmark pose candidates

### [src/slam/owned_rgb_reference.py](../../src/slam/owned_rgb_reference.py)

Owner: [owned-rgb-reference](catalogue.md#owned-rgb-reference).

- [`_json_bytes`](../../src/slam/owned_rgb_reference.py#L20)
- [`_text`](../../src/slam/owned_rgb_reference.py#L24)
- [`OwnedReferenceResult`](../../src/slam/owned_rgb_reference.py#L29)
- [`OwnedReferenceResult.__post_init__`](../../src/slam/owned_rgb_reference.py#L38)
- [`OwnedReferenceResult.snapshot`](../../src/slam/owned_rgb_reference.py#L48)
- [`OwnedRGBReference`](../../src/slam/owned_rgb_reference.py#L62)
- [`OwnedRGBReference.__init__`](../../src/slam/owned_rgb_reference.py#L69)
- [`OwnedRGBReference.context_snapshot`](../../src/slam/owned_rgb_reference.py#L121)
- [`OwnedRGBReference._estimate_capture`](../../src/slam/owned_rgb_reference.py#L124)
- [`OwnedRGBReference.evaluate`](../../src/slam/owned_rgb_reference.py#L157)

### [tests/slam/test_owned_rgb_reference.py](../../tests/slam/test_owned_rgb_reference.py)

Owner: [owned-rgb-reference](catalogue.md#owned-rgb-reference).

- [`surveyed`](../../tests/slam/test_owned_rgb_reference.py#L14)
- [`reference`](../../tests/slam/test_owned_rgb_reference.py#L20)
- [`candidate`](../../tests/slam/test_owned_rgb_reference.py#L27)
- [`fake_estimator`](../../tests/slam/test_owned_rgb_reference.py#L34)
- [`assert_no_authority`](../../tests/slam/test_owned_rgb_reference.py#L44)
- [`test_candidate_is_bound_to_exact_owned_exposure_and_spent_once`](../../tests/slam/test_owned_rgb_reference.py#L59)
- [`test_token_faults_refuse_before_decoding_and_never_return_previous_candidate`](../../tests/slam/test_owned_rgb_reference.py#L74)
- [`test_wrong_caller_does_not_consume_other_camera_and_reset_allows_new_capture`](../../tests/slam/test_owned_rgb_reference.py#L97)
- [`test_algorithm_refusal_has_binding_spends_token_and_never_falls_back`](../../tests/slam/test_owned_rgb_reference.py#L112)
- [`test_three_marker_fit_is_unavailable_when_reference_requires_four`](../../tests/slam/test_owned_rgb_reference.py#L123)
- [`test_explicit_permitted_complete_sets_have_distinct_context_and_refuse_others`](../../tests/slam/test_owned_rgb_reference.py#L132)
- [`test_malformed_or_throwing_estimator_is_invalid_and_still_spends_token`](../../tests/slam/test_owned_rgb_reference.py#L175)
- [`test_caller_mutation_cannot_change_context_or_returned_snapshots`](../../tests/slam/test_owned_rgb_reference.py#L195)
- [`test_missing_or_incompatible_reference_context_is_refused`](../../tests/slam/test_owned_rgb_reference.py#L213)
- [`test_capture_resolution_mismatch_is_invalid_before_estimator`](../../tests/slam/test_owned_rgb_reference.py#L218)

### [tests/slam/test_owned_rgb_reference_campaign.py](../../tests/slam/test_owned_rgb_reference_campaign.py)

Owner: [owned-rgb-reference](catalogue.md#owned-rgb-reference).

- [`fixture`](../../tests/slam/test_owned_rgb_reference_campaign.py#L43)
- [`adapter`](../../tests/slam/test_owned_rgb_reference_campaign.py#L94)
- [`test_reference_fixture_preserves_benchmark_obstacles_and_authored_survey`](../../tests/slam/test_owned_rgb_reference_campaign.py#L100)
- [`test_frozen_owned_go2_rgb_reference_campaign`](../../tests/slam/test_owned_rgb_reference_campaign.py#L118)

## Paired walking Go2 RGB pose and landmark-depth experiment

### [tests/slam/test_dual_camera_walking_pose.py](../../tests/slam/test_dual_camera_walking_pose.py)

Owner: [dual-walking-camera-pose](catalogue.md#dual-walking-camera-pose).

- [`fixture`](../../tests/slam/test_dual_camera_walking_pose.py#L49)
- [`depth_samples`](../../tests/slam/test_dual_camera_walking_pose.py#L128)
- [`test_walking_fixture_preserves_obstacles_and_actuator_order`](../../tests/slam/test_dual_camera_walking_pose.py#L155)
- [`test_depth_samples_use_axial_not_euclidean_distance`](../../tests/slam/test_dual_camera_walking_pose.py#L180)
- [`test_redundant_landmarks_preserve_original_geometry_and_survey`](../../tests/slam/test_dual_camera_walking_pose.py#L190)
- [`pose_from_data`](../../tests/slam/test_dual_camera_walking_pose.py#L204)
- [`errors`](../../tests/slam/test_dual_camera_walking_pose.py#L210)
- [`adapters`](../../tests/slam/test_dual_camera_walking_pose.py#L215)
- [`verify_common_prefix`](../../tests/slam/test_dual_camera_walking_pose.py#L226)
- [`test_dual_walking_camera_pose_campaign`](../../tests/slam/test_dual_camera_walking_pose.py#L252)

## Restricted scene-consistent owned RGBD candidates

### [src/slam/scene_rgbd_reference.py](../../src/slam/scene_rgbd_reference.py)

Owner: [scene-rgbd-reference](catalogue.md#scene-rgbd-reference).

- [`_payload`](../../src/slam/scene_rgbd_reference.py#L32)
- [`_numbers`](../../src/slam/scene_rgbd_reference.py#L36)
- [`_named`](../../src/slam/scene_rgbd_reference.py#L46)
- [`_exact_attributes`](../../src/slam/scene_rgbd_reference.py#L52)
- [`SceneSurveyAudit`](../../src/slam/scene_rgbd_reference.py#L57)
- [`SceneSurveyAudit.snapshot`](../../src/slam/scene_rgbd_reference.py#L60)
- [`SceneSurveyAudit.survey`](../../src/slam/scene_rgbd_reference.py#L63)
- [`SceneSurveyAudit.validate_proposed_survey`](../../src/slam/scene_rgbd_reference.py#L66)
- [`audit_scene_recipe`](../../src/slam/scene_rgbd_reference.py#L77)
- [`SceneRGBDResult`](../../src/slam/scene_rgbd_reference.py#L167)
- [`SceneRGBDResult.__post_init__`](../../src/slam/scene_rgbd_reference.py#L172)
- [`SceneRGBDResult.points_camera`](../../src/slam/scene_rgbd_reference.py#L179)
- [`SceneRGBDResult.snapshot`](../../src/slam/scene_rgbd_reference.py#L181)
- [`SceneRGBDReference`](../../src/slam/scene_rgbd_reference.py#L194)
- [`SceneRGBDReference.__init__`](../../src/slam/scene_rgbd_reference.py#L195)
- [`SceneRGBDReference.audit_snapshot`](../../src/slam/scene_rgbd_reference.py#L206)
- [`SceneRGBDReference._compute_capture`](../../src/slam/scene_rgbd_reference.py#L208)
- [`SceneRGBDReference.evaluate`](../../src/slam/scene_rgbd_reference.py#L220)

### [tests/slam/test_scene_rgbd_reference.py](../../tests/slam/test_scene_rgbd_reference.py)

Owner: [scene-rgbd-reference](catalogue.md#scene-rgbd-reference).

- [`recipe`](../../tests/slam/test_scene_rgbd_reference.py#L23)
- [`config`](../../tests/slam/test_scene_rgbd_reference.py#L26)
- [`audit`](../../tests/slam/test_scene_rgbd_reference.py#L33)
- [`test_scene_derives_corners_and_rejects_demonstrated_six_metre_survey_bias`](../../tests/slam/test_scene_rgbd_reference.py#L37)
- [`test_proposed_survey_float_boundary_and_missing_nonfinite_values`](../../tests/slam/test_scene_rgbd_reference.py#L51)
- [`test_unsupported_or_ambiguous_scene_recipe_is_refused`](../../tests/slam/test_scene_rgbd_reference.py#L70)
- [`test_actual_texture_id_pixels_and_asset_presence_are_checked`](../../tests/slam/test_scene_rgbd_reference.py#L98)
- [`test_wrong_source_inputs_cannot_authorise_reference_context`](../../tests/slam/test_scene_rgbd_reference.py#L108)
- [`sparse_depth`](../../tests/slam/test_scene_rgbd_reference.py#L122)
- [`test_pose_and_full_cloud_share_transaction_and_high_resolution_rays`](../../tests/slam/test_scene_rgbd_reference.py#L134)
- [`test_invalid_or_missing_shared_data_never_returns_old_pose_or_points`](../../tests/slam/test_scene_rgbd_reference.py#L164)

### [tests/slam/test_scene_rgbd_campaign.py](../../tests/slam/test_scene_rgbd_campaign.py)

Owner: [scene-rgbd-reference](catalogue.md#scene-rgbd-reference).

- [`test_frozen_scene_consistent_rgbd_campaign`](../../tests/slam/test_scene_rgbd_campaign.py#L32)

## Static owned RGBD experimental allowance provider

### [src/slam/empirical_rgbd_provider.py](../../src/slam/empirical_rgbd_provider.py)

Owner: [experimental-rgbd-provider](catalogue.md#experimental-rgbd-provider).

- [`_text`](../../src/slam/empirical_rgbd_provider.py#L44)
- [`_pose`](../../src/slam/empirical_rgbd_provider.py#L48)
- [`pose_discrepancy_allowances`](../../src/slam/empirical_rgbd_provider.py#L58)
- [`capture_identity`](../../src/slam/empirical_rgbd_provider.py#L70)
- [`TrackedCameraPose`](../../src/slam/empirical_rgbd_provider.py#L82)
- [`TrackedCameraPose.__post_init__`](../../src/slam/empirical_rgbd_provider.py#L87)
- [`EmpiricalRGBDEvidence`](../../src/slam/empirical_rgbd_provider.py#L94)
- [`EmpiricalRGBDEvidence.__post_init__`](../../src/slam/empirical_rgbd_provider.py#L113)
- [`EmpiricalRGBDEvidence.points_camera`](../../src/slam/empirical_rgbd_provider.py#L156)
- [`EmpiricalRGBDEvidence.sensing_surface_samples`](../../src/slam/empirical_rgbd_provider.py#L159)
- [`EmpiricalRGBDEvidence.snapshot`](../../src/slam/empirical_rgbd_provider.py#L172)
- [`ExperimentalRGBDProvider`](../../src/slam/empirical_rgbd_provider.py#L202)
- [`ExperimentalRGBDProvider.__init__`](../../src/slam/empirical_rgbd_provider.py#L208)
- [`ExperimentalRGBDProvider.evaluate`](../../src/slam/empirical_rgbd_provider.py#L221)

### [src/slam/empirical_map_contract.py](../../src/slam/empirical_map_contract.py)

Owner: [experimental-rgbd-provider](catalogue.md#experimental-rgbd-provider).

- [`EmpiricalMapPreflight`](../../src/slam/empirical_map_contract.py#L11)
- [`EmpiricalMapPreflight.__post_init__`](../../src/slam/empirical_map_contract.py#L22)
- [`EmpiricalMapPreflight.snapshot`](../../src/slam/empirical_map_contract.py#L32)
- [`assess_empirical_map_request`](../../src/slam/empirical_map_contract.py#L44)

### [tests/slam/test_empirical_rgbd_provider.py](../../tests/slam/test_empirical_rgbd_provider.py)

Owner: [experimental-rgbd-provider](catalogue.md#experimental-rgbd-provider).

- [`recipe`](../../tests/slam/test_empirical_rgbd_provider.py#L30)
- [`rank`](../../tests/slam/test_empirical_rgbd_provider.py#L34)
- [`setup`](../../tests/slam/test_empirical_rgbd_provider.py#L39)
- [`tracked`](../../tests/slam/test_empirical_rgbd_provider.py#L55)
- [`produce`](../../tests/slam/test_empirical_rgbd_provider.py#L61)
- [`assert_refused`](../../tests/slam/test_empirical_rgbd_provider.py#L68)
- [`test_displaced_rotated_accepted_pose_gets_explicit_common_allowance_not_correction`](../../tests/slam/test_empirical_rgbd_provider.py#L75)
- [`test_off_axis_radius_uses_euclidean_range_and_pi_saturates`](../../tests/slam/test_empirical_rgbd_provider.py#L92)
- [`test_snapshots_old_adapters_and_certified_navigation_cannot_promote_packet`](../../tests/slam/test_empirical_rgbd_provider.py#L103)
- [`test_estimate_identity_mismatch_refuses_before_reference`](../../tests/slam/test_empirical_rgbd_provider.py#L128)
- [`test_missing_stale_replayed_or_wrong_capture_never_returns_previous_cloud`](../../tests/slam/test_empirical_rgbd_provider.py#L136)
- [`test_permanent_rank_loss_survives_good_reference_rejection_and_source_reset`](../../tests/slam/test_empirical_rgbd_provider.py#L154)
- [`test_localization_or_acquisition_lifecycle_change_is_not_a_history_reset`](../../tests/slam/test_empirical_rgbd_provider.py#L165)
- [`test_qualified_axial_boundary_is_inclusive_and_next_float_outside_is_refused`](../../tests/slam/test_empirical_rgbd_provider.py#L177)
- [`test_reference_cloud_policy_and_applicability_failures`](../../tests/slam/test_empirical_rgbd_provider.py#L188)
- [`test_bad_current_transform_is_invalid_at_interface`](../../tests/slam/test_empirical_rgbd_provider.py#L209)
- [`test_surface_consumer_preserves_occlusion_and_sensing_collision_distinction`](../../tests/slam/test_empirical_rgbd_provider.py#L214)
- [`test_consumer_exact_clock_budget_boundary`](../../tests/slam/test_empirical_rgbd_provider.py#L236)
- [`test_consumer_incompatible_frames_and_reset_identity_are_refused`](../../tests/slam/test_empirical_rgbd_provider.py#L243)
- [`test_scene_consistency_alone_does_not_qualify_a_new_source`](../../tests/slam/test_empirical_rgbd_provider.py#L252)

### [tests/slam/test_empirical_rgbd_handoff.py](../../tests/slam/test_empirical_rgbd_handoff.py)

Owner: [experimental-rgbd-provider](catalogue.md#experimental-rgbd-provider).

- [`test_actual_owned_go2_capture_has_positive_experimental_surface_handoff`](../../tests/slam/test_empirical_rgbd_handoff.py#L31)

### [src/slam/stepped_empirical_policy.py](../../src/slam/stepped_empirical_policy.py)

Owner: [experimental-rgbd-provider](catalogue.md#experimental-rgbd-provider).

- [`_canonical`](../../src/slam/stepped_empirical_policy.py#L34)
- [`qualified_writer_traces`](../../src/slam/stepped_empirical_policy.py#L38)
- [`validate_policy_identity`](../../src/slam/stepped_empirical_policy.py#L55)
- [`qualification_domain`](../../src/slam/stepped_empirical_policy.py#L61)
- [`_matches_capture`](../../src/slam/stepped_empirical_policy.py#L70)
- [`validate_stepped_packet`](../../src/slam/stepped_empirical_policy.py#L78)
- [`SteppedEmpiricalPolicy`](../../src/slam/stepped_empirical_policy.py#L96)
- [`SteppedEmpiricalPolicy.__init__`](../../src/slam/stepped_empirical_policy.py#L98)
- [`SteppedEmpiricalPolicy._base`](../../src/slam/stepped_empirical_policy.py#L110)
- [`SteppedEmpiricalPolicy._note_support`](../../src/slam/stepped_empirical_policy.py#L117)
- [`SteppedEmpiricalPolicy.refusal`](../../src/slam/stepped_empirical_policy.py#L121)
- [`SteppedEmpiricalPolicy._prepare`](../../src/slam/stepped_empirical_policy.py#L127)

## Owned stepped-camera actual SLAM and reference intake

### [src/slam/owned_slam_reference.py](../../src/slam/owned_slam_reference.py)

Owner: [owned-slam-reference](catalogue.md#owned-slam-reference).

- [`_json`](../../src/slam/owned_slam_reference.py#L23)
- [`nominal_camera_mount`](../../src/slam/owned_slam_reference.py#L27)
- [`OwnedSLAMObservation`](../../src/slam/owned_slam_reference.py#L36)
- [`OwnedSLAMObservation.__post_init__`](../../src/slam/owned_slam_reference.py#L46)
- [`OwnedSLAMObservation.registration_snapshot`](../../src/slam/owned_slam_reference.py#L71)
- [`OwnedSLAMObservation.snapshot`](../../src/slam/owned_slam_reference.py#L74)
- [`OwnedSLAMReference`](../../src/slam/owned_slam_reference.py#L93)
- [`OwnedSLAMReference.__init__`](../../src/slam/owned_slam_reference.py#L101)
- [`OwnedSLAMReference.process_capture`](../../src/slam/owned_slam_reference.py#L122)

### [tests/slam/test_owned_slam_reference.py](../../tests/slam/test_owned_slam_reference.py)

Owner: [owned-slam-reference](catalogue.md#owned-slam-reference).

- [`recipe`](../../tests/slam/test_owned_slam_reference.py#L26)
- [`setup`](../../tests/slam/test_owned_slam_reference.py#L30)
- [`test_actual_pipeline_uses_same_capture_under_lock_with_no_truth`](../../tests/slam/test_owned_slam_reference.py#L37)
- [`test_bad_capture_does_not_advance_real_tracker_or_return_old_candidates`](../../tests/slam/test_owned_slam_reference.py#L60)
- [`test_lifecycle_and_partial_update_failures_latch_without_fake_rollback`](../../tests/slam/test_owned_slam_reference.py#L75)
- [`test_rejected_depth_keeps_actual_reference_then_later_rank_loss_stays_lost`](../../tests/slam/test_owned_slam_reference.py#L90)

### [tests/slam/test_stepped_owned_slam_campaign.py](../../tests/slam/test_stepped_owned_slam_campaign.py)

Owner: [owned-slam-reference](catalogue.md#owned-slam-reference).

- [`nominal_biased_seed`](../../tests/slam/test_stepped_owned_slam_campaign.py#L39)
- [`test_frozen_stepped_owned_go2_actual_slam_campaign`](../../tests/slam/test_stepped_owned_slam_campaign.py#L48)

### [tests/slam/test_stepped_empirical_policy.py](../../tests/slam/test_stepped_empirical_policy.py)

Owner: [owned-slam-reference](catalogue.md#owned-slam-reference).

- [`synthetic_pixels`](../../tests/slam/test_stepped_empirical_policy.py#L34)
- [`recipe`](../../tests/slam/test_stepped_empirical_policy.py#L45)
- [`direct`](../../tests/slam/test_stepped_empirical_policy.py#L49)
- [`advance`](../../tests/slam/test_stepped_empirical_policy.py#L58)
- [`evaluate`](../../tests/slam/test_stepped_empirical_policy.py#L63)
- [`refused`](../../tests/slam/test_stepped_empirical_policy.py#L76)
- [`test_ordered_policy_stages_bias_not_averaged_and_consumer_labels`](../../tests/slam/test_stepped_empirical_policy.py#L85)
- [`test_same_clock_or_similar_motion_does_not_authorize_different_protocol`](../../tests/slam/test_stepped_empirical_policy.py#L111)
- [`test_unavailable_policy_input_latches_without_old_numeric_values`](../../tests/slam/test_stepped_empirical_policy.py#L123)
- [`test_rank_loss_cannot_be_repaired_by_later_reference_or_relabelled_rank`](../../tests/slam/test_stepped_empirical_policy.py#L141)
- [`test_current_capture_frame_and_localization_identity_are_enforced`](../../tests/slam/test_stepped_empirical_policy.py#L149)
- [`test_complete_cloud_domain_edge_and_next_float`](../../tests/slam/test_stepped_empirical_policy.py#L155)
- [`test_packet_relabel_snapshot_age_and_unsupported_spatial_claims`](../../tests/slam/test_stepped_empirical_policy.py#L162)
- [`test_packet_copy_cannot_erase_current_seed_discrepancy`](../../tests/slam/test_stepped_empirical_policy.py#L183)
- [`test_packet_copy_cannot_change_full_capture_participation`](../../tests/slam/test_stepped_empirical_policy.py#L191)
- [`test_opt_in_actual_adapter_failure_publication_never_reuses_positive_packet`](../../tests/slam/test_stepped_empirical_policy.py#L198)

### [tests/slam/test_stepped_empirical_handoff.py](../../tests/slam/test_stepped_empirical_handoff.py)

Owner: [owned-slam-reference](catalogue.md#owned-slam-reference).

- [`test_actual_stepped_go2_allowances_reach_experimental_map_consumer`](../../tests/slam/test_stepped_empirical_handoff.py#L30)

## Retained empirical capture-time surface observations

### [src/slam/empirical_surface_history.py](../../src/slam/empirical_surface_history.py)

Owner: [empirical-surface-history](catalogue.md#empirical-surface-history).

- [`_text`](../../src/slam/empirical_surface_history.py#L24)
- [`_digest`](../../src/slam/empirical_surface_history.py#L28)
- [`_native`](../../src/slam/empirical_surface_history.py#L34)
- [`SurfaceHistoryUnavailable`](../../src/slam/empirical_surface_history.py#L38)
- [`SurfaceHistoryEntry`](../../src/slam/empirical_surface_history.py#L43)
- [`SurfaceHistoryEntry.snapshot`](../../src/slam/empirical_surface_history.py#L68)
- [`StoredSurfaceBatch`](../../src/slam/empirical_surface_history.py#L75)
- [`StoredSurfaceBatch.samples`](../../src/slam/empirical_surface_history.py#L83)
- [`StoredSurfaceBatch.point_count`](../../src/slam/empirical_surface_history.py#L89)
- [`StoredSurfaceBatch.storage_bytes`](../../src/slam/empirical_surface_history.py#L93)
- [`StoredSurfaceBatch.iter_sample_blocks`](../../src/slam/empirical_surface_history.py#L96)
- [`StoredSurfaceBatch.verify`](../../src/slam/empirical_surface_history.py#L114)
- [`SurfaceInsertion`](../../src/slam/empirical_surface_history.py#L120)
- [`SurfaceInsertion.snapshot`](../../src/slam/empirical_surface_history.py#L127)
- [`_Ledger`](../../src/slam/empirical_surface_history.py#L135)
- [`EmpiricalSurfaceMap`](../../src/slam/empirical_surface_history.py#L141)
- [`EmpiricalSurfaceMap.__init__`](../../src/slam/empirical_surface_history.py#L148)
- [`EmpiricalSurfaceMap.map_id`](../../src/slam/empirical_surface_history.py#L170)
- [`EmpiricalSurfaceMap.map_frame_id`](../../src/slam/empirical_surface_history.py#L174)
- [`EmpiricalSurfaceMap.predecessor_map_id`](../../src/slam/empirical_surface_history.py#L178)
- [`EmpiricalSurfaceMap.storage_encoding`](../../src/slam/empirical_surface_history.py#L182)
- [`EmpiricalSurfaceMap.capabilities`](../../src/slam/empirical_surface_history.py#L186)
- [`EmpiricalSurfaceMap.from_existing_samples`](../../src/slam/empirical_surface_history.py#L199)
- [`EmpiricalSurfaceMap.imported_samples`](../../src/slam/empirical_surface_history.py#L208)
- [`EmpiricalSurfaceMap.restart_empty`](../../src/slam/empirical_surface_history.py#L212)
- [`EmpiricalSurfaceMap.invalidate_history`](../../src/slam/empirical_surface_history.py#L219)
- [`EmpiricalSurfaceMap._reason`](../../src/slam/empirical_surface_history.py#L227)
- [`EmpiricalSurfaceMap.history_snapshot`](../../src/slam/empirical_surface_history.py#L230)
- [`EmpiricalSurfaceMap.retained_batches`](../../src/slam/empirical_surface_history.py#L257)
- [`EmpiricalSurfaceMap.iter_sample_blocks`](../../src/slam/empirical_surface_history.py#L264)
- [`EmpiricalSurfaceMap.verify_storage`](../../src/slam/empirical_surface_history.py#L286)
- [`EmpiricalSurfaceMap.read_retained_observations`](../../src/slam/empirical_surface_history.py#L291)
- [`EmpiricalSurfaceMap.diagnostic_batches`](../../src/slam/empirical_surface_history.py#L330)
- [`EmpiricalSurfaceMap._owner`](../../src/slam/empirical_surface_history.py#L336)
- [`EmpiricalSurfaceMap._materialize`](../../src/slam/empirical_surface_history.py#L342)
- [`EmpiricalSurfaceMap._write_batch`](../../src/slam/empirical_surface_history.py#L362)
- [`EmpiricalSurfaceMap._commit_entry`](../../src/slam/empirical_surface_history.py#L365)
- [`EmpiricalSurfaceMap.insert`](../../src/slam/empirical_surface_history.py#L371)

### [tests/slam/test_empirical_surface_history.py](../../tests/slam/test_empirical_surface_history.py)

Owner: [empirical-surface-history](catalogue.md#empirical-surface-history).

- [`insert`](../../tests/slam/test_empirical_surface_history.py#L25)
- [`test_actual_write_precedes_source_postchecks_and_ledger_commit`](../../tests/slam/test_empirical_surface_history.py#L29)
- [`test_better_current_pose_cannot_erase_historical_bias_or_average_repeats`](../../tests/slam/test_empirical_surface_history.py#L59)
- [`test_failed_transaction_retains_prefix_and_never_claims_known_rollback`](../../tests/slam/test_empirical_surface_history.py#L84)
- [`test_duplicate_missing_and_old_context_are_prewrite_refusals`](../../tests/slam/test_empirical_surface_history.py#L119)
- [`test_unsupported_operation_cannot_change_data_or_history`](../../tests/slam/test_empirical_surface_history.py#L131)
- [`test_bound_context_still_checks_clock_uncertainty`](../../tests/slam/test_empirical_surface_history.py#L138)
- [`test_frame_robot_and_camera_owners_are_independent`](../../tests/slam/test_empirical_surface_history.py#L145)
- [`test_new_source_or_localization_cannot_silently_restart_old_map`](../../tests/slam/test_empirical_surface_history.py#L151)
- [`test_backend_lifecycle_change_and_rank_loss_are_not_history_resets`](../../tests/slam/test_empirical_surface_history.py#L166)
- [`test_untracked_mutation_reports_unavailable_without_deleting_observations`](../../tests/slam/test_empirical_surface_history.py#L183)
- [`test_preexisting_import_never_inherits_current_packet_or_fake_zero_history`](../../tests/slam/test_empirical_surface_history.py#L193)
- [`test_partial_failure_requires_explicit_new_storage_and_identity`](../../tests/slam/test_empirical_surface_history.py#L203)
- [`test_explicit_unknown_event_is_not_hidden_by_a_prewrite_exception`](../../tests/slam/test_empirical_surface_history.py#L214)
- [`test_success_return_without_actual_data_or_ledger_commit_is_unavailable`](../../tests/slam/test_empirical_surface_history.py#L226)

### [tests/slam/test_empirical_surface_history_handoff.py](../../tests/slam/test_empirical_surface_history_handoff.py)

Owner: [empirical-surface-history](catalogue.md#empirical-surface-history).

- [`test_actual_owned_packets_commit_surface_data_and_retained_history`](../../tests/slam/test_empirical_surface_history_handoff.py#L28)

### [src/slam/surface_sample_storage.py](../../src/slam/surface_sample_storage.py)

Owner: [empirical-surface-history](catalogue.md#empirical-surface-history).

- [`SampleStorageError`](../../src/slam/surface_sample_storage.py#L22)
- [`sample_digest`](../../src/slam/surface_sample_storage.py#L26)
- [`_sha`](../../src/slam/surface_sample_storage.py#L32)
- [`_valid_sha`](../../src/slam/surface_sample_storage.py#L36)
- [`SampleBlock`](../../src/slam/surface_sample_storage.py#L41)
- [`SampleBlock.metadata`](../../src/slam/surface_sample_storage.py#L48)
- [`SampleBlock.decode`](../../src/slam/surface_sample_storage.py#L52)
- [`LosslessSampleStorage`](../../src/slam/surface_sample_storage.py#L82)
- [`LosslessSampleStorage.manifest`](../../src/slam/surface_sample_storage.py#L88)
- [`LosslessSampleStorage._manifest_digest`](../../src/slam/surface_sample_storage.py#L93)
- [`LosslessSampleStorage.storage_bytes`](../../src/slam/surface_sample_storage.py#L98)
- [`LosslessSampleStorage._check_manifest`](../../src/slam/surface_sample_storage.py#L101)
- [`LosslessSampleStorage.iter_raw_blocks`](../../src/slam/surface_sample_storage.py#L114)
- [`LosslessSampleStorage.verify`](../../src/slam/surface_sample_storage.py#L125)
- [`LosslessSampleStorage.materialize`](../../src/slam/surface_sample_storage.py#L129)
- [`LosslessSampleStorage.encode`](../../src/slam/surface_sample_storage.py#L133)

### [tests/slam/test_surface_sample_storage.py](../../tests/slam/test_surface_sample_storage.py)

Owner: [empirical-surface-history](catalogue.md#empirical-surface-history).

- [`signed_manifest`](../../tests/slam/test_surface_sample_storage.py#L14)
- [`test_exact_bits_and_bounded_blocks`](../../tests/slam/test_surface_sample_storage.py#L20)
- [`test_raw_fallback_and_invalid_input`](../../tests/slam/test_surface_sample_storage.py#L44)
- [`test_block_metadata_and_corruption`](../../tests/slam/test_surface_sample_storage.py#L55)
- [`test_bounded_stream_rejects_even_when_payload_hash_is_consistent`](../../tests/slam/test_surface_sample_storage.py#L70)
- [`test_manifest_order_and_whole_logical_digest`](../../tests/slam/test_surface_sample_storage.py#L81)
- [`test_reordered_blocks_with_updated_manifest_still_fail_original_logical_digest`](../../tests/slam/test_surface_sample_storage.py#L94)

### [tests/slam/test_compressed_surface_history.py](../../tests/slam/test_compressed_surface_history.py)

Owner: [empirical-surface-history](catalogue.md#empirical-surface-history).

- [`compressed`](../../tests/slam/test_compressed_surface_history.py#L14)
- [`test_same_samples_stamps_and_retained_bias_without_raw_duplicate`](../../tests/slam/test_compressed_surface_history.py#L18)
- [`test_compressed_failures_preserve_old_records_and_latch_only_after_write`](../../tests/slam/test_compressed_surface_history.py#L52)
- [`test_detected_retained_corruption_invalidates_map_owned_reads`](../../tests/slam/test_compressed_surface_history.py#L79)
- [`test_compression_cannot_authorize_unsupported_map_claims`](../../tests/slam/test_compressed_surface_history.py#L96)
- [`test_missing_stale_frame_lineage_and_rank_remain_unavailable`](../../tests/slam/test_compressed_surface_history.py#L102)

### [tests/slam/test_lossless_surface_storage_handoff.py](../../tests/slam/test_lossless_surface_storage_handoff.py)

Owner: [empirical-surface-history](catalogue.md#empirical-surface-history).

- [`semantic_entry`](../../tests/slam/test_lossless_surface_storage_handoff.py#L29)
- [`test_actual_go2_packets_have_identical_history_and_meet_frozen_storage_target`](../../tests/slam/test_lossless_surface_storage_handoff.py#L35)

## Categorical retained surface-support cover and constrained offline consumers

### [src/slam/surface_evidence_grid.py](../../src/slam/surface_evidence_grid.py)

Owner: [retained-surface-grid](catalogue.md#retained-surface-grid).

- [`_coordinate`](../../src/slam/surface_evidence_grid.py#L23)
- [`SurfaceGridSpec`](../../src/slam/surface_evidence_grid.py#L28)
- [`SurfaceGridSpec.__post_init__`](../../src/slam/surface_evidence_grid.py#L37)
- [`SurfaceGridSpec.snapshot`](../../src/slam/surface_evidence_grid.py#L51)
- [`SurfaceObservationMask`](../../src/slam/surface_evidence_grid.py#L58)
- [`SurfaceObservationMask.snapshot`](../../src/slam/surface_evidence_grid.py#L64)
- [`RetainedSurfaceGrid`](../../src/slam/surface_evidence_grid.py#L71)
- [`RetainedSurfaceGrid.states`](../../src/slam/surface_evidence_grid.py#L79)
- [`RetainedSurfaceGrid.cell`](../../src/slam/surface_evidence_grid.py#L82)
- [`RetainedSurfaceGrid.query_cell`](../../src/slam/surface_evidence_grid.py#L95)
- [`RetainedSurfaceGrid.snapshot`](../../src/slam/surface_evidence_grid.py#L106)
- [`_raster_indices`](../../src/slam/surface_evidence_grid.py#L121)
- [`_observation_mask`](../../src/slam/surface_evidence_grid.py#L138)
- [`_project_verified_observations`](../../src/slam/surface_evidence_grid.py#L156)
- [`project_surface_history`](../../src/slam/surface_evidence_grid.py#L164)

### [src/exploration/surface_navigation_preview.py](../../src/exploration/surface_navigation_preview.py)

Owner: [retained-surface-grid](catalogue.md#retained-surface-grid).

- [`SurfaceNavigationPreview`](../../src/exploration/surface_navigation_preview.py#L14)
- [`SurfaceNavigationPreview.snapshot`](../../src/exploration/surface_navigation_preview.py#L23)
- [`surface_navigation_preview`](../../src/exploration/surface_navigation_preview.py#L34)

### [tests/slam/test_surface_evidence_grid.py](../../tests/slam/test_surface_evidence_grid.py)

Owner: [retained-surface-grid](catalogue.md#retained-surface-grid).

- [`spec`](../../tests/slam/test_surface_evidence_grid.py#L25)
- [`synthetic_mask`](../../tests/slam/test_surface_evidence_grid.py#L30)
- [`rational_oracle`](../../tests/slam/test_surface_evidence_grid.py#L36)
- [`test_no_exact_closed_box_cell_is_lost_at_boundaries`](../../tests/slam/test_surface_evidence_grid.py#L57)
- [`test_union_matches_independent_rational_fixture_and_keeps_occluded_prefix_unknown`](../../tests/slam/test_surface_evidence_grid.py#L66)
- [`test_invalid_grid_domain_refuses`](../../tests/slam/test_surface_evidence_grid.py#L79)
- [`test_unsupported_sample_domain_is_not_clamped`](../../tests/slam/test_surface_evidence_grid.py#L84)
- [`test_original_stamps_bias_and_union_survive_revisits`](../../tests/slam/test_surface_evidence_grid.py#L89)
- [`test_empty_owned_map_is_unknown_not_free_and_wrong_inputs_refuse`](../../tests/slam/test_surface_evidence_grid.py#L116)
- [`test_categorical_query_distinguishes_support_unknown_outside_and_unsupported`](../../tests/slam/test_surface_evidence_grid.py#L126)
- [`test_unsupported_negative_evidence_cannot_delete_old_support`](../../tests/slam/test_surface_evidence_grid.py#L154)
- [`test_missing_and_expired_updates_preserve_cells_and_reset_requires_new_owner`](../../tests/slam/test_surface_evidence_grid.py#L164)
- [`test_read_transaction_refuses_reentrancy_and_discards_invalidated_candidate`](../../tests/slam/test_surface_evidence_grid.py#L185)
- [`test_writer_waits_for_consistent_read_and_old_view_has_old_revision`](../../tests/slam/test_surface_evidence_grid.py#L202)
- [`test_projection_detects_corrupt_storage_even_if_consumer_reads_nothing`](../../tests/slam/test_surface_evidence_grid.py#L220)
- [`test_unknown_histories_cannot_project`](../../tests/slam/test_surface_evidence_grid.py#L231)
- [`test_real_consumers_do_not_route_through_unknown`](../../tests/slam/test_surface_evidence_grid.py#L249)
- [`test_stale_foreign_invalidated_and_injected_free_compatibility_views_refuse`](../../tests/slam/test_surface_evidence_grid.py#L264)

### [tests/slam/test_surface_grid_handoff.py](../../tests/slam/test_surface_grid_handoff.py)

Owner: [retained-surface-grid](catalogue.md#retained-surface-grid).

- [`independently_check_boxes`](../../tests/slam/test_surface_grid_handoff.py#L28)
- [`test_actual_go2_history_projects_without_inventing_free_navigation`](../../tests/slam/test_surface_grid_handoff.py#L55)

### [tests/slam/test_categorical_map_camera_replay.py](../../tests/slam/test_categorical_map_camera_replay.py)

Owner: [retained-surface-grid](catalogue.md#retained-surface-grid).

- [`test_actual_camera_replay_keeps_unsupported_regions_unknown`](../../tests/slam/test_categorical_map_camera_replay.py#L36)

## Static existing-camera free-space premise inventory and fixed Go2 diagnostics

### [src/slam/free_space_source_audit.py](../../src/slam/free_space_source_audit.py)

Owner: [free-space-source-audit](catalogue.md#free-space-source-audit).

- [`_text`](../../src/slam/free_space_source_audit.py#L17)
- [`_sha`](../../src/slam/free_space_source_audit.py#L21)
- [`_canonical`](../../src/slam/free_space_source_audit.py#L25)
- [`FreeSpaceSourceAudit`](../../src/slam/free_space_source_audit.py#L30)
- [`FreeSpaceSourceAudit.snapshot`](../../src/slam/free_space_source_audit.py#L33)
- [`audit_free_space_source`](../../src/slam/free_space_source_audit.py#L37)

### [tests/slam/test_free_space_source_audit.py](../../tests/slam/test_free_space_source_audit.py)

Owner: [free-space-source-audit](catalogue.md#free-space-source-audit).

- [`test_actual_owned_input_digest_and_structural_visibility_are_distinct_from_free`](../../tests/slam/test_free_space_source_audit.py#L22)
- [`test_malformed_or_mismatched_inputs_refuse`](../../tests/slam/test_free_space_source_audit.py#L48)
- [`test_external_inputs_cannot_be_compiled_as_bound_source`](../../tests/slam/test_free_space_source_audit.py#L58)

### [tests/slam/test_free_space_camera_campaign.py](../../tests/slam/test_free_space_camera_campaign.py)

Owner: [free-space-source-audit](catalogue.md#free-space-source-audit).

- [`recipes`](../../tests/slam/test_free_space_camera_campaign.py#L39)
- [`test_frozen_actual_camera_free_space_premises_and_policy_refusals`](../../tests/slam/test_free_space_camera_campaign.py#L70)

### [tests/slam/test_free_region_feasibility.py](../../tests/slam/test_free_region_feasibility.py)

Owner: [free-space-source-audit](catalogue.md#free-space-source-audit).

- [`sphere_probe_xml`](../../tests/slam/test_free_region_feasibility.py#L36)
- [`test_frozen_go2_region_sampling_premises`](../../tests/slam/test_free_region_feasibility.py#L47)

### [tests/slam/test_restricted_depth_screen.py](../../tests/slam/test_restricted_depth_screen.py)

Owner: [free-space-source-audit](catalogue.md#free-space-source-audit).

- [`screen_depth`](../../tests/slam/test_restricted_depth_screen.py#L57)
- [`test_depth_screen_cutoff_and_invalid_returns`](../../tests/slam/test_restricted_depth_screen.py#L72)
- [`camera_geometry`](../../tests/slam/test_restricted_depth_screen.py#L76)
- [`probe_xml`](../../tests/slam/test_restricted_depth_screen.py#L86)
- [`score_visible_sphere`](../../tests/slam/test_restricted_depth_screen.py#L111)
- [`check_map_preflight`](../../tests/slam/test_restricted_depth_screen.py#L134)
- [`test_frozen_restricted_go2_depth_screen`](../../tests/slam/test_restricted_depth_screen.py#L148)

### [tests/slam/test_second_depth_view.py](../../tests/slam/test_second_depth_view.py)

Owner: [free-space-source-audit](catalogue.md#free-space-source-audit).

- [`authored_xml`](../../tests/slam/test_second_depth_view.py#L42)
- [`camera_frame`](../../tests/slam/test_second_depth_view.py#L63)
- [`clip_distances`](../../tests/slam/test_second_depth_view.py#L68)
- [`project_pixels`](../../tests/slam/test_second_depth_view.py#L72)
- [`nominal_ray`](../../tests/slam/test_second_depth_view.py#L80)
- [`score_view`](../../tests/slam/test_second_depth_view.py#L92)
- [`check_nominated_hits`](../../tests/slam/test_second_depth_view.py#L119)
- [`check_pair`](../../tests/slam/test_second_depth_view.py#L134)
- [`test_second_depth_view_on_fixed_go2_pairs`](../../tests/slam/test_second_depth_view.py#L155)

### [tests/slam/test_depth_geometry_participation.py](../../tests/slam/test_depth_geometry_participation.py)

Owner: [free-space-source-audit](catalogue.md#free-space-source-audit).

- [`verified_report`](../../tests/slam/test_depth_geometry_participation.py#L34)
- [`alpha_variant`](../../tests/slam/test_depth_geometry_participation.py#L45)
- [`submitted_inventory`](../../tests/slam/test_depth_geometry_participation.py#L57)
- [`label_identity_digest`](../../tests/slam/test_depth_geometry_participation.py#L103)
- [`render_view`](../../tests/slam/test_depth_geometry_participation.py#L115)
- [`sphere_check`](../../tests/slam/test_depth_geometry_participation.py#L132)
- [`test_classic_depth_geometry_participation`](../../tests/slam/test_depth_geometry_participation.py#L153)

## Nominal same-body collision/rendered-mesh association and protrusion diagnostics

### [src/slam/collision_visual_correspondence.py](../../src/slam/collision_visual_correspondence.py)

Owner: [collision-visual-correspondence](catalogue.md#collision-visual-correspondence).

- [`_sha`](../../src/slam/collision_visual_correspondence.py#L23)
- [`_payload`](../../src/slam/collision_visual_correspondence.py#L27)
- [`geom_rotation`](../../src/slam/collision_visual_correspondence.py#L31)
- [`body_mesh_vertices`](../../src/slam/collision_visual_correspondence.py#L38)
- [`primitive_support_point`](../../src/slam/collision_visual_correspondence.py#L53)
- [`CollisionVisualAudit`](../../src/slam/collision_visual_correspondence.py#L84)
- [`CollisionVisualAudit.snapshot`](../../src/slam/collision_visual_correspondence.py#L87)
- [`audit_collision_visual_correspondence`](../../src/slam/collision_visual_correspondence.py#L91)

### [tests/slam/test_collision_visual_correspondence.py](../../tests/slam/test_collision_visual_correspondence.py)

Owner: [collision-visual-correspondence](catalogue.md#collision-visual-correspondence).

- [`test_primitive_support_membership_and_independent_oracles`](../../tests/slam/test_collision_visual_correspondence.py#L21)
- [`test_invalid_or_unsupported_support_inputs_refuse`](../../tests/slam/test_collision_visual_correspondence.py#L51)
- [`recipe`](../../tests/slam/test_collision_visual_correspondence.py#L60)
- [`audit`](../../tests/slam/test_collision_visual_correspondence.py#L69)
- [`test_actual_compiled_candidate_association_plane_and_own_margin_are_not_contact_permission`](../../tests/slam/test_collision_visual_correspondence.py#L75)
- [`test_missing_or_other_articulated_body_visuals_do_not_get_borrowed`](../../tests/slam/test_collision_visual_correspondence.py#L98)
- [`test_additional_unsupported_rendered_primitive_is_not_ignored_in_outer_cover`](../../tests/slam/test_collision_visual_correspondence.py#L104)
- [`test_no_tested_plane_separation_is_not_solid_containment_or_visibility`](../../tests/slam/test_collision_visual_correspondence.py#L111)

### [tests/slam/test_collision_visual_model_audit.py](../../tests/slam/test_collision_visual_model_audit.py)

Owner: [collision-visual-correspondence](catalogue.md#collision-visual-correspondence).

- [`test_both_qualified_models_retain_rigid_correspondence_and_explicit_unknown_coverage`](../../tests/slam/test_collision_visual_model_audit.py#L31)

## Complete conditional nominal collision-volume to mesh-surface covers

### [src/slam/collision_volume_cover.py](../../src/slam/collision_volume_cover.py)

Owner: [collision-volume-cover](catalogue.md#collision-volume-cover).

- [`_payload`](../../src/slam/collision_volume_cover.py#L25)
- [`_sha`](../../src/slam/collision_volume_cover.py#L29)
- [`_pose`](../../src/slam/collision_volume_cover.py#L33)
- [`_exact_pose`](../../src/slam/collision_volume_cover.py#L42)
- [`_affine`](../../src/slam/collision_volume_cover.py#L46)
- [`_norm`](../../src/slam/collision_volume_cover.py#L50)
- [`AffineMeshSurface`](../../src/slam/collision_volume_cover.py#L55)
- [`AffineMeshSurface.__post_init__`](../../src/slam/collision_volume_cover.py#L63)
- [`AffineMeshSurface.from_arrays`](../../src/slam/collision_volume_cover.py#L76)
- [`AffineMeshSurface.vertices`](../../src/slam/collision_volume_cover.py#L87)
- [`AffineMeshSurface.faces`](../../src/slam/collision_volume_cover.py#L91)
- [`AffineMeshSurface.referenced_indices`](../../src/slam/collision_volume_cover.py#L95)
- [`AffineMeshSurface.snapshot`](../../src/slam/collision_volume_cover.py#L98)
- [`NominalVolumeCover`](../../src/slam/collision_volume_cover.py#L105)
- [`NominalVolumeCover.snapshot`](../../src/slam/collision_volume_cover.py#L112)
- [`NominalVolumeCover.arrays`](../../src/slam/collision_volume_cover.py#L115)
- [`enclosing_halfsize`](../../src/slam/collision_volume_cover.py#L122)
- [`build_nominal_volume_cover`](../../src/slam/collision_volume_cover.py#L135)
- [`model_surface`](../../src/slam/collision_volume_cover.py#L204)
- [`ModelVolumeCovers`](../../src/slam/collision_volume_cover.py#L214)
- [`ModelVolumeCovers.snapshot`](../../src/slam/collision_volume_cover.py#L218)
- [`audit_model_volume_covers`](../../src/slam/collision_volume_cover.py#L221)

### [tests/slam/test_collision_volume_cover.py](../../tests/slam/test_collision_volume_cover.py)

Owner: [collision-volume-cover](catalogue.md#collision-volume-cover).

- [`affine`](../../tests/slam/test_collision_volume_cover.py#L19)
- [`verify_small`](../../tests/slam/test_collision_volume_cover.py#L23)
- [`triangle`](../../tests/slam/test_collision_volume_cover.py#L49)
- [`test_complete_exact_cells_corners_and_outward_distances`](../../tests/slam/test_collision_volume_cover.py#L56)
- [`test_volume_interior_cannot_be_replaced_by_boundary_distance`](../../tests/slam/test_collision_volume_cover.py#L65)
- [`test_unused_vertex_at_collider_centre_cannot_be_a_surface_witness`](../../tests/slam/test_collision_volume_cover.py#L77)
- [`test_valid_non_nearest_selector_can_only_change_component_tightness`](../../tests/slam/test_collision_volume_cover.py#L86)
- [`test_bad_vertex_selection_refuses_without_partial_bound`](../../tests/slam/test_collision_volume_cover.py#L97)
- [`test_kd_distances_are_not_bound_inputs`](../../tests/slam/test_collision_volume_cover.py#L102)
- [`test_unavailable_inputs_and_work_limit_do_not_produce_a_bound`](../../tests/slam/test_collision_volume_cover.py#L114)
- [`test_direct_mesh_construction_cannot_bypass_referenced_vertex_validation`](../../tests/slam/test_collision_volume_cover.py#L120)
- [`test_cover_and_mesh_arrays_snapshots_remain_immutable_and_untrusted_by_consumer`](../../tests/slam/test_collision_volume_cover.py#L125)
- [`test_model_component_aggregate_requires_every_candidate`](../../tests/slam/test_collision_volume_cover.py#L136)

### [tests/slam/test_collision_volume_model_audit.py](../../tests/slam/test_collision_volume_model_audit.py)

Owner: [collision-volume-cover](catalogue.md#collision-volume-cover).

- [`exact_affine`](../../tests/slam/test_collision_volume_model_audit.py#L31)
- [`independent_certificate_checks`](../../tests/slam/test_collision_volume_model_audit.py#L35)
- [`test_both_qualified_models_have_complete_checkable_nominal_volume_components`](../../tests/slam/test_collision_volume_model_audit.py#L104)

### [tests/slam/test_camera_matched_collision_cover.py](../../tests/slam/test_camera_matched_collision_cover.py)

Owner: [collision-volume-cover](catalogue.md#collision-volume-cover).

- [`match_vertices`](../../tests/slam/test_camera_matched_collision_cover.py#L35)
- [`test_camera_matching_requires_label_depth_and_metric_agreement`](../../tests/slam/test_camera_matched_collision_cover.py#L66)
- [`capture_views`](../../tests/slam/test_camera_matched_collision_cover.py#L82)
- [`evaluate_surface`](../../tests/slam/test_camera_matched_collision_cover.py#L115)
- [`restrict_cover`](../../tests/slam/test_camera_matched_collision_cover.py#L146)
- [`test_restricted_cover_uses_only_selected_referenced_vertices`](../../tests/slam/test_camera_matched_collision_cover.py#L168)
- [`evaluate_model`](../../tests/slam/test_camera_matched_collision_cover.py#L189)
- [`test_camera_matched_collision_cover_on_both_archived_models`](../../tests/slam/test_camera_matched_collision_cover.py#L256)

## Archived Go2 depth versus nominal ray and geometry diagnostics

### [scripts/audit_admitted_go2_region.py](../../scripts/audit_admitted_go2_region.py)

Owner: [admitted-region-audit](catalogue.md#admitted-region-audit).

- [`read_baseline`](../../scripts/audit_admitted_go2_region.py#L29)
- [`ray_report`](../../scripts/audit_admitted_go2_region.py#L64)
- [`geometry_separation`](../../scripts/audit_admitted_go2_region.py#L113)
- [`audit_region`](../../scripts/audit_admitted_go2_region.py#L135)
- [`main`](../../scripts/audit_admitted_go2_region.py#L191)

## Opt-in known-scene waypoint pilot using simulator state

### [src/exploration/evaluation/scene_prior.py](../../src/exploration/evaluation/scene_prior.py)

Owner: [simulator-scene-prior](catalogue.md#simulator-scene-prior).

- [`static_geometry`](../../src/exploration/evaluation/scene_prior.py#L37)
- [`prior_grid`](../../src/exploration/evaluation/scene_prior.py#L48)
- [`fresh_body_poses`](../../src/exploration/evaluation/scene_prior.py#L75)
- [`ScenePriorNavigation`](../../src/exploration/evaluation/scene_prior.py#L98)
- [`ScenePriorNavigation.__init__`](../../src/exploration/evaluation/scene_prior.py#L101)
- [`ScenePriorNavigation._runner_for_leg`](../../src/exploration/evaluation/scene_prior.py#L120)
- [`ScenePriorNavigation.planning_grid`](../../src/exploration/evaluation/scene_prior.py#L126)
- [`ScenePriorNavigation.measurement_state`](../../src/exploration/evaluation/scene_prior.py#L132)
- [`ScenePriorNavigation.step_once`](../../src/exploration/evaluation/scene_prior.py#L155)
- [`pilot_result`](../../src/exploration/evaluation/scene_prior.py#L201)
- [`withdrawal_result`](../../src/exploration/evaluation/scene_prior.py#L237)
- [`run_scene_prior`](../../src/exploration/evaluation/scene_prior.py#L268)

### [src/exploration/evaluation/cooperative_scene_prior.py](../../src/exploration/evaluation/cooperative_scene_prior.py)

Owner: [simulator-scene-prior](catalogue.md#simulator-scene-prior).

- [`reservation_grid`](../../src/exploration/evaluation/cooperative_scene_prior.py#L27)
- [`reserve_slack`](../../src/exploration/evaluation/cooperative_scene_prior.py#L39)
- [`geometry_digest`](../../src/exploration/evaluation/cooperative_scene_prior.py#L57)
- [`proper_pose`](../../src/exploration/evaluation/cooperative_scene_prior.py#L67)
- [`CooperativeBodySource`](../../src/exploration/evaluation/cooperative_scene_prior.py#L74)
- [`CooperativeBodySource.__init__`](../../src/exploration/evaluation/cooperative_scene_prior.py#L77)
- [`CooperativeBodySource._unsupported_model`](../../src/exploration/evaluation/cooperative_scene_prior.py#L109)
- [`CooperativeBodySource._refuse`](../../src/exploration/evaluation/cooperative_scene_prior.py#L112)
- [`CooperativeBodySource.read_for`](../../src/exploration/evaluation/cooperative_scene_prior.py#L116)
- [`cooperative_result`](../../src/exploration/evaluation/cooperative_scene_prior.py#L156)
- [`cooperative_withdrawal_result`](../../src/exploration/evaluation/cooperative_scene_prior.py#L189)

### [scripts/verify_scene_prior_pair.py](../../scripts/verify_scene_prior_pair.py)

Owner: [simulator-scene-prior](catalogue.md#simulator-scene-prior).

- [`max_gap`](../../scripts/verify_scene_prior_pair.py#L19)
- [`verify_pair`](../../scripts/verify_scene_prior_pair.py#L25)
- [`verify_cooperative_pair`](../../scripts/verify_scene_prior_pair.py#L92)
- [`main`](../../scripts/verify_scene_prior_pair.py#L152)

### [tests/exploration/test_scene_prior.py](../../tests/exploration/test_scene_prior.py)

Owner: [simulator-scene-prior](catalogue.md#simulator-scene-prior).

- [`scene_inputs`](../../tests/exploration/test_scene_prior.py#L22)
- [`test_prior_uses_whole_cells_and_keeps_exterior_unknown`](../../tests/exploration/test_scene_prior.py#L30)
- [`test_scene_and_pose_binding`](../../tests/exploration/test_scene_prior.py#L52)
- [`test_evaluation_scope_refuses_unregistered_scenario`](../../tests/exploration/test_scene_prior.py#L81)
- [`test_prior_diagnostics_name_the_actual_navigation_sources`](../../tests/exploration/test_scene_prior.py#L86)
- [`test_withdrawal_latches_idle_while_valid_pose_frames_continue`](../../tests/exploration/test_scene_prior.py#L97)
- [`test_held_out_fixture_requires_a_detour`](../../tests/exploration/test_scene_prior.py#L115)
- [`test_held_out_follower_reaches_the_bend_before_aiming_for_goal`](../../tests/exploration/test_scene_prior.py#L135)

### [tests/exploration/test_cooperative_scene_prior.py](../../tests/exploration/test_cooperative_scene_prior.py)

Owner: [simulator-scene-prior](catalogue.md#simulator-scene-prior).

- [`inputs`](../../tests/exploration/test_cooperative_scene_prior.py#L26)
- [`test_both_routes_fit_and_crossing_work_area_refuses`](../../tests/exploration/test_cooperative_scene_prior.py#L47)
- [`test_existing_motion_guard_blocks_the_virtual_boundary`](../../tests/exploration/test_cooperative_scene_prior.py#L66)
- [`test_shared_body_binding_latches_refusal_for_both_robots`](../../tests/exploration/test_cooperative_scene_prior.py#L100)
- [`test_both_body_poses_admitted_from_the_same_fresh_state`](../../tests/exploration/test_cooperative_scene_prior.py#L141)
- [`test_deliberate_shared_withdrawal_keeps_both_roles_idle_during_tail`](../../tests/exploration/test_cooperative_scene_prior.py#L149)

## Offline classic MuJoCo and Warp comparison

### [scripts/benchmark_mujoco_warp.py](../../scripts/benchmark_mujoco_warp.py)

Owner: [mujoco-warp-offline-benchmark](catalogue.md#mujoco-warp-offline-benchmark).

- [`save_json`](../../scripts/benchmark_mujoco_warp.py#L44)
- [`request`](../../scripts/benchmark_mujoco_warp.py#L48)
- [`record_vram`](../../scripts/benchmark_mujoco_warp.py#L57)
- [`dashboard`](../../scripts/benchmark_mujoco_warp.py#L88)
- [`command_frame`](../../scripts/benchmark_mujoco_warp.py#L96)
- [`freeze_dashboard`](../../scripts/benchmark_mujoco_warp.py#L104)
- [`camera_settings`](../../scripts/benchmark_mujoco_warp.py#L139)
- [`verify_frame`](../../scripts/benchmark_mujoco_warp.py#L149)
- [`read_gl_identity`](../../scripts/benchmark_mujoco_warp.py#L158)
- [`verify_gl`](../../scripts/benchmark_mujoco_warp.py#L182)
- [`unpack_rgb`](../../scripts/benchmark_mujoco_warp.py#L195)
- [`ClassicCamera`](../../scripts/benchmark_mujoco_warp.py#L202)
- [`ClassicCamera.__init__`](../../scripts/benchmark_mujoco_warp.py#L203)
- [`ClassicCamera.capture`](../../scripts/benchmark_mujoco_warp.py#L219)
- [`ClassicCamera.close`](../../scripts/benchmark_mujoco_warp.py#L236)
- [`WarpCamera`](../../scripts/benchmark_mujoco_warp.py#L240)
- [`WarpCamera.__init__`](../../scripts/benchmark_mujoco_warp.py#L241)
- [`WarpCamera.render_only`](../../scripts/benchmark_mujoco_warp.py#L269)
- [`WarpCamera.capture`](../../scripts/benchmark_mujoco_warp.py#L285)
- [`WarpCamera.close`](../../scripts/benchmark_mujoco_warp.py#L300)
- [`make_consumers`](../../scripts/benchmark_mujoco_warp.py#L304)
- [`summarize`](../../scripts/benchmark_mujoco_warp.py#L313)
- [`timed_frames`](../../scripts/benchmark_mujoco_warp.py#L321)
- [`frozen_render`](../../scripts/benchmark_mujoco_warp.py#L370)
- [`bridge_run`](../../scripts/benchmark_mujoco_warp.py#L388)
- [`contact_pairs`](../../scripts/benchmark_mujoco_warp.py#L444)
- [`step_replay`](../../scripts/benchmark_mujoco_warp.py#L449)
- [`e33`](../../scripts/benchmark_mujoco_warp.py#L544)
- [`main`](../../scripts/benchmark_mujoco_warp.py#L638)

### [scripts/audit_warp_contact_fields.py](../../scripts/audit_warp_contact_fields.py)

Owner: [mujoco-warp-offline-benchmark](catalogue.md#mujoco-warp-offline-benchmark).

- [`canonical`](../../scripts/audit_warp_contact_fields.py#L22)
- [`legacy`](../../scripts/audit_warp_contact_fields.py#L26)
- [`audit`](../../scripts/audit_warp_contact_fields.py#L31)
- [`main`](../../scripts/audit_warp_contact_fields.py#L78)

### [tests/test_mujoco_warp_benchmark.py](../../tests/test_mujoco_warp_benchmark.py)

Owner: [mujoco-warp-offline-benchmark](catalogue.md#mujoco-warp-offline-benchmark).

- [`BenchmarkContracts`](../../tests/test_mujoco_warp_benchmark.py#L15)
- [`BenchmarkContracts.test_packed_rgb_order_and_axial_metres`](../../tests/test_mujoco_warp_benchmark.py#L16)
- [`BenchmarkContracts.test_contact_pairs_use_canonical_geom_fields`](../../tests/test_mujoco_warp_benchmark.py#L29)
- [`BenchmarkContracts.test_no_return_far_cutoff_and_free_space_refusal`](../../tests/test_mujoco_warp_benchmark.py#L42)
- [`BenchmarkContracts.test_requested_gl_adapter_fails_closed`](../../tests/test_mujoco_warp_benchmark.py#L50)
- [`BenchmarkContracts.test_renderer_identity_independent_of_compatibility_audit`](../../tests/test_mujoco_warp_benchmark.py#L65)

## Offline RGB-D SLAM correspondence benchmark

### [scripts/benchmark_slam_gpu.py](../../scripts/benchmark_slam_gpu.py)

Owner: [slam-gpu-offline-benchmark](catalogue.md#slam-gpu-offline-benchmark).

- [`timestamp`](../../scripts/benchmark_slam_gpu.py#L43)
- [`sha256`](../../scripts/benchmark_slam_gpu.py#L47)
- [`write_json`](../../scripts/benchmark_slam_gpu.py#L52)
- [`revision`](../../scripts/benchmark_slam_gpu.py#L56)
- [`capture`](../../scripts/benchmark_slam_gpu.py#L60)
- [`read_replay`](../../scripts/benchmark_slam_gpu.py#L114)
- [`pipeline`](../../scripts/benchmark_slam_gpu.py#L133)
- [`registration_row`](../../scripts/benchmark_slam_gpu.py#L142)
- [`rejection_cases`](../../scripts/benchmark_slam_gpu.py#L149)
- [`replay`](../../scripts/benchmark_slam_gpu.py#L188)
- [`correspondences`](../../scripts/benchmark_slam_gpu.py#L226)
- [`pose_errors`](../../scripts/benchmark_slam_gpu.py#L260)
- [`compare`](../../scripts/benchmark_slam_gpu.py#L267)
- [`main`](../../scripts/benchmark_slam_gpu.py#L318)

### [scripts/slam_warp_correspondence.py](../../scripts/slam_warp_correspondence.py)

Owner: [slam-gpu-offline-benchmark](catalogue.md#slam-gpu-offline-benchmark).


### [tests/slam/test_slam_gpu_benchmark.py](../../tests/slam/test_slam_gpu_benchmark.py)

Owner: [slam-gpu-offline-benchmark](catalogue.md#slam-gpu-offline-benchmark).

- [`ReplayContracts`](../../tests/slam/test_slam_gpu_benchmark.py#L14)
- [`ReplayContracts.test_rejects_changed_archive_and_out_of_order_clock`](../../tests/slam/test_slam_gpu_benchmark.py#L15)
- [`ReplayContracts.test_cpu_refuses_invalid_overlap_and_rank_loss`](../../tests/slam/test_slam_gpu_benchmark.py#L30)
- [`ReplayContracts.test_cuda_resolves_ties_and_preserves_strict_cutoff`](../../tests/slam/test_slam_gpu_benchmark.py#L39)

## Offline YOLO CPU and CUDA comparison

### [scripts/benchmark_yolo_gpu.py](../../scripts/benchmark_yolo_gpu.py)

Owner: [yolo-gpu-offline-benchmark](catalogue.md#yolo-gpu-offline-benchmark).

- [`iou`](../../scripts/benchmark_yolo_gpu.py#L34)
- [`match`](../../scripts/benchmark_yolo_gpu.py#L42)
- [`detect`](../../scripts/benchmark_yolo_gpu.py#L66)
- [`verify_backend`](../../scripts/benchmark_yolo_gpu.py#L78)
- [`diagnostic_images`](../../scripts/benchmark_yolo_gpu.py#L89)
- [`diagnostics`](../../scripts/benchmark_yolo_gpu.py#L116)
- [`render_one`](../../scripts/benchmark_yolo_gpu.py#L132)
- [`timing`](../../scripts/benchmark_yolo_gpu.py#L144)
- [`compare_rows`](../../scripts/benchmark_yolo_gpu.py#L248)
- [`label_score`](../../scripts/benchmark_yolo_gpu.py#L270)
- [`main`](../../scripts/benchmark_yolo_gpu.py#L282)

### [tests/perception/test_yolo_gpu_benchmark.py](../../tests/perception/test_yolo_gpu_benchmark.py)

Owner: [yolo-gpu-offline-benchmark](catalogue.md#yolo-gpu-offline-benchmark).

- [`box`](../../tests/perception/test_yolo_gpu_benchmark.py#L9)
- [`test_matching_uses_cardinality_and_class_gate`](../../tests/perception/test_yolo_gpu_benchmark.py#L13)
- [`test_empty_and_threshold_flip_denominator`](../../tests/perception/test_yolo_gpu_benchmark.py#L23)
- [`test_label_score_ignores_unlabeled_images`](../../tests/perception/test_yolo_gpu_benchmark.py#L36)

## Offline Warp RGB-D readback and cleanup comparison

### [scripts/benchmark_warp_readback.py](../../scripts/benchmark_warp_readback.py)

Owner: [warp-readback-offline-benchmark](catalogue.md#warp-readback-offline-benchmark).

- [`prepare_pixels`](../../scripts/benchmark_warp_readback.py#L32)
- [`check_layout`](../../scripts/benchmark_warp_readback.py#L55)
- [`check_crop`](../../scripts/benchmark_warp_readback.py#L64)
- [`host_prepare`](../../scripts/benchmark_warp_readback.py#L70)
- [`DevicePrepare`](../../scripts/benchmark_warp_readback.py#L94)
- [`DevicePrepare.__init__`](../../scripts/benchmark_warp_readback.py#L95)
- [`DevicePrepare.run`](../../scripts/benchmark_warp_readback.py#L113)
- [`DevicePrepare.read`](../../scripts/benchmark_warp_readback.py#L120)
- [`verify_arrays`](../../scripts/benchmark_warp_readback.py#L129)
- [`encode`](../../scripts/benchmark_warp_readback.py#L136)
- [`free_mib`](../../scripts/benchmark_warp_readback.py#L145)
- [`confirm_input`](../../scripts/benchmark_warp_readback.py#L151)
- [`scene`](../../scripts/benchmark_warp_readback.py#L160)
- [`collect_host`](../../scripts/benchmark_warp_readback.py#L198)
- [`collect_device`](../../scripts/benchmark_warp_readback.py#L212)
- [`compare_case`](../../scripts/benchmark_warp_readback.py#L225)
- [`main`](../../scripts/benchmark_warp_readback.py#L300)

### [tests/test_warp_readback_benchmark.py](../../tests/test_warp_readback_benchmark.py)

Owner: [warp-readback-offline-benchmark](catalogue.md#warp-readback-offline-benchmark).

- [`data`](../../tests/test_warp_readback_benchmark.py#L9)
- [`test_host_layout_and_crop`](../../tests/test_warp_readback_benchmark.py#L21)
- [`test_gpu_exact_boundary_and_order`](../../tests/test_warp_readback_benchmark.py#L37)

## Offline H.264 CPU and NVENC export comparison

### [scripts/benchmark_nvenc_video.py](../../scripts/benchmark_nvenc_video.py)

Owner: [nvenc-video-offline-benchmark](catalogue.md#nvenc-video-offline-benchmark).

- [`timestamp`](../../scripts/benchmark_nvenc_video.py#L39)
- [`sha256`](../../scripts/benchmark_nvenc_video.py#L43)
- [`write_json`](../../scripts/benchmark_nvenc_video.py#L48)
- [`check_replay`](../../scripts/benchmark_nvenc_video.py#L52)
- [`read_archive`](../../scripts/benchmark_nvenc_video.py#L63)
- [`encode_only`](../../scripts/benchmark_nvenc_video.py#L73)
- [`psnr_luma`](../../scripts/benchmark_nvenc_video.py#L111)
- [`metadata`](../../scripts/benchmark_nvenc_video.py#L118)
- [`verify_video`](../../scripts/benchmark_nvenc_video.py#L129)
- [`main`](../../scripts/benchmark_nvenc_video.py#L187)

### [tests/exploration/test_nvenc_video_benchmark.py](../../tests/exploration/test_nvenc_video_benchmark.py)

Owner: [nvenc-video-offline-benchmark](catalogue.md#nvenc-video-offline-benchmark).

- [`test_encoder_command_preserves_explicit_cpu_and_gpu_selection`](../../tests/exploration/test_nvenc_video_benchmark.py#L10)
- [`test_unavailable_nvenc_keeps_logs_and_partial_without_fallback`](../../tests/exploration/test_nvenc_video_benchmark.py#L23)
- [`test_broken_pipe_waits_and_preserves_log`](../../tests/exploration/test_nvenc_video_benchmark.py#L47)
- [`test_ffmpeg_metadata_requires_actual_h264_rate_and_dimensions`](../../tests/exploration/test_nvenc_video_benchmark.py#L63)

## Offline GPU-resident Go2 open-loop control sweep

### [scripts/benchmark_warp_graph_rollout.py](../../scripts/benchmark_warp_graph_rollout.py)

Owner: [warp-graph-offline-rollout](catalogue.md#warp-graph-offline-rollout).

- [`control_sweep`](../../scripts/benchmark_warp_graph_rollout.py#L35)
- [`contact_table`](../../scripts/benchmark_warp_graph_rollout.py#L44)
- [`apply_control`](../../scripts/benchmark_warp_graph_rollout.py#L74)
- [`sample_world`](../../scripts/benchmark_warp_graph_rollout.py#L88)
- [`sample_contacts`](../../scripts/benchmark_warp_graph_rollout.py#L113)
- [`finish_step`](../../scripts/benchmark_warp_graph_rollout.py#L132)
- [`data_arrays`](../../scripts/benchmark_warp_graph_rollout.py#L141)
- [`load_fixture`](../../scripts/benchmark_warp_graph_rollout.py#L151)
- [`initialize`](../../scripts/benchmark_warp_graph_rollout.py#L176)
- [`pair_bits`](../../scripts/benchmark_warp_graph_rollout.py#L182)
- [`classic_world`](../../scripts/benchmark_warp_graph_rollout.py#L190)
- [`ClassicRollout`](../../scripts/benchmark_warp_graph_rollout.py#L217)
- [`ClassicRollout.__init__`](../../scripts/benchmark_warp_graph_rollout.py#L218)
- [`ClassicRollout.reset`](../../scripts/benchmark_warp_graph_rollout.py#L231)
- [`ClassicRollout.one`](../../scripts/benchmark_warp_graph_rollout.py#L235)
- [`ClassicRollout.run`](../../scripts/benchmark_warp_graph_rollout.py#L238)
- [`ClassicRollout.close`](../../scripts/benchmark_warp_graph_rollout.py#L247)
- [`GpuRollout`](../../scripts/benchmark_warp_graph_rollout.py#L252)
- [`GpuRollout.__init__`](../../scripts/benchmark_warp_graph_rollout.py#L253)
- [`GpuRollout.reset`](../../scripts/benchmark_warp_graph_rollout.py#L297)
- [`GpuRollout.substep`](../../scripts/benchmark_warp_graph_rollout.py#L305)
- [`GpuRollout.run`](../../scripts/benchmark_warp_graph_rollout.py#L315)
- [`GpuRollout.transfer`](../../scripts/benchmark_warp_graph_rollout.py#L323)
- [`GpuRollout.close`](../../scripts/benchmark_warp_graph_rollout.py#L330)
- [`capacity_exceedances`](../../scripts/benchmark_warp_graph_rollout.py#L334)
- [`score`](../../scripts/benchmark_warp_graph_rollout.py#L340)
- [`compare`](../../scripts/benchmark_warp_graph_rollout.py#L366)
- [`repeat_gate`](../../scripts/benchmark_warp_graph_rollout.py#L387)
- [`motion_gate`](../../scripts/benchmark_warp_graph_rollout.py#L393)
- [`contact_gate`](../../scripts/benchmark_warp_graph_rollout.py#L398)
- [`free_mib`](../../scripts/benchmark_warp_graph_rollout.py#L402)
- [`run`](../../scripts/benchmark_warp_graph_rollout.py#L406)
- [`main`](../../scripts/benchmark_warp_graph_rollout.py#L460)

### [tests/test_warp_graph_rollout.py](../../tests/test_warp_graph_rollout.py)

Owner: [warp-graph-offline-rollout](catalogue.md#warp-graph-offline-rollout).

- [`test_control_sweep_keeps_exact_world_zero_and_order`](../../tests/test_warp_graph_rollout.py#L11)
- [`test_exact_unordered_pair_bitset_and_capacity_refusal`](../../tests/test_warp_graph_rollout.py#L20)
- [`test_contact_and_motion_gates_remain_separate`](../../tests/test_warp_graph_rollout.py#L28)
- [`test_actual_gpu_control_index_and_reset`](../../tests/test_warp_graph_rollout.py#L38)

## Offline dashboard accelerator and companion contention

### [scripts/benchmark_combined_gpu.py](../../scripts/benchmark_combined_gpu.py)

Owner: [combined-gpu-offline-contention](catalogue.md#combined-gpu-offline-contention).

- [`frozen_model`](../../scripts/benchmark_combined_gpu.py#L32)
- [`wait_marker`](../../scripts/benchmark_combined_gpu.py#L43)
- [`summarize`](../../scripts/benchmark_combined_gpu.py#L51)
- [`dashboard`](../../scripts/benchmark_combined_gpu.py#L56)
- [`companion`](../../scripts/benchmark_combined_gpu.py#L150)
- [`overlap`](../../scripts/benchmark_combined_gpu.py#L237)
- [`main`](../../scripts/benchmark_combined_gpu.py#L248)

### [scripts/run_combined_gpu_campaign.py](../../scripts/run_combined_gpu_campaign.py)

Owner: [combined-gpu-offline-contention](catalogue.md#combined-gpu-offline-contention).

- [`launch`](../../scripts/run_combined_gpu_campaign.py#L15)
- [`check_ready`](../../scripts/run_combined_gpu_campaign.py#L24)
- [`require_success`](../../scripts/run_combined_gpu_campaign.py#L34)
- [`campaign`](../../scripts/run_combined_gpu_campaign.py#L39)
- [`main`](../../scripts/run_combined_gpu_campaign.py#L91)

### [scripts/compare_combined_gpu_campaign.py](../../scripts/compare_combined_gpu_campaign.py)

Owner: [combined-gpu-offline-contention](catalogue.md#combined-gpu-offline-contention).

- [`load_report`](../../scripts/compare_combined_gpu_campaign.py#L19)
- [`timed_detections`](../../scripts/compare_combined_gpu_campaign.py#L26)
- [`near_threshold`](../../scripts/compare_combined_gpu_campaign.py#L30)
- [`equivalence`](../../scripts/compare_combined_gpu_campaign.py#L34)
- [`memory`](../../scripts/compare_combined_gpu_campaign.py#L65)
- [`companion_summary`](../../scripts/compare_combined_gpu_campaign.py#L71)
- [`percent_change`](../../scripts/compare_combined_gpu_campaign.py#L91)
- [`admissible_dashboard`](../../scripts/compare_combined_gpu_campaign.py#L95)
- [`aggregate`](../../scripts/compare_combined_gpu_campaign.py#L100)
- [`main`](../../scripts/compare_combined_gpu_campaign.py#L166)

### [tests/test_combined_gpu_contention.py](../../tests/test_combined_gpu_contention.py)

Owner: [combined-gpu-offline-contention](catalogue.md#combined-gpu-offline-contention).

- [`test_overlap_requires_actual_complete_cycle_and_window_coverage`](../../tests/test_combined_gpu_contention.py#L7)
- [`test_summarize_preserves_median_and_p95`](../../tests/test_combined_gpu_contention.py#L17)
- [`test_dashboard_recommendation_requires_all_frozen_gates`](../../tests/test_combined_gpu_contention.py#L21)

## Opt-in dashboard CUDA integration and live comparison

### [src/coordination/dashboard_acceleration.py](../../src/coordination/dashboard_acceleration.py)

Owner: [dashboard-gpu-live-integration](catalogue.md#dashboard-gpu-live-integration).

- [`prepare_dashboard_device`](../../src/coordination/dashboard_acceleration.py#L6)
- [`slam_options`](../../src/coordination/dashboard_acceleration.py#L21)
- [`detector_options`](../../src/coordination/dashboard_acceleration.py#L27)
- [`configure_yolo_pool`](../../src/coordination/dashboard_acceleration.py#L34)
- [`verify_yolo_pool`](../../src/coordination/dashboard_acceleration.py#L40)

### [scripts/dashboard_live_probe.py](../../scripts/dashboard_live_probe.py)

Owner: [dashboard-gpu-live-integration](catalogue.md#dashboard-gpu-live-integration).

- [`HeadlessDashboard`](../../scripts/dashboard_live_probe.py#L19)
- [`HeadlessDashboard.update`](../../scripts/dashboard_live_probe.py#L22)
- [`DashboardProbe`](../../scripts/dashboard_live_probe.py#L26)
- [`DashboardProbe.__init__`](../../scripts/dashboard_live_probe.py#L29)
- [`DashboardProbe._instrument`](../../scripts/dashboard_live_probe.py#L86)
- [`DashboardProbe.snapshot`](../../scripts/dashboard_live_probe.py#L139)

### [scripts/check_dashboard_gpu_replay.py](../../scripts/check_dashboard_gpu_replay.py)

Owner: [dashboard-gpu-live-integration](catalogue.md#dashboard-gpu-live-integration).

- [`run`](../../scripts/check_dashboard_gpu_replay.py#L25)
- [`compare`](../../scripts/check_dashboard_gpu_replay.py#L63)
- [`main`](../../scripts/check_dashboard_gpu_replay.py#L74)

### [scripts/compare_dashboard_gpu_live.py](../../scripts/compare_dashboard_gpu_live.py)

Owner: [dashboard-gpu-live-integration](catalogue.md#dashboard-gpu-live-integration).

- [`distribution`](../../scripts/compare_dashboard_gpu_live.py#L14)
- [`elapsed_ms`](../../scripts/compare_dashboard_gpu_live.py#L20)
- [`load`](../../scripts/compare_dashboard_gpu_live.py#L24)
- [`summarize`](../../scripts/compare_dashboard_gpu_live.py#L35)
- [`analyze`](../../scripts/compare_dashboard_gpu_live.py#L95)
- [`main`](../../scripts/compare_dashboard_gpu_live.py#L139)

### [tests/test_dashboard_gpu_integration.py](../../tests/test_dashboard_gpu_integration.py)

Owner: [dashboard-gpu-live-integration](catalogue.md#dashboard-gpu-live-integration).

- [`test_cpu_default_does_not_load_optional_warp`](../../tests/test_dashboard_gpu_integration.py#L15)
- [`test_explicit_cuda_factory_persists_through_reset_and_refuses_unavailable`](../../tests/test_dashboard_gpu_integration.py#L33)
- [`test_dashboard_options_preserve_other_backend_choices`](../../tests/test_dashboard_gpu_integration.py#L48)
- [`test_device_verification_rejects_silent_cpu_fallback`](../../tests/test_dashboard_gpu_integration.py#L62)
- [`test_live_comparison_is_inconclusive_at_initial_stop`](../../tests/test_dashboard_gpu_integration.py#L75)
