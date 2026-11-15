"""DROPBEAR / CARAPACE Mk.2 body shell: region definitions (left side + centreline). World rest coordinates, metres.

Robot faces +X, left is +Y, up +Z.  Sagittal plane y = -0.0697.

Every link gets a closed master surface (360 degrees round the link where the link allows it); the shells are tiles of
that surface.  ORDER is the build priority: a region's shells are trimmed around the finished shells of the regions
before it, swept through the joint motion between them.
"""
from .region import Region

YC = -0.0697
ORDER = ["shoulder", "torso", "upper_arm", "forearm", "thigh_front", "thigh_rear", "hip", "shin", "foot", "heel"]

ARM_L = [r"^LH_RMD_X8"]
ARM_R = [r"^RH_RMD_X8"]
# the arm hanging at the side swings past the hip: leg shells stay under the hand and forearm
HAND_L = dict(motions=["shoulderL"], bodies=[r"^LH_shoulder_ex", r"^LH_6mm_bearing__4"], mode="ceiling", feasible_only=True, spacing=0.003)
ARM_SHELLS_L = dict(motions=["shoulderL"], parts=[r"^FA.-L", r"^UA.-L"])
LEG_L = [r"^PG_RMD_X10_V3Rotor", r"^LL_RMD_X10_S2_MIR4__3_Stator", r"^LL_bearingstrap", r"^LL_RMD_X10_S2_MIR4Rotor"]
LEG_R = [r"^PG_RMD_X10_V3__1", r"^RL_RMD_X10_S2_MIR4__3_Stator", r"^RL_bearingstrap", r"^RL_RMD_X10_S2_MIR4Rotor"]
STRAP = "LL_bearingstrap_1"
INNER = "LL_bearingstrap_inner_thigh_1"
CRANK = "LL_RMD_X10_S2_MIR4Rotor_1"
STATOR = "LL_RMD_X10_S2_MIR4__3_Stator_1"
SHANK = "LL_double_bracket_10deg_MIR_MIR_MIR_1"
FOOT = "LL_skateboard_bearing_left_2"
TORSO_SHELLS = [r"^(PV|AB|CH|FL|BK|YK)"]


def regions(hw):
    R = {}

    def add(name, body, **kw):
        R[name] = Region(hw, name, body, **kw)

    # ------------------------------------------------------------------ torso + pelvis (one rigid body: 'world')
    # A capsule: a tube from the pelvis to the shoulder line that closes over the shoulders towards the neck.
    add("torso", "world", p0=(0.01, YC, 1.13), p1=(0.01, YC, 1.56), ref=(1, 0, 0), theta=(-180, 180), r_nom=0.19, r_far=0.45,
        cell=0.002, cap=dict(R=0.20, phi=80), symmetric=True, clearance=0.0035,
        expose=[r"^handle"],                                                   # the carry handle stands proud of the chest
        window=[r"^voltage_meter", r"^battery_monitor_holder", r"^button_holder", r"^killswitch"], window_margin=0.008,
        sweeps=[dict(motions=["shoulderL"], bodies=ARM_L, feasible_only=True, spacing=0.0025),
                dict(motions=["shoulderR"], bodies=ARM_R, feasible_only=True, spacing=0.0025),
                dict(motions=["shoulderL", "shoulderR"], bodies=[r"^torso_RMD_X10__1_Rotor", r"^torso_RMD_X10Rotot"], spacing=0.002),
                # forearm and hand swing past the waist and hip: the flank stays under them
                dict(motions=["shoulderL"], bodies=[r"^LH_6mm_bearing", r"^LH_shoulder_ex", r"^LH_bicep", r"^LH_elbow"],
                     mode="ceiling", feasible_only=True, spacing=0.003),
                dict(motions=["shoulderR"], bodies=[r"^RH_6mm_bearing", r"^RH_shoulder_ex", r"^RH_bicep", r"^RH_elbow"],
                     mode="ceiling", feasible_only=True, spacing=0.003),
                dict(motions=[], bodies=[r"^head_"], wide=True),
                dict(motions=["hipL"], bodies=[r"^PG_RMD_X10_S2_MIR4__2"], mode="cover", spacing=0.003),
                dict(motions=["hipR"], bodies=[r"^PG_RMD_X10_S2_MIR4__1"], mode="cover", spacing=0.003),
                dict(motions=["hipL"], bodies=LEG_L, spacing=0.003),
                dict(motions=["hipR"], bodies=LEG_R, spacing=0.003)],
        shells=[dict(motions=["shoulderL"], parts=[r"^SH-L"]), dict(motions=["shoulderR"], parts=[r"^SH-R"])],
        fit=dict(ncp=(28, 18), lam=5e-5))

    # ------------------------------------------------------------------ left arm
    add("shoulder", "LH_RMD_X8_Pro_MIR8_MIR1__1__1", p0=(-0.043, 0.158, 1.50), p1=(-0.043, 0.158, 1.60), ref=(0, 1, 0),
        theta=(-180, 180), r_nom=0.08, r_far=0.22, cap=dict(R=0.075, phi=85),
        sweeps=[dict(motions=["shoulderL"], bodies=[r"^world$", r"^torso_RMD_X10__1_Rotor"], feasible_only=True, spacing=0.003),
                dict(motions=["shoulderL"], bodies=[r"^LH_RMD_X8_Pro_MIR8_MIR1__3"], spacing=0.002)],
        fit=dict(ncp=(10, 8)))
    add("upper_arm", "LH_RMD_X8_Pro_MIR8_MIR1__3__1", p0=(-0.037, 0.169, 1.30), p1=(-0.037, 0.169, 1.53), ref=(0, 1, 0),
        theta=(-180, 180), r_nom=0.065, r_far=0.25,
        sweeps=[dict(motions=["elbowL"], bodies=[r"^LH_bicep", r"^LH_elbow_rear_hanger", r"^LH_6mm_bearing__9"], mode="cover"),
                dict(motions=["elbowL"], bodies=[r"^LH_6mm_bearing__4", r"^LH_shoulder_ex"]),
                dict(motions=["shoulderL"], bodies=[r"^LH_RMD_X8_Pro_MIR8_MIR1__1"], spacing=0.002)],
        shells=[dict(motions=["shoulderL"], parts=[r"^SH-L", r"^(AB|CH|FL|BK|YK).*-L"])],
        fit=dict(ncp=(10, 6)))
    add("forearm", "LH_6mm_bearing__4__1", p0=(-0.035, 0.169, 1.20), p1=(-0.035, 0.169, 1.33), ref=(0, 1, 0),
        theta=(-180, 180), r_nom=0.065, r_far=0.25,
        sweeps=[dict(motions=["elbowL"], bodies=[r"^LH_RMD_X8_Pro_MIR8_MIR1__3"]),
                dict(motions=["elbowL"], bodies=[r"^LH_bicep", r"^LH_elbow", r"^LH_6mm_bearing__9"]),
                dict(motions=["wristL"], bodies=[r"^LH_shoulder_ex"])],
        shells=[dict(motions=["elbowL"], parts=[r"^UA.-L"]),
                dict(motions=["shoulderL"], parts=[r"^(PV|AB|CH|FL).*-L"])],
        fit=dict(ncp=(10, 4)))

    # ------------------------------------------------------------------ left leg
    # hip pod: a capsule round a lateral axis through the two hip motors, closed over their outboard end
    add("hip", STATOR, p0=(0.005, -0.01, 1.05), p1=(0.005, 0.045, 1.05), ref=(0, 0, 1), theta=(-180, 180),
        r_nom=0.11, r_far=0.35, cap=dict(R=0.10, phi=85),
        sweeps=[dict(motions=["kneeL"], bodies=[r"^LL_bearingstrap", r"^LL_skateboard_bearing__", r"^LL_RMD_X10_S2_MIR4Rotor"],
                     clearance=0.006),                          # the thigh bars pass through the pod wall at a slant
                dict(motions=["hipL"], bodies=[r"^PG_", r"^world$"], spacing=0.003), HAND_L],
        shells=[dict(motions=["hipL"], parts=[r"^(PV|AB).*-L"]), dict(motions=["kneeL"], parts=[r"^TH..-L"]), ARM_SHELLS_L],
        fit=dict(ncp=(12, 7), lam=1e-4))
    # The thigh is two bars that scissor when the knee bends: the front shell rides the front bar, the rear shell the
    # rear bar (knee crank).  Both are cut from the same closed surface, fitted round both bars in the standing pose.
    thigh = dict(p0=(0.037, 0.030, 0.72), p1=(0.020, 0.040, 1.10), ref=(1, 0, 0), theta=(-180, 180), r_nom=0.09, r_far=0.30,
                 fit=dict(ncp=(16, 8), lam=1e-4))
    knee = [dict(motions=["kneeL"], bodies=[r"^LL_skateboard_bearing__"]),
            dict(motions=["kneeL"], bodies=[r"^LL_double_bracket"], wide=True),
            dict(motions=["kneeL"], bodies=[r"^LL_RMD_X10_S2_MIR4__3_Stator"]),
            dict(motions=["hipL"], bodies=[r"^PG_", r"^world$"], spacing=0.003), HAND_L]
    add("thigh_front", STRAP, extra_core=[INNER, CRANK],
        sweeps=[dict(motions=["kneeL"], bodies=[r"^LL_RMD_X10_S2_MIR4Rotor"])] + knee,
        shells=[dict(motions=["hipL"], parts=[r"^(PV|AB).*-L"]), ARM_SHELLS_L], **thigh)
    add("thigh_rear", CRANK, extra_core=[STRAP, INNER],
        sweeps=[dict(motions=["kneeL"], bodies=[r"^LL_bearingstrap"])] + knee,
        shells=[dict(motions=["kneeL"], parts=[r"^THF.-L"]), dict(motions=["hipL"], parts=[r"^(PV|AB).*-L"]), ARM_SHELLS_L], **thigh)
    add("shin", SHANK, p0=(0.045, 0.014, 0.19), p1=(0.045, 0.014, 0.70), ref=(1, 0, 0), theta=(-180, 180), r_nom=0.075, r_far=0.25,
        sweeps=[dict(motions=["ankleL"], bodies=[r"^LL_calf_motor_driver", r"^LL_.*tie_rod"], mode="cover"),
                dict(motions=["ankleL"], bodies=[r"^LL_skateboard_bearing_left", r"^LL_basis"]),
                dict(motions=["kneeL"], bodies=[r"^LL_bearingstrap", r"^LL_skateboard_bearing__", r"^LL_RMD_X10_S2"])],
        shells=[dict(motions=["kneeL"], parts=[r"^TH..-L"])],
        fit=dict(ncp=(16, 10), lam=1e-4))
    # the foot shell closes over the toe (cap) and is open at the heel and underneath
    add("foot", FOOT, p0=(-0.03, 0.0155, 0.150), p1=(0.215, 0.0155, 0.150), ref=(0, 0, 1), theta=(-100, 100), r_nom=0.06, r_far=0.25,
        cap=dict(R=0.06, phi=85),
        sweeps=[dict(motions=["ankleL"], bodies=[r"^LL_double_bracket"]),
                dict(motions=["ankleL"], bodies=[r"^LL_basis", r"^LL_.*tie_rod", r"^LL_calf_motor_driver"])],
        shells=[dict(motions=["ankleL"], parts=[r"^SH..-L"])],
        fit=dict(ncp=(10, 8), lam=1e-4))
    # heel cup: the same foot seen from behind, closed over the back of the heel
    add("heel", FOOT, p0=(0.10, 0.0155, 0.150), p1=(0.0, 0.0155, 0.150), ref=(0, 0, 1), theta=(-100, 100), r_nom=0.06, r_far=0.25,
        cap=dict(R=0.05, phi=85),
        sweeps=[dict(motions=["ankleL"], bodies=[r"^LL_double_bracket"]),
                dict(motions=["ankleL"], bodies=[r"^LL_basis", r"^LL_.*tie_rod", r"^LL_calf_motor_driver"])],
        shells=[dict(motions=["ankleL"], parts=[r"^SH..-L"])],
        fit=dict(ncp=(10, 6), lam=1e-4))
    return R
