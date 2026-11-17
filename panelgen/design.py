"""DROPBEAR / CARAPACE Mk.9 body shell: region definitions (left side + centreline). World rest coordinates, metres.

Robot faces +X, left is +Y, up +Z.  Sagittal plane y = -0.0697.

Every link gets a faceted master surface: a handful of flat planes, each parallel to a face of the link's structure
(the 20 x 20 extrusions, the motor faces) and pushed out only until it clears the hardware it encloses, blended along
their edges.  Mechanism that works outside that envelope (tie rods, cranks, linkages) is left outside on purpose and
shows through clean apertures.  ORDER is the build priority: a region's shells are trimmed around the finished shells
of the regions before it, swept through the joint motion between them.

Plane directions are (azimuth, tilt) in degrees: azimuth 0 = front, 90 = robot left, 180 = back; tilt > 0 leans up.
"""
from .region import Region

YC = -0.0697
ORDER = ["shoulder", "plate", "torso", "pelvis", "upper_arm", "forearm", "thigh_front", "thigh_rear", "hip", "shin", "foot"]

STRAP = "LL_bearingstrap_1"
INNER = "LL_bearingstrap_inner_thigh_1"
CRANK = "LL_RMD_X10_S2_MIR4Rotor_1"
STATOR = "LL_RMD_X10_S2_MIR4__3_Stator_1"
SHANK = "LL_double_bracket_10deg_MIR_MIR_MIR_1"
FOOT = "LL_skateboard_bearing_left_2"
TIDY = dict(cut_grow=0.002, cut_close=0.010, cut_smooth=0.005)
ARM_L = [r"^LH_RMD_X8"]
ARM_R = [r"^RH_RMD_X8"]
LEG_L = [r"^PG_RMD_X10_V3Rotor", r"^LL_RMD_X10_S2_MIR4__3_Stator", r"^LL_bearingstrap", r"^LL_RMD_X10_S2_MIR4Rotor"]
LEG_R = [r"^PG_RMD_X10_V3__1", r"^RL_RMD_X10_S2_MIR4__3_Stator", r"^RL_bearingstrap", r"^RL_RMD_X10_S2_MIR4Rotor"]
PLATE_SHELLS = [r"^(CH|BK|BU)-", r"^(AB|LB)$"]
TORSO_SHELLS = PLATE_SHELLS + [r"^(FL|RL)-"]
# the two V trusses (front and rear) with their straps, ribs and the rear instruments: not part of the core sleeve
TRUSS = [r"^torso_2020_(300|350|150|100)mm", r"^torso_2020_200mm_1$", r"^torso_2020_200mm__(3|4|6)__1$",
         r"^(left|right)_front_rib", r"^(left|right)_lower_rib_side", r"^(left|right)_middle_rib", r"^rear_(left|right)_rib",
         r"^naval_strap__1", r"^naval__1", r"^back_(top|middle_strap|bottom_strap_spine)", r"^lumbar", r"^torso_6band",
         r"^killswitch", r"^battery_monitor_holder", r"^voltage_meter", r"^button_holder", r"^neck_chest_interface",
         r"^hips_front_mount", r"^front_(left|right)_shoulder", r"^rear_.*shoulder", r"^rear_left_spine_support",
         r"^head_power_supply_bracket"]
ARM_SHELLS_L = dict(motions=["shoulderL"], parts=[r"^(UA|UI|FA|FI|GA)-L"])

# the arm hanging at the side swings past the hip: leg shells stay under the hand and forearm
HAND_L = dict(motions=["shoulderL"], bodies=[r"^LH_shoulder_ex", r"^LH_6mm_bearing__4"], mode="ceiling", feasible_only=True, spacing=0.003)


def sag(beta):
    """A plane whose normal lies in the sagittal plane, beta degrees up from straight ahead (beta > 90 faces back)."""
    b = (beta + 180.0) % 360.0 - 180.0
    if abs(b) <= 90:
        return (0, b)
    return (180, 180 - b if b > 0 else -180 - b)


def regions(hw):
    R = {}

    def add(name, body, **kw):
        R[name] = Region(hw, name, body, **kw)

    # ------------------------------------------------------------------ torso
    # Plates on a slim core, not a tub.  The torso is three things: a battery / power core 28 cm wide and 19 cm deep,
    # a V truss in front of it and another behind it.  Each gets its own surface:
    #   plate  a shallow-keeled breastplate on the front truss and a back plate on the rear truss, each only as wide
    #          as the truss it sits on;
    #   torso  a tight dark sleeve round the core alone, 35 to 50 mm behind the plates, so the lower corners of the
    #          old box are gone and the V struts show between plate and core.
    # Both plates run up over the collar struts (the two diagonal extrusions that carry the shoulder yoke, front and
    # rear): each breaks back about 25 degrees onto the plane its pair of struts lies in, far enough off them to
    # clear the strut clamps too, and ends along the struts' upper edge.  The carry handle that sat on the chest
    # comes off the robot (hw.LEGACY_SKINS).  The sleeve stops at z = 1.596: shoulder motors and neck stay open.
    arm_sweeps = [dict(motions=["shoulderL"], bodies=ARM_L, feasible_only=True, spacing=0.0025),
                  dict(motions=["shoulderR"], bodies=ARM_R, feasible_only=True, spacing=0.0025),
                  dict(motions=["shoulderL", "shoulderR"], bodies=[r"^torso_RMD_X10__1_Rotor", r"^torso_RMD_X10Rotot"], spacing=0.002, fill=True),
                  dict(motions=["shoulderL"], bodies=[r"^LH_6mm_bearing", r"^LH_shoulder_ex", r"^LH_bicep", r"^LH_elbow"],
                       mode="ceiling", feasible_only=True, spacing=0.003),
                  dict(motions=["shoulderR"], bodies=[r"^RH_6mm_bearing", r"^RH_shoulder_ex", r"^RH_bicep", r"^RH_elbow"],
                       mode="ceiling", feasible_only=True, spacing=0.003),
                  dict(motions=[], bodies=[r"^head_"], spacing=0.002),
                  dict(motions=["hipL"], bodies=[r"^PG_RMD_X10_S2_MIR4__2"] + LEG_L, spacing=0.003),
                  dict(motions=["hipR"], bodies=[r"^PG_RMD_X10_S2_MIR4__1"] + LEG_R, spacing=0.003)]
    sh_shells = [dict(motions=["shoulderL"], parts=[r"^SH-L"]), dict(motions=["shoulderR"], parts=[r"^SH-R"])]
    torso_ax = dict(p0=(0.005, YC, 1.27), p1=(0.005, YC, 1.625), ref=(1, 0, 0), theta=(-180, 180), r_far=0.40, cell=0.002,
                    symmetric=True, clearance=0.003, fit=TIDY)
    zb = (1.262, 1.596)
    plate_ax = dict(torso_ax, p1=(0.005, YC, 1.77))
    add("plate", "world", r_nom=0.17, **plate_ax,
        expose=[r"^handle", r"^RMD_X10.*Stator"],
        window=[r"^voltage_meter", r"^battery_monitor_holder", r"^button_holder", r"^killswitch"], window_margin=0.003, window_depth=0.020,
        sweeps=arm_sweeps, shells=sh_shells,
        form=dict(k=0.003, blocks=[
            dict(mirror=True, box=dict(x=(0.0985, 1.0), z=zb),
                 planes=[(5, -4.2), dict(az=47, tilt=-5, pad=3.0), dict(az=90, tilt=-6, pad=2.5), dict(az=180, tilt=0, d=-100.0),
                         # the plane of the two front collar struts' faces (n.x = 742.1 mm), clear of their clamps
                         # and the sternum strap (752.1); the corner and side planes are padded for the same clamps
                         dict(az=0, tilt=22, d=764.5)]),
            dict(mirror=True, box=dict(x=(-1.0, -0.0865), z=(1.292, 1.596)),
                 planes=[dict(az=176, tilt=-2.5, pad=3.0), (133, -3), (90, -2), dict(az=0, tilt=0, d=-86.5),
                         # the plane of the two rear collar struts' faces (n.x = 750.3 mm), clear of their clamps (760.3)
                         dict(az=180, tilt=22, d=768.0)])]))
    add("torso", "world", r_nom=0.15, **torso_ax,
        expose=[r"^handle", r"^RMD_X10.*Stator"] + TRUSS,
        sweeps=arm_sweeps, shells=sh_shells + [dict(motions=[], parts=PLATE_SHELLS)],
        form=dict(k=0.003, blocks=[dict(mirror=True, box=dict(z=(1.292, 1.596)),
                                        planes=[(0, -7), (48, -4), (90, 0), (132, -3), (180, -6)])]))

    # ------------------------------------------------------------------ pelvis
    # Two plates on the pelvis frame: a front plate over the hip bearings and a flat plate over the two rear hip
    # motors (set back far enough for their encoder arms to swing behind it).  The hip blocks between them move.
    add("pelvis", "world", p0=(-0.01, YC, 1.125), p1=(-0.01, YC, 1.31), ref=(1, 0, 0), theta=(-180, 180), r_nom=0.15, r_far=0.35,
        cell=0.0015, symmetric=True, clearance=0.003, fit=TIDY,
        sweeps=[dict(motions=["hipL"], bodies=[r"^PG_RMD_X10_S2_MIR4__2"], spacing=0.002, fill=True),
                dict(motions=["hipR"], bodies=[r"^PG_RMD_X10_S2_MIR4__1"], spacing=0.002, fill=True),
                dict(motions=["hipL"], bodies=LEG_L, spacing=0.003),
                dict(motions=["hipR"], bodies=LEG_R, spacing=0.003),
                dict(motions=["shoulderL"], bodies=[r"^LH_6mm_bearing", r"^LH_shoulder_ex"], mode="ceiling", feasible_only=True, spacing=0.003),
                dict(motions=["shoulderR"], bodies=[r"^RH_6mm_bearing", r"^RH_shoulder_ex"], mode="ceiling", feasible_only=True, spacing=0.003)],
        shells=[dict(motions=[], parts=TORSO_SHELLS)],
        form=dict(k=0.003, blocks=[dict(mirror=True, box=dict(z=(1.0, 1.292)),
                                        planes=[(0, 0), (42, 0), (90, 0), (138, 0), dict(az=180, tilt=0, pad=12.0),
                                                (0, 45), (180, 45), (0, -40), (180, -40)])]))

    # ------------------------------------------------------------------ left arm
    # shoulder: a chamfered box over the shoulder motor and its brackets, closed over the top
    add("shoulder", "LH_RMD_X8_Pro_MIR8_MIR1__1__1", p0=(-0.043, 0.158, 1.50), p1=(-0.043, 0.158, 1.60), ref=(0, 1, 0),
        theta=(-180, 180), r_nom=0.08, r_far=0.22, cap=dict(R=0.075, phi=86), clearance=0.0025, fit=TIDY,
        sweeps=[dict(motions=["shoulderL"], bodies=[r"^world$"], feasible_only=True, spacing=0.003),
                dict(motions=["shoulderL"], bodies=[r"^torso_RMD_X10__1_Rotor"], spacing=0.002, fill=True, clearance=0.005),
                dict(motions=["shoulderL"], bodies=[r"^LH_RMD_X8_Pro_MIR8_MIR1__3"], spacing=0.002)],
        form=dict(k=0.008, blocks=[dict(planes=[(90, 0), (0, 0), (180, 0), (-90, 0), (45, 0), (135, 0), (0, 86), (90, 45), (0, 45),
                                               (180, 45), (45, 50), (135, 50), (0, -42), (180, -42)])]))
    # upper arm and forearm: twelve-sided sleeves round the motor stacks with a broad blend between the flats, so
    # they read as rounded limbs, not square tubes.  Nothing covers the hand (Mk.8): the wrist-roll body is the hand.
    octa = [(a, 0) for a in range(-150, 181, 30)]
    ARM_K = 0.008
    add("upper_arm", "LH_RMD_X8_Pro_MIR8_MIR1__3__1", p0=(-0.037, 0.169, 1.30), p1=(-0.037, 0.169, 1.53), ref=(0, 1, 0),
        theta=(-180, 180), r_nom=0.06, r_far=0.22, clearance=0.0025, fit=TIDY,
        sweeps=[dict(motions=["elbowL"], bodies=[r"^LH_bicep", r"^LH_elbow_rear_hanger", r"^LH_6mm_bearing__9"]),
                dict(motions=["elbowL"], bodies=[r"^LH_6mm_bearing__4", r"^LH_shoulder_ex"]),
                dict(motions=["shoulderL"], bodies=[r"^LH_RMD_X8_Pro_MIR8_MIR1__1"], spacing=0.002)],
        shells=[dict(motions=["shoulderL"], parts=[r"^SH-L", r"^(CH|BK|BU|FL|RL)-L", r"^(AB|LB)$"])],
        form=dict(k=ARM_K, blocks=[dict(planes=octa)]))
    add("forearm", "LH_6mm_bearing__4__1", p0=(-0.035, 0.169, 1.20), p1=(-0.035, 0.169, 1.33), ref=(0, 1, 0),
        theta=(-180, 180), r_nom=0.06, r_far=0.22, clearance=0.0025, fit=TIDY,
        sweeps=[dict(motions=["elbowL"], bodies=[r"^LH_RMD_X8_Pro_MIR8_MIR1__3"]),
                dict(motions=["elbowL"], bodies=[r"^LH_bicep", r"^LH_elbow", r"^LH_6mm_bearing__9"]),
                dict(motions=["wristL"], bodies=[r"^LH_shoulder_ex"])],
        shells=[dict(motions=["elbowL"], parts=[r"^U[AI]-L"]), dict(motions=["shoulderL"], parts=[r"^(FL|RL)-L", r"^(AB|LB)$", r"^P[FB]"])],
        form=dict(k=ARM_K, blocks=[dict(planes=octa)]))


    # ------------------------------------------------------------------ thigh
    # The thigh is two bars that scissor when the knee bends (front A-frame, rear knee crank).  Both shells are cut
    # from one surface fitted round both bars standing: a flat front that sits on the A-frame's front faces, sides
    # that lean with the struts (wide at the hip, narrow at the knee), a narrow back along the crank bar.
    hub = [r"^hip_ex_al", r"^motorcap", r"^RMD", r"^magmount"]          # knee crank hub: belongs to the hip, not the thigh
    thigh = dict(p0=(0.040, 0.030, 0.735), p1=(0.030, 0.035, 1.165), ref=(1, 0, 0), theta=(-180, 180), r_nom=0.08, r_far=0.25,
                 clearance=0.0025, fit=TIDY,
                 form=dict(blocks=[dict(planes=[(0, 0), (45, -7), (-45, -7), (90, -10), (-90, -10), (135, -7), (-135, -7), (180, -4)])]))
    knee = [dict(motions=["kneeL"], bodies=[r"^LL_skateboard_bearing__"]),
            dict(motions=["kneeL"], bodies=[r"^LL_double_bracket"]),
            dict(motions=["kneeL"], bodies=[r"^LL_RMD_X10_S2_MIR4__3_Stator"], fill=True),
            dict(motions=["hipL"], bodies=[r"^PG_", r"^world$"], spacing=0.003), HAND_L]
    add("thigh_front", STRAP, extra_core=[INNER, (CRANK, hub)], rigid=[INNER],
        sweeps=[dict(motions=["kneeL"], bodies=[r"^LL_RMD_X10_S2_MIR4Rotor"])] + knee,
        shells=[dict(motions=["hipL"], parts=[r"^P[FB]"]), ARM_SHELLS_L], **thigh)
    add("thigh_rear", CRANK, expose=hub, extra_core=[STRAP, INNER],
        sweeps=[dict(motions=["kneeL"], bodies=[r"^LL_bearingstrap"])] + knee,
        shells=[dict(motions=["kneeL"], parts=[r"^TF-L"]), dict(motions=["hipL"], parts=[r"^P[FB]"]), ARM_SHELLS_L], **thigh)

    # ------------------------------------------------------------------ hip
    # A cap over the back of the hip motor: eight flats round the motor, a flat outboard face, closed over the front.
    # The knee motor below it is left open: its crank hub and encoder bracket turn there.
    add("hip", STATOR, p0=(-0.025, 0.03, 1.107), p1=(0.055, 0.03, 1.107), ref=(0, 1, 0), theta=(-112, 112),
        r_nom=0.07, r_far=0.22, cap=dict(R=0.07, phi=85), clearance=0.0025, fit=TIDY,
        sweeps=[dict(motions=["kneeL"], bodies=[r"^LL_bearingstrap"], clearance=0.005, fill=True),
                dict(motions=["kneeL"], bodies=[r"^LL_skateboard_bearing__", r"^LL_RMD_X10_S2_MIR4Rotor"], clearance=0.005),
                dict(motions=["hipL"], bodies=[r"^PG_", r"^world$"], spacing=0.003), HAND_L],
        shells=[dict(motions=["kneeL"], parts=[r"^T[FR]-L"]), dict(motions=["hipL"], parts=[r"^P[FB]"]), ARM_SHELLS_L],
        form=dict(k=0.004, blocks=[dict(box=dict(z=(1.047, 1.3), x=(-0.03, 0.2)),
                                        planes=[sag(a) for a in range(-135, 181, 45)] + [(90, 0)])]))

    # ------------------------------------------------------------------ shin
    # A slim keel on the front of the extrusion that widens into a pod round the two calf motors.  The motor cranks,
    # their encoders and the tie rods work outside the shell.  At the bottom a second, wider block takes in the ankle
    # block (fixed to the shin), so the greave runs down to where the foot starts to move.
    add("shin", SHANK, p0=(0.045, 0.014, 0.25), p1=(0.045, 0.014, 0.66), ref=(1, 0, 0), theta=(-180, 180),
        r_nom=0.06, r_far=0.20, clearance=0.004, fit=TIDY,
        expose=[r"^bearing_sensor_adapter", r"^double_bracket"],
        sweeps=[dict(motions=["ankleL"], bodies=[r"^LL_calf_motor_driver"], fill=True, spacing=0.0012),
                dict(motions=["ankleL"], bodies=[r"^LL_.*tie_rod"], spacing=0.0012),
                dict(motions=["ankleL"], bodies=[r"^LL_skateboard_bearing_left", r"^LL_basis"]),
                dict(motions=["kneeL"], bodies=[r"^LL_bearingstrap", r"^LL_skateboard_bearing__", r"^LL_RMD_X10_S2"])],
        shells=[dict(motions=["kneeL"], parts=[r"^T[FR]-L"])],
        form=dict(blocks=[dict(box=dict(z=(0.302, 1.0)),
                               planes=[(0, 1.5), (38, 1.5), (-38, 1.5), (90, 0), (-90, 0), (142, 0), (-142, 0), (180, 0),
                                       (180, 40), (180, -42)]),
                          dict(box=dict(z=(0.0, 0.302)),
                               planes=[(0, 1.5), (38, 1.5), (-38, 1.5), (90, 0), (-90, 0), (142, 0), (-142, 0), (180, 0),
                                       (0, 50), (38, 50), (-38, 50), (90, 50), (-90, 50), (142, 50), (-142, 50), (180, 50)])]))

    # ------------------------------------------------------------------ foot
    # A toe shell on the two foot rails: flat top, upright sides, chamfered nose.  Heel, ankle and rod brackets stay open.
    add("foot", FOOT, p0=(-0.03, 0.0155, 0.150), p1=(0.215, 0.0155, 0.150), ref=(0, 0, 1), theta=(-100, 100), r_nom=0.06, r_far=0.25,
        cap=dict(R=0.06, phi=85), clearance=0.0025, fit=TIDY,
        expose=[r"^tie_rod_ankle", r"^foot_imu", r"^mpu", r"^wire_clip", r"heel"],
        sweeps=[dict(motions=["ankleL"], bodies=[r"^LL_double_bracket"]),
                dict(motions=["ankleL"], bodies=[r"^LL_basis", r"^LL_.*tie_rod", r"^LL_calf_motor_driver"])],
        shells=[dict(motions=["ankleL"], parts=[r"^S(FU|FL|R)-L"])],
        form=dict(blocks=[dict(planes=[(180, 87), (90, 0), (-90, 0), (90, 45), (-90, 45), (0, 20), (0, 58), (48, 12), (-48, 12)])]))
    # The head keeps its own housing: it is already a faceted helmet with the depth camera behind a face plate.  A
    # shell over it was drafted for Mk.9 and dropped: it only made the head 15 mm bulkier all round.  A separate belt
    # band was dropped too: the waist between the core's hem and the hip blocks is 50 to 60 mm of air round the pelvis
    # frame, with nothing to mount a band on; the core sleeve's hem comes down as the belt instead (FL, RL).
    from .variants import tune_regions               # Mk.10 on: each version sets the blend between the flats
    return tune_regions(R)
