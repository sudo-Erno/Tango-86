Research and initial design guide for a humanoid thesis robot. Researched on 8 November 2026.

Project update, 13 November 2026: you have printed your own V3 cycloidal reducer in PLA, with a declared 20:1 reduction and a provisional NEMA 17 motor. The target is taller than Asimov, with light payloads; exact dimensions and payload remain open. The current actuator testing and arm design guidance is in [Guía de V3 y diseño del brazo](guia-v3-pruebas-y-diseno-brazo.md).

Your target is a robot that demonstrates **walking and balance, arm manipulation, and human interaction**. You have access to 3D printing, machining, and some electronics. Budget, deadline, target size, and prior control/software experience remain unspecified.

My recommendation is to use **Asimov 1 as a reference architecture**, then validate its subsystems separately before combining them. Access to fabrication makes this a plausible project, but motor cost, assembly time, and control integration will determine whether a complete Asimov reproduction fits your thesis. The design and development sequence below are my engineering recommendations; published Asimov facts are linked to their sources.

Asimov is Menlo Research's open-source humanoid project. Two public generations are useful:

| Project | What it provides | How to use it for this thesis |
| --- | --- | --- |
| [Asimov v0](https://github.com/menloresearch/asimov-v0) | A bipedal leg platform with 12 actuated degrees of freedom, mechanical files, a simulation model, and an Encos motor list | Study the leg mechanism and development history |
| [Asimov 1](https://github.com/menloresearch/asimov-1) | A complete humanoid reference with mechanical CAD, electrical CAD, and simulation assets | Use as the primary whole-body reference |

The current full robot is approximately **1.2 m tall, 35 kg, and has 25 powered joints**. Its head includes a monocular camera, microphones, and a speaker; its body includes an inertial measurement unit. [Official overview](https://docs.menlo.ai/asimov/1/overview).

At the research date, the official repository advertises a **US$20,000 unassembled kit**. Treat this as an advertised base price, not your total project budget: obtain a current quote and account for freight, import costs, tooling, spare parts, and your chosen additions. Older search results still show a US$15,000 target. [Current repository](https://github.com/menloresearch/asimov-1).

The developers reported that an earlier legs subsystem cost just over US$10,000, with roughly US$8,500 in actuators and joint parts. Those historical figures are useful evidence that actuation dominates cost, but they are not a current quotation for your build. [Developer account of the leg design](https://news.asimov.inc/p/how-we-built-humanoid-legs-from-the).

There are documentation differences to resolve before ordering. The mechanical tour explicitly flags older descriptions and images, including toe mechanisms; it states that the current robot uses fixed flat feet. The software tour still labels the Python SDK as forthcoming, while a public SDK repository is available. For reproducibility, record the exact hardware revision, repository commits, firmware images, and policy version you select. [Mechanical documentation](https://docs.menlo.ai/asimov/1/overview/system-tour/mechanical), [software documentation](https://docs.menlo.ai/asimov/1/overview/system-tour/software), [public SDK](https://github.com/menloresearch/menlo-sdk).

A degree of freedom, or DOF, is an independent motion coordinate. For this robot, pitch describes forward/backward rotation, roll describes side-to-side tilt, and yaw describes turning. The powered joint arrangement is:

| Body region | Motion axes | Powered joints |
| --- | --- | ---: |
| Each leg | Hip pitch, hip roll, hip yaw, knee pitch, ankle pitch, ankle roll | 6 |
| Each arm | Shoulder pitch, shoulder roll, shoulder yaw, elbow, wrist yaw | 5 |
| Waist | Yaw | 1 |
| Neck | Yaw and pitch | 2 |
| Whole robot | Two legs, two arms, waist, neck | 25 |

This layout comes from the [mechanical documentation](https://docs.menlo.ai/asimov/1/overview/system-tour/mechanical). Gripper or finger actuation would be additional to these 25 joints. A five-DOF arm also cannot generally specify every component of an arbitrary six-dimensional hand pose, so choose manipulation tasks with compatible position and orientation requirements.

The ankle deserves particular attention. Asimov uses two motors and parallel linkages to produce ankle pitch and roll. Motor A and motor B therefore do not correspond independently to those two joint angles. Software must translate between motor coordinates and ankle coordinates, with consistent force/torque mapping as well. Verify the mechanism geometry and calibration against the chosen revision before moving a physical leg. [Parallel ankle explanation](https://docs.menlo.ai/asimov/1/overview/system-tour/mechanical).

For fabrication, begin with the load path: foot contact forces travel through the ankle, shin, knee, thigh, and pelvis into the torso. Joint bearings, brackets, fasteners, and housings must carry those loads while keeping the axes aligned. Covers have a different structural role from knee brackets or motor mounts.

Asimov's published materials include **7075 aluminum and MJF PA12 nylon**. The developers describe simplifying critical knee parts into machined plates to reduce fabrication complexity. Your machining access is valuable here. If your printer uses filament extrusion, printing the same shape in PLA or PETG does not establish equivalent strength, stiffness, fatigue life, or dimensional accuracy. Treat a material/process substitution as a design change requiring analysis and load testing. [Published materials](https://github.com/menloresearch/asimov-1), [manufacturing rationale](https://news.asimov.inc/p/how-we-built-humanoid-legs-from-the).

Before fabricating a complete limb, inspect one joint assembly in CAD. Identify its axis, useful range, bearing support, motor mounting, fasteners, cable path, and access for maintenance. Check for collisions throughout the range. For any redesigned part, document material, manufacturing orientation, tolerances, and the expected load case.

Motor selection starts with the required joint torque and speed, then adds thermal capacity, mass, backlash, feedback, and communication requirements. A useful first calculation for an arm is the gravitational torque from a payload:

`payload torque = payload mass × gravitational acceleration × horizontal distance from joint`

For example, a 2 kg payload held 0.25 m horizontally from an elbow creates approximately `2 × 9.81 × 0.25 = 4.9 N·m` of gravitational torque. This excludes forearm mass, gripper mass, acceleration, friction, and impacts. It is an illustrative calculation, not a motor specification. Leg sizing requires the contact forces and whole-body posture as well as link masses.

Select against the actuator's continuous operating envelope for sustained tasks, then verify transient demands against permitted peak torque and duration. Check the torque-speed curve and cooling conditions. A maximum torque figure alone does not show that a motor can hold a bent-knee pose or extended arm for your required time. The [Modern Robotics dynamics material](https://modernrobotics.northwestern.edu/chapters/chapter8/) is a useful foundation for calculating joint loads.

For the electrical and computing design, Asimov separates responsibilities:

| Layer | Published implementation | Design lesson |
| --- | --- | --- |
| Motion control | Radxa CM5 with carrier board | Keep actuator communication, IMU processing, and locomotion timing predictable |
| Media and networking | Raspberry Pi 5 | Run camera, audio, and network services separately from motion control |
| Motor network | CAN communication and distributed power | Plan bus assignment, actuator IDs, connectors, and cable routing before assembly |
| Power distribution | Dedicated power distribution board | Size distribution components for realistic simultaneous loads |

The two computing assemblies communicate over Ethernet. The electrical manual also notes that the mapping between the physical branches and CAN interfaces remains under confirmation; do not infer bus assignments from limb count. [Electrical architecture](https://docs.menlo.ai/asimov/1/overview/system-tour/electrical).

For your build, prepare a power budget and wiring drawing before ordering electronics. Include actuator supply requirements, computer converters, protection devices, connector ratings, and current measurement. Size for expected peak current as well as average consumption. Confirm how the power system handles regenerative energy when motors decelerate. Start motor commissioning with an appropriately protected, current-limited setup compatible with the selected actuator.

The official assembly preparation calls for assigning and verifying each actuator ID individually before assembly. Adopt that sequence and record each actuator's physical position, ID, model, direction, and calibration offset. It is much easier to correct a bench setup than an incorrectly configured motor buried inside a limb. [Assembly preparation](https://docs.menlo.ai/asimov/1/build/assembly-preparations).

The control software needs a model of the robot. Forward kinematics calculates where the feet or hands are from joint angles; inverse kinematics finds joint angles for a desired foot or hand position. Dynamics relates motion and contact forces to joint torque. Each link model needs credible mass, center of mass, and rotational inertia, not just a visual mesh.

For a stationary robot on level ground, a basic check against tipping is whether the vertical projection of its center of mass lies inside the support polygon formed by ground contacts. This does not by itself establish feasible dynamic walking: contact friction, joint limits, actuator limits, and acceleration also matter. [University of Illinois robotics text](https://motion.cs.illinois.edu/RoboticSystems/AdvancedTopicsInPlanning.html).

Asimov has an official locomotion training framework, [Cyclotron](https://github.com/menloresearch/cyclotron), built on Isaac Lab. Its published workflow covers training, evaluation, policy export, and MuJoCo viewing. The old `isaac_asimov` repository URL redirects there. Start by reproducing an existing simulation example; training a new walking policy can become a substantial thesis task on its own.

The [Menlo Python SDK](https://github.com/menloresearch/menlo-sdk) provides an application interface for Asimov 1. Its examples distinguish STAND, which holds a pose without balancing, from MOVE, where the walking policy balances. A successful position command therefore does not establish that the robot can stand freely.

For the three capabilities you requested, I propose this application structure:

```mermaid
flowchart TD
    A[Camera and microphone] --> B[Perception and speech processing]
    B --> C[Task supervisor]
    C --> D[Locomotion commands]
    C --> E[Arm and gripper commands]
    C --> F[Speech and head gestures]
    D --> G[Motion controller and actuators]
    E --> G
    H[Joint feedback and IMU] --> G
    H --> C
    I[Fault monitoring and stop controls] --> G
```

This diagram is a proposed thesis architecture, not a claim about an existing Asimov software package. The task supervisor should request bounded actions, check their completion, and stop a sequence when prerequisites fail. For example, a spoken request to pick up an object should trigger object detection, a reachability check, an allowed arm motion, and a grasp check. Language output should pass through that supervisor before it can affect motion.

For initial manipulation, use one arm, a simple gripper, a fixed table, known lightweight objects, and constrained grasp orientations. A monocular camera does not directly measure metric depth. You can begin with a calibrated camera and a known tabletop plane; add depth sensing if the research task requires more general object positioning. Test the arm on a fixed fixture before combining its motion with standing balance.

For initial interaction, use a small command vocabulary, visible operating-state feedback, speech responses, and head gestures. Measure command recognition and task completion separately. General conversation can be added after the physical actions are repeatable.

The development sequence should produce evidence at each milestone:

| Milestone | Build and demonstrate | Evidence to record |
| --- | --- | --- |
| 1. Requirements and simulation | Select a hardware revision; load its model; inspect joints, contacts, and limits | Model versions, assumed masses, collision checks, baseline simulation |
| 2. One actuator on a fixture | Read state, verify direction, command limited motion, test stopping | Position tracking, current, temperature, communication faults |
| 3. One arm and gripper | Reach and pick up a known object from a fixed base | Position error, payload, grasp success, cycle time |
| 4. One leg on a support rig | Verify hip/knee movement and coupled ankle mapping | Joint calibration, foot motion, tracking error, motor loading |
| 5. Supported biped | Commission both legs and test controlled weight transfer | Body orientation, joint currents, repeatability, fault logs |
| 6. Walking | Validate an existing controller on the matched robot before modifications | Distance, speed tracking, successful trials, interventions |
| 7. Interaction | Recognize defined requests and execute approved sequences | Recognition accuracy, response delay, task success |
| 8. Integration | Walk to a marked location, stop, perform a validated manipulation, and respond | End-to-end success rate and causes of failure |

This order can be adjusted around parts availability, but all physical modules need their own commissioning. If you reproduce Asimov, retain its documented assembly sequence within each module.

Use a support gantry for early whole-body commissioning and design the test area around the possibility of a fall. The official manual states that console stops are implemented in software and do not replace cutting power; it also warns that an E-Stop or fault can release the actuators. Support the robot before transitions that can make it limp, and establish a reachable power-disconnect procedure before the first powered whole-body test. [Official safety and handling instructions](https://docs.menlo.ai/asimov/1/operate/safety).

Your thesis should demonstrate all three capabilities while evaluating one clear research question. A candidate is: **How does carrying a lightweight object affect walking and task-completion performance on an open humanoid platform?** Begin with walking, stationary manipulation, and interaction as separate tests; attempt locomotion with a payload only after establishing controller compatibility. Compare repeated trials with and without a payload under defined conditions. Record successes, interventions, velocity error, body tilt, and actuator loading.

If the budget or deadline makes full hardware impractical, an alternative scope is physical manipulation and interaction plus simulated biped locomotion. That would need agreement with your thesis supervisor because it changes the physical deliverable. The current target remains all three on the robot.

The first concrete deliverable should be a requirements sheet with target height and mass, walking surface and distance, payload and reach, interaction commands, runtime, budget, deadline, and acceptance criteria. Then create a bill of materials for one arm and one leg before committing to the whole machine. For every item, distinguish purchased actuators/electronics, machined parts, printed parts, fasteners, tools, and spares.

The remaining inputs needed to choose between reproducing Asimov and adapting it are your **budget and currency, thesis deadline, desired robot size, printer type/materials, and experience with Python/C++ and feedback control**. With those specified, the next design step is an actuator shortlist, one-joint load calculation, and a priced prototype bill of materials.
