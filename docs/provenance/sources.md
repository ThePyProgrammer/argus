# Primary sources and reading notes

Audit date: 2026-11-30. This is a targeted technique audit, not a systematic literature review. A book, standard, model card, software manual, or arXiv report is labeled separately from a reviewed conference/journal paper. A related paper does not establish historical authorship or correctness of Argus code.

<a id="mujoco"></a>

## mujoco: MuJoCo simulation and sensor documentation

MuJoCo maintainers; original engine: Todorov, Erez, Tassa (2012 / maintained documentation). Official software documentation; original engine paper IROS 2012. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://mujoco.readthedocs.io/en/stable/overview.html).

**Read for:** Computation, camera rendering, model geometry, contacts, and position actuators. Simulation fidelity is a separate question from engine provenance.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="projection"></a>

## projection: Perspective-n-Point pose computation and pinhole camera model

OpenCV maintainers (maintained). Official mathematical/API documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.opencv.org/4.x/d5/d1f/calib3d_solvePnP.html).

**Read for:** Projection equation, coordinate conventions, positive depth, and available pose solvers. Inverse projection needs axial depth and a calibrated camera.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="open3d-cloud"></a>

## open3d-cloud: PointCloud geometry API

Open3D maintainers (0.19 documentation). Official implementation documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://www.open3d.org/docs/release/python_api/open3d.geometry.PointCloud.html).

**Read for:** Voxel downsampling, neighborhood covariance/normals, statistical outlier removal, PCA oriented boxes. An oriented box fitted to visible samples need not contain the hidden object.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="icp"></a>

## icp: ICP registration: point-to-point and point-to-plane objectives

Open3D maintainers; references Besl and McKay, Chen and Medioni (1992 foundations / maintained tutorial). Official implementation tutorial with primary research references. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://open3d.org/html/tutorial/t_pipelines/t_icp_registration.html).

**Read for:** Alternating nearest-neighbor correspondences and rigid updates; distinguish point-to-plane residuals from Euclidean correspondence RMSE. Follow the tutorial references for the original reviewed papers.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="besl-mckay"></a>

## besl-mckay: A Method for Registration of 3-D Shapes

Paul J. Besl, Neil D. McKay (1992). IEEE Transactions on Pattern Analysis and Machine Intelligence paper. **Peer-reviewed paper:** yes.

[Primary source](https://ieeexplore.ieee.org/abstract/document/121791).

**Read for:** Classical iterative nearest-shape registration. Background for the ICP family; Argus uses point-to-plane equations rather than reproducing this entire method.

**Verification:** Indexed IEEE publisher record and academic-hosted paper text checked; direct publisher fetch returned 418. Accessible paper copy: https://graphics.stanford.edu/courses/cs348a-21-winter/Handouts/Besl92.pdf. No algorithm reproduction performed. Checked 2026-11-30.

<a id="chen-medioni"></a>

## chen-medioni: Object Modelling by Registration of Multiple Range Images

Yang Chen, Gerard Medioni (1992). Image and Vision Computing 10(3), 145-155 journal paper. **Peer-reviewed paper:** yes.

[Primary source](https://www.sciencedirect.com/science/article/pii/026288569290066C).

**Read for:** Range-view registration and surface/normal-distance formulation. Compare the mathematical residual with the custom Argus body-origin and truncated-solve implementation.

**Verification:** Indexed publisher abstract/metadata and the official Open3D point-to-plane reference checked. Direct full-page fetch returned 403; no full-text implementation reproduction claimed. Checked 2026-11-30.

<a id="icp-variants"></a>

## icp-variants: Efficient Variants of the ICP Algorithm

Szymon Rusinkiewicz, Marc Levoy (2001). 3DIM conference paper, author project. **Peer-reviewed paper:** yes.

[Primary source](https://www.graphics.stanford.edu/papers/fasticp/).

**Read for:** Sampling, matching and minimization choices, and the need for a good initial estimate. Argus does not implement the paper normal-space sampling method.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="degeneracy"></a>

## degeneracy: On Degeneracy of Optimization-Based State Estimation Problems

Ji Zhang, Michael Kaess, Sanjiv Singh (2016). ICRA conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://frc.ri.cmu.edu/~zhangji/publications/ICRA_2016.pdf).

**Read for:** Abstract and geometric constraint/degenerate-direction analysis. Argus uses truncated least squares; this is a retrospective relationship, not a verified reproduction of the paper.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="octomap"></a>

## octomap: OctoMap: An Efficient Probabilistic 3D Mapping Framework Based on Octrees

Armin Hornung, Kai M. Wurm, Maren Bennewitz, Cyrill Stachniss, Wolfram Burgard (2013). Autonomous Robots journal paper and official project. **Peer-reviewed paper:** yes.

[Primary source](https://octomap.github.io/).

**Read for:** Probabilistic occupancy, ray updates, octrees, and free/unknown/occupied distinctions. Read as a comparison: Argus does not implement this algorithm.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="occupancy"></a>

## occupancy: Using Occupancy Grids for Mobile Robot Perception and Navigation

Alberto Elfes (1989). IEEE Computer article. **Peer-reviewed paper:** yes.

[Primary source](https://www.sci.brooklyn.cuny.edu/~parsons/courses/3415-fall-2011/papers/elfes.pdf).

**Read for:** Probabilistic sensor models and occupancy updating; contrasts with Argus categorical floor/trajectory stamping.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="frontier"></a>

## frontier: A Frontier-Based Approach for Autonomous Exploration

Brian Yamauchi (1997). CIRA conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://www.cs.cmu.edu/~motionplanning/papers/sbp_papers/integrated1/yamauchi_frontiers.pdf).

**Read for:** Definition and detection of boundaries between known open and unexplored space. The sonar model and complete experimental algorithm are not implemented in Argus.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="astar"></a>

## astar: A Formal Basis for the Heuristic Determination of Minimum Cost Paths

Peter E. Hart, Nils J. Nilsson, Bertram Raphael (1968). IEEE Transactions on Systems Science and Cybernetics paper. **Peer-reviewed paper:** yes.

[Primary source](https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/astar.pdf).

**Read for:** Evaluation f=g+h and assumptions on heuristic and graph costs. Graph optimality is separate from smoothed-path optimality and dynamic executability.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="planning"></a>

## planning: Planning Algorithms

Steven M. LaValle (2006). Cambridge University Press textbook, author-hosted. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://lavalle.pl/planning/).

**Read for:** Chapters 2-4: discrete search, rigid transformations, configuration-space obstacles; chapter 13 for dynamics. Read to understand why inflation and feasible motion are different checks.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="edt"></a>

## edt: Euclidean distance transform

SciPy maintainers (maintained). Official implementation documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.distance_transform_edt.html).

**Read for:** Meaning and units of distance to occupied cells. This does not certify the correctness of Argus obstacle-label propagation.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="gvg"></a>

## gvg: Sensor Based Planning, Part II: Incremental Construction of the Generalized Voronoi Graph

Howie Choset, J. Burdick (1995). ICRA conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://publications.ri.cmu.edu/sensor-based-planning-part-ii-incremental-construction-of-the-generalized-voronoi-graph).

**Read for:** Maximum-clearance roadmap motivation; comparison only, not the specific raster gradient Argus computes.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="coverage-control"></a>

## coverage-control: Coverage Control for Mobile Sensing Networks

Jorge Cortes, Sonia Martinez, Timur Karatas, Francesco Bullo (2004). IEEE Transactions on Robotics and Automation paper; author preprint. **Peer-reviewed paper:** yes.

[Primary source](https://arxiv.org/abs/math/0212212).

**Read for:** Voronoi regions in coverage optimization; compare assumptions and objective with Argus two-robot distance-ranking bias. Argus does not run the paper convergence controller.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="pursuit"></a>

## pursuit: Implementation of the Pure Pursuit Path Tracking Algorithm

R. Craig Coulter (1992). CMU-RI-TR-92-01 technical report. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://publications.ri.cmu.edu/storage/publications/pub_files/pub3/coulter_r_craig_1992_1/coulter_r_craig_1992_1.pdf).

**Read for:** Lookahead geometry and curvature law. Argus borrows lookahead selection but uses proportional heading control rather than the classic curvature law.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="dwa"></a>

## dwa: The Dynamic Window Approach to Collision Avoidance

Dieter Fox, Wolfram Burgard, Sebastian Thrun (1997). IEEE Robotics and Automation Magazine paper. **Peer-reviewed paper:** yes.

[Primary source](https://publications.ri.cmu.edu/the-dynamic-window-approach-to-collision-avoidance).

**Read for:** Admissible velocities and ability to stop before collision. Background comparison for the guard; Argus does not implement DWA velocity-space optimization.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="raibert"></a>

## raibert: Legged Robots That Balance

Marc H. Raibert (1986). MIT Press research monograph. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://mitpress.mit.edu/9780262181174/legged-robots-that-balance/).

**Read for:** Balance, speed, and attitude-control decomposition. Historical influence only: Argus joint-waveform trot lacks the complete feedback controller.

**Verification:** Indexed MIT Press book identity/description checked, alongside self-described influence in Argus gait code. Full monograph was not obtained or algorithmically reproduced. Checked 2026-11-30.

<a id="intervals"></a>

## intervals: Introduction to Interval Analysis

Ramon E. Moore, R. Baker Kearfott, Michael J. Cloud (2009). SIAM textbook. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://doi.org/10.1137/1.9780898717716).

**Read for:** Inclusion functions, outward rounding, dependency overestimation, interval equation solving, and conditional guarantees. This does not review Argus arithmetic kernels.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="sivia"></a>

## sivia: Set Inversion via Interval Analysis for Nonlinear Bounded-Error Estimation

Luc Jaulin, Eric Walter (1993). Automatica 29(4), 1053-1064 journal paper. **Peer-reviewed paper:** yes.

[Primary source](https://www.sciencedirect.com/science/article/abs/pii/0005109893901064).

**Read for:** Parameter sets consistent with prior error bounds; inner and outer box unions. Argus uses outer exclusion and retains unfinished boxes, not a complete implementation of every SIVIA result.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="convex"></a>

## convex: Convex Optimization

Stephen Boyd, Lieven Vandenberghe (2004). Cambridge University Press textbook, author-hosted. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://web.stanford.edu/~boyd/cvxbook/).

**Read for:** Convex sets and support functions; dual norms explain worst-case disk support sums. Argus directional cover and cubic refinements are project derivations.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="floating"></a>

## floating: What Every Computer Scientist Should Know About Floating-Point Arithmetic

David Goldberg (1991). ACM Computing Surveys article. **Peer-reviewed paper:** yes.

[Primary source](https://doi.org/10.1145/103162.103163).

**Read for:** Rounding, underflow, and accumulated arithmetic error. Background for conditional host-operation budgets.

**Verification:** Title and article text checked in academic-hosted reprint https://wiki.math.ntnu.no/_media/tma4280/2017v/1991_goldberg_floatingpoint.pdf; publisher DOI access returned 403. No claim that a host budget bounds GPU rendering. Checked 2026-11-30.

<a id="gl"></a>

## gl: The OpenGL Graphics System: Version 4.6 Core Profile

Khronos Group; Mark Segal, Kurt Akeley; editor Jon Leech (2022 revision). Technical specification. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://registry.khronos.org/OpenGL/specs/gl/glspec46.core.pdf).

**Read for:** Rasterization, multisampling, depth buffers, framebuffer blits/resolve, pixel readback. Specification facts and queried state do not provide a metric geometry error certificate.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="aruco"></a>

## aruco: Automatic Generation and Detection of Highly Reliable Fiducial Markers under Occlusion

S. Garrido-Jurado, R. Munoz-Salinas, F. J. Madrid-Cuevas, M. J. Marin-Jimenez (2014). Pattern Recognition journal paper. **Peer-reviewed paper:** yes.

[Primary source](https://www.sciencedirect.com/science/article/pii/S0031320314000235).

**Read for:** Marker dictionary, decoding and corners. Identity/corner accuracy on the actual rendered images must still be measured and bounded.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="sqpnp"></a>

## sqpnp: A Consistently Fast and Globally Optimal Solution to the Perspective-n-Point Problem

George Terzakis, Manolis Lourakis (2020). ECCV conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://www.ecva.net/papers/eccv_2020/papers_ECCV/html/1969_ECCV_2020_paper.php).

**Read for:** Nominal calibrated-camera PnP objective. A global optimum of a nominal fit is not an enclosure of the true pose with uncertain inputs.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="orbslam3"></a>

## orbslam3: ORB-SLAM3: An Accurate Open-Source Library for Visual, Visual-Inertial, and Multi-Map SLAM

Carlos Campos, Richard Elvira, Juan J. Gomez Rodriguez, Jose M. M. Montiel, Juan D. Tardos (2021). IEEE Transactions on Robotics paper; author preprint. **Peer-reviewed paper:** yes.

[Primary source](https://arxiv.org/abs/2007.11898).

**Read for:** Feature tracking, bundle adjustment, place recognition and multi-map handling. Argus wrapper exposes only a subset; paper results do not establish wrapper correctness.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="openvins"></a>

## openvins: OpenVINS: A Research Platform for Visual-Inertial Estimation

Patrick Geneva, Kevin Eckenhoff, Woosik Lee, Yulin Yang, Guoquan Huang (2020). ICRA paper linked from official documentation. **Peer-reviewed paper:** yes.

[Primary source](https://docs.openvins.com/).

**Read for:** MSCKF/EKF state, feature tracks, IMU, calibration, and first-estimate Jacobians. Read the linked publication and derivations; actual harness build/run evidence is separate.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="dso"></a>

## dso: Direct Sparse Odometry

Jakob Engel, Vladlen Koltun, Daniel Cremers (2018 journal / 2016 preprint). IEEE Transactions on Pattern Analysis and Machine Intelligence paper. **Peer-reviewed paper:** yes.

[Primary source](https://arxiv.org/abs/1607.02565).

**Read for:** Photometric residuals, inverse depth, marginalization, photometric calibration and monocular scale. Argus svopro label actually invokes a DSO harness.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="open3d-pgo"></a>

## open3d-pgo: Multiway Registration

Open3D maintainers; references Sungjoon Choi, Qian-Yi Zhou, Vladlen Koltun (0.19 documentation / 2015 research). Official pose-graph implementation tutorial. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://www.open3d.org/docs/release/tutorial/pipelines/multiway_registration.html).

**Read for:** Pose-graph nodes, certain/uncertain edges, information matrices and global optimization. Trace the implementation through Choi et al. below.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="choi"></a>

## choi: Robust Reconstruction of Indoor Scenes

Sungjoon Choi, Qian-Yi Zhou, Vladlen Koltun (2015). CVPR conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://openaccess.thecvf.com/content_cvpr_2015/html/Choi_Robust_Reconstruction_of_2015_CVPR_paper.html).

**Read for:** Robust global scene registration; background for Open3D optimizer, not evidence that spawn-fallback edges are measured loop closures.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="isam2"></a>

## isam2: iSAM2: Incremental Smoothing and Mapping with Fluid Relinearization and Incremental Variable Reordering

Michael Kaess et al. (2011). ICRA conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://www.cs.cmu.edu/~kaess/pub/Kaess11icra.html).

**Read for:** Incremental factor-graph optimization and relinearization. Argus supplies its own factors, noise settings and spawn/identity fallbacks.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="yolo11"></a>

## yolo11: Ultralytics YOLO11

Ultralytics; Glenn Jocher, Jing Qiu (2024 / maintained). Official software documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.ultralytics.com/models/yolo11).

**Read for:** Inference architecture/use and pretrained model identity. The documentation explicitly says there is no formal YOLO11 research paper; cite software rather than inventing one.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="rtdetrv2"></a>

## rtdetrv2: RT-DETRv2: Improved Baseline with Bag-of-Freebies for Real-Time Detection Transformer

Wenyu Lv, Yian Zhao, Qinyao Chang, Kui Huang, Guanzhong Wang, Yi Liu (2024). arXiv technical report; no peer-reviewed venue verified here. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://arxiv.org/abs/2407.17140).

**Read for:** Detector improvements and deployment changes. Match the actual r18vd checkpoint and ONNX preprocessing rather than relying on the S display label.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="boxer"></a>

## boxer: Boxer: Robust Lifting of Open-World 2D Bounding Boxes to 3D

Daniel DeTone, Tianwei Shen, Fan Zhang, Lingni Ma, Julian Straub, Richard Newcombe, Jakob Engel (2026). ECCV 2026 acceptance stated by author project; arXiv 2604.05212. **Peer-reviewed paper:** yes.

[Primary source](https://facebookresearch.github.io/boxer/).

**Read for:** OWLv2 proposals, BoxerNet RGB/camera/depth lifting, and optional fusion. This is facebookresearch/boxer, NOT the unrelated CVPR 2022 BoxeR box-attention paper.

**Verification:** Author project explicitly states ECCV 2026 acceptance and links https://arxiv.org/abs/2604.05212; conference proceedings version was not separately inspected. Checked 2026-11-30.

<a id="owlv2"></a>

## owlv2: Scaling Open-Vocabulary Object Detection

Matthias Minderer, Alexey Gritsenko, Neil Houlsby (2023 / revised 2024). Author arXiv paper; venue status not independently checked here. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://arxiv.org/abs/2306.09683).

**Read for:** OWLv2 text-prompt proposals used upstream by Boxer. Argus restricts its worker prompt/class list and does not retrain OWLv2.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="dinov3"></a>

## dinov3: DINOv3

Oriane Simeoni et al. (2025). Author technical report; publication status not established by this audit. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://arxiv.org/abs/2508.10104).

**Read for:** Self-supervised visual features used inside the upstream Boxer model; no DINO training implementation exists in Argus.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="bytetrack"></a>

## bytetrack: ByteTrack: Multi-Object Tracking by Associating Every Detection Box

Yifu Zhang et al. (2022). ECCV conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://www.ecva.net/papers/eccv_2022/papers_ECCV/papers/136820001.pdf).

**Read for:** Two-stage high/low confidence association and motion model. Read as a contrast: Argus class-gated 3D last-center assignment is not the complete published ByteTrack algorithm.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="assignment"></a>

## assignment: Linear Sum Assignment

SciPy maintainers (maintained). Official implementation documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html).

**Read for:** Rectangular assignment and modified Jonker-Volgenant implementation. Argus comments say Hungarian, but the exact library solver and post-assignment gate matter.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="dbscan"></a>

## dbscan: A Density-Based Algorithm for Discovering Clusters in Large Spatial Databases with Noise

Martin Ester, Hans-Peter Kriegel, Jorg Sander, Xiaowei Xu (1996). KDD conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://cdn.aaai.org/KDD/1996/KDD96-037.pdf).

**Read for:** Density neighborhoods, core points and noise. Selecting the largest cluster inside a detection box is an Argus object-selection heuristic.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="poisson"></a>

## poisson: Screened Poisson Surface Reconstruction

Michael Kazhdan, Hugues Hoppe (2013). ACM Transactions on Graphics paper; author project. **Peer-reviewed paper:** yes.

[Primary source](https://hhoppe.com/proj/screenedpoisson/).

**Read for:** Surface fitting from oriented samples. Reconstructed surfaces can extrapolate into unobserved space and are display products, not navigation evidence.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="open3d-mesh"></a>

## open3d-mesh: Surface Reconstruction

Open3D maintainers (0.19 documentation). Official implementation tutorial. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://www.open3d.org/docs/release/tutorial/geometry/surface_reconstruction.html).

**Read for:** Poisson API, normals, density trimming and their limitations.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="tum-metrics"></a>

## tum-metrics: A Benchmark for the Evaluation of RGB-D SLAM Systems

Jurgen Sturm, Nikolas Engelhard, Felix Endres, Wolfram Burgard, Daniel Cremers (2012). IROS conference paper. **Peer-reviewed paper:** yes.

[Primary source](https://cvai.cit.tum.de/_media/spezial/bib/sturm12iros.pdf).

**Read for:** Absolute/relative trajectory errors, timestamps and alignment conventions. Argus does not automatically apply the benchmark alignment procedure.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="evo"></a>

## evo: evo: Python Package for Evaluation of Odometry and SLAM

Michael Grupp and contributors (maintained). Official software repository. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://github.com/MichaelGrupp/evo).

**Read for:** APE/RPE implementation, pose relation, alignment and synchronization options.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="moondream"></a>

## moondream: moondream2

Moondream / vikhyatk maintainers (model revision 2025-01-09 in Argus). Model card and software interface. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://huggingface.co/vikhyatk/moondream2).

**Read for:** Optional image-to-text model capabilities. Model-generated descriptions are not geometry or calibrated confidence.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="gymnasium"></a>

## gymnasium: Gymnasium Basic Usage

Farama Foundation (maintained). Official environment-interface documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://gymnasium.farama.org/introduction/basic_usage/).

**Read for:** Reset/step, seeded experiments, observation/action spaces and termination/truncation. Following an API is not reproducing a locomotion paper.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="menagerie"></a>

## menagerie: Unitree Go2 MuJoCo Menagerie Model

Google DeepMind and model contributors (maintained model). Official model repository. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://github.com/google-deepmind/mujoco_menagerie/tree/main/unitree_go2).

**Read for:** Joint layout, keyframes, collision geometry and actuator conventions; compare with vendored model and Argus patches.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="dimos"></a>

## dimos: DimOS

dimensionalOS contributors (historical influence / maintained project). Upstream software repository. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://github.com/dimensionalOS/dimos).

**Read for:** Original scene/camera conventions and self-described adaptations in Argus. Exact originating commits for the costmap and smoothing code were not recovered.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="tls"></a>

## tls: An Analysis of the Total Least Squares Problem

Gene H. Golub, Charles F. van Loan (1980). SIAM Journal on Numerical Analysis 17(6), 883-893 paper. **Peer-reviewed paper:** yes.

[Primary source](https://epubs.siam.org/doi/10.1137/0717073).

**Read for:** SVD and orthogonal-error fitting. The standard fitting primitive does not validate Argus image-profile measurement assumptions.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="slsqp"></a>

## slsqp: minimize(method=SLSQP)

SciPy maintainers; algorithm reference Dieter Kraft (maintained / 1988 algorithm report). Official implementation documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html).

**Read for:** Sequential least-squares programming, equality constraints and numerical termination tolerances. Argus uses this to propose weights, not to certify them.

**Verification:** Primary publication/author or maintainer page inspected for identity and the relevant technique; no paper-reproduction experiment performed. Checked 2026-11-30.

<a id="gl-compat"></a>

## gl-compat: The OpenGL Graphics System: Version 4.6 Compatibility Profile

Khronos Group; Mark Segal, Kurt Akeley; editor Jon Leech (2022 revision). Technical specification. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://registry.khronos.org/OpenGL/specs/gl/glspec46.compatibility.pdf).

**Read for:** Specific sections 2.3.4.1,14.3.1,14.6.1,18.2 and 18.3.1 reviewed against the classic renderer. Disabled multisample coverage does not force identical sample depths. Format/resolve rules are not a complete selected-surface metric envelope.

**Verification:** Full unmodified 1027-page PDF archived/digested; targeted normative sections read. Traceability review, not independent proof of the driver or sensor accuracy. Checked 2026-11-30.

<a id="mujoco-geometry"></a>

## mujoco-geometry: MuJoCo 3.6 geometry visibility, contact filtering and representation

MuJoCo maintainers (3.6.0 documentation). Official software documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://mujoco.readthedocs.io/en/3.6.0/XMLreference.html#body-geom).

**Read for:** Geom groups select visualization independently of runtime automatic contact masks; explicit contact pairs have separate rules. A rendered surface is not automatically the collision surface used by motion validation. Mesh compiler centering/principal-axis offsets are composed into mesh geom transforms; compiled mesh vertices must not receive those offsets twice.

**Verification:** Versioned primary reference inspected with a static configured-model inventory. No new collision/live experiment or surface-transfer bound established. Checked 2026-11-30.

<a id="intel-driver-8991"></a>

## intel-driver-8991: Intel Graphics driver 32.0.101.8991 WHQL release notes

Intel Corporation (2026-08-25). Official implementation release notes. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://downloadmirror.intel.com/927121/ReleaseNotes_101.8991_WHQL.pdf).

**Read for:** All six release-note pages inspected for the observed driver version. Release/version information is not an end-to-end selected-surface or numeric error envelope.

**Verification:** Unmodified release-note PDF archived with SHA256; targeted bounded review, not an exhaustive search of all vendor implementation guarantees. Checked 2026-11-30.

<a id="trimesh-proximity"></a>

## trimesh-proximity: Trimesh closest-point proximity API

Trimesh maintainers (5.2.0 implementation / maintained documentation). Official software API documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://trimesh.org/trimesh.proximity.html).

**Read for:** closest_point_naive compares query points with every triangle. Used as an independent implementation check of the new triangle oracle, not by the source scorer or navigation. E24 default dimensionful tolerance disagrees on small triangles; a separate archived-data verifier restores a process-local zero-tolerance setting and exact-rational probes to diagnose that discrepancy, preserving original failures.

**Verification:** Primary API and installed 5.2.0 source inspected; full archived fixture points crosschecked with implementation/source digest. This is not mathematical peer review or a sensor guarantee. Checked 2026-11-30.

<a id="open3d-raycasting"></a>

## open3d-raycasting: Open3D 0.19 CPU RaycastingScene closest-point queries

Open3D maintainers (0.19.0). Official software API and tagged implementation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://www.open3d.org/docs/release/python_api/open3d.t.geometry.RaycastingScene.html).

**Read for:** Float32 vertices/query coordinates and UInt32 candidate primitive IDs. CPU implementation uses Embree point queries. E24 re-evaluates distances on original-double triangles; accelerated output is not exact geometry or a first-visibility certificate.

**Verification:** Installed 0.19 docstring and tagged v0.19.0 RaycastingScene.cpp inspected; source SHA256 c6e08de81776f093c1beabf09db07edbc46f0083e55d8cd3c22d347de3350aed archived. API web fetch timed out; official search excerpt and tagged source available. No binary/source equivalence or numerical guarantee claimed. Checked 2026-11-30.

<a id="python-zlib"></a>

## python-zlib: Python 3.12 zlib compression and bounded decompression API

Python Software Foundation and Python maintainers (Python 3.12 maintained documentation). Official software API documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.python.org/3.12/library/zlib.html).

**Read for:** Level1 compression; default zlib headers; Decompress.decompress max_length bounds output; eof, unused_data and unconsumed_tail distinguish truncated, trailing and over-expanding streams. flush(length) and decompress(bufsize) do not bound total output. ZLIB_VERSION and ZLIB_RUNTIME_VERSION identify build/runtime.

**Verification:** Primary maintainer documentation read before E31 implementation. Does not certify source accuracy, authentication, universal storage savings or map semantics. Checked 2026-12-02.

<a id="mujoco-renderer-360"></a>

## mujoco-renderer-360: MuJoCo 3.6.0 classic Python Renderer and render_gl3 implementation

Google DeepMind / MuJoCo maintainers (3.6.0 tagged source). Official tagged software source and documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://github.com/google-deepmind/mujoco/blob/3.6.0/python/mujoco/rendering/classic/renderer.py).

**Read for:** Default MjvOption/mjvScene construction, depth segment flags, float32 metric inverse conversion and vertical flip. Tagged engine_vis_visualize.c sets category, group, material and effective alpha before releasing entries to the render list. Tagged render_gl3.c disables multisample rasterization for the segment draw branch; the render_gl2.c framebuffer resolve path is a separate step. These source stages do not prove continuous-volume coverage or physical free space.

**Verification:** Official tagged source and installed 3.6.0 Python implementation inspected; E33 retains its source hashes. The geometry-participation diagnostic compares actual submitted IDs and separate segmentation outputs. Version/source identity does not prove native binary/GPU arithmetic, all first hits or collision coverage. Checked 2026-12-05.

<a id="mujoco-ray-360"></a>

## mujoco-ray-360: MuJoCo 3.6.0 CPU ray intersections and visibility filtering

Google DeepMind / MuJoCo maintainers (3.6.0 tagged source). Official tagged software source and API documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://raw.githubusercontent.com/google-deepmind/mujoco/3.6.0/src/engine/engine_ray.c).

**Read for:** Scalar and batched nominal surface queries, single-origin acceleration, and group, body, static and fully transparent exclusions. This is a distinct query from classical graphics raster, clipping, depth test and resolve.

**Verification:** Tagged source, versioned API and installed Python signatures inspected. Scalar and batched comparisons serve as diagnostic consistency checks. Checked 2026-12-04.

<a id="scipy-kdtree-query"></a>

## scipy-kdtree-query: SciPy cKDTree query API

SciPy maintainers (1.17 API / installed1.17.1). Official software API documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.spatial.cKDTree.query.html).

**Read for:** Query returns distances and vertex indices; missing neighbours use self.n. E35 uses selected in-range indices only, not returned distances or nearest accuracy, and recomputes exact nominal geometry distances.

**Verification:** Official versioned API and installed1.17.1 docstring inspected. Acceleration is a witness selector, not a geometry/source bound or native correctness certificate. Checked 2026-12-03.

<a id="mujoco-warp-360"></a>

## mujoco-warp-360: MuJoCo Warp 3.6.0 implementation and API

Google DeepMind and NVIDIA (2026). upstream implementation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://github.com/google-deepmind/mujoco_warp/tree/v3.6.0).

**Read for:** Pinned source for CUDA physics, BVH ray casting, axial-depth output and packed colour.

**Verification:** Official v3.6.0 sources, versioned API and installed render, buffer, broadphase and data-transfer implementation reviewed. This does not validate the native kernels or certify output equivalence. Checked 2026-12-04.

<a id="warp-hash-grid-112"></a>

## warp-hash-grid-112: Warp 1.12 hash-grid neighbour query

NVIDIA Warp maintainers (1.12 tagged release). Official pinned software documentation and implementation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://nvidia.github.io/warp/v1.12/language_reference/builtins.html).

**Read for:** Hash-grid query iteration and precision overloads, checked against the installed 1.12.0 HashGrid construction and query registration.

**Verification:** The source specifies candidate enumeration. Argus still performs the strict distance test and independently compares captured replay results. Checked 2026-12-05.

<a id="ultralytics-predict"></a>

## ultralytics-predict: Ultralytics prediction settings

Library or dataset maintainers (maintained). Official documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.ultralytics.com/modes/predict/).

**Read for:** Device, precision, inference image sizing, confidence and NMS options.

**Verification:** Primary maintainer documentation inspected for the benchmark settings and data identity. Checked 2026-12-30.

<a id="pytorch-cuda-releases"></a>

## pytorch-cuda-releases: PyTorch previous versions and CUDA wheels

Library or dataset maintainers (maintained). Official documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://pytorch.org/get-started/previous-versions/).

**Read for:** Pinned torch 2.10.0 and torchvision 0.25.0 CUDA 12.8 wheel channel.

**Verification:** Primary maintainer documentation inspected for the benchmark settings and data identity. Checked 2026-12-30.

<a id="ultralytics-coco8"></a>

## ultralytics-coco8: Ultralytics COCO8 dataset

Library or dataset maintainers (maintained). Official documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.ultralytics.com/datasets/detect/coco8/).

**Read for:** Eight-image COCO-derived labeled sample and training/validation split.

**Verification:** Primary maintainer documentation inspected for the benchmark settings and data identity. Checked 2026-12-30.

<a id="warp-runtime-112"></a>

## warp-runtime-112: Warp 1.12 runtime and device arrays

NVIDIA Warp maintainers (1.12 documentation). Official versioned software documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://nvidia.github.io/warp/v1.12/user_guide/runtime.html).

**Read for:** Typed kernel arguments, indexed array access, device allocations, GPU kernel launch and host copies; installed 1.12.0 used for verification.

**Verification:** Primary 1.12-series runtime documentation inspected; actual 1.12.0 GPU tests check the specific kernel and buffer layout. Checked 2026-12-31.

<a id="ffmpeg-h264"></a>

## ffmpeg-h264: FFmpeg H.264 encoder documentation

FFmpeg developers (maintained documentation). Official implementation documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://ffmpeg.org/ffmpeg-codecs.html).

**Read for:** H.264 encoder options, libx264 constant rate factor and explicit encoder selection; installed FFmpeg 7.1 capability output retained.

**Verification:** Primary maintainer documentation inspected; actual pinned FFmpeg binary capability and a real NVENC encode probed. Checked 2026-12-31.

<a id="nvidia-nvenc-ffmpeg"></a>

## nvidia-nvenc-ffmpeg: Using FFmpeg with NVIDIA GPU Hardware Acceleration

NVIDIA (maintained documentation). Official implementation documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://docs.nvidia.com/video-technologies/video-codec-sdk/13.1/ffmpeg-with-nvidia-gpu/index.html).

**Read for:** NVENC explicit hardware selection, quality-target VBR, preset and tuning, and driver/SDK compatibility.

**Verification:** Primary maintainer documentation inspected; actual pinned FFmpeg binary capability and a real NVENC encode probed. Checked 2026-12-31.

<a id="mujoco-warp-performance-360"></a>

## mujoco-warp-performance-360: MuJoCo Warp 3.6.0 performance, graph capture and allocation guidance

Google DeepMind and NVIDIA MuJoCo Warp maintainers (3.6.0 versioned documentation). Official implementation documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://mujoco.readthedocs.io/en/3.6.0/mjwarp/).

**Read for:** CUDA graph capture, host transfer overhead, data allocation and contact/constraint capacities. The resident replay compares actual output at the pinned version.

**Verification:** Primary versioned documentation and installed 3.6.0 benchmark, forward, collision, solver and allocation implementations inspected. Checked 2027-01-01.

<a id="mujoco-contact-fields-360"></a>

## mujoco-contact-fields-360: MuJoCo 3.6.0 mjContact data layout

Google DeepMind MuJoCo maintainers (3.6.0 API). Official versioned API documentation. **Peer-reviewed paper:** not established / not applicable.

[Primary source](https://mujoco.readthedocs.io/en/3.6.0/APIreference/APItypes.html#mjcontact).

**Read for:** Current geom array and separately stored deprecated geom1 and geom2 fields in the contact struct.

**Verification:** Versioned API and installed mjdata.h inspected along with MuJoCo Warp 3.6.0 get_data_into; direct device and canonical versus deprecated host fields compared across the same frozen 600-step replay. Checked 2027-01-01.
