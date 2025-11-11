import maya.cmds as mc

import rigging_utils
import rigging_utils as ru
import importlib
importlib.reload(ru)




def set_up_IKSpineControls(JOBack1, JOBack2, JOBack3):
    jointLocations = []
    spineJoints = [JOBack1, JOBack2, JOBack3]

    ik_spine_joints = ru.duplicate_chain(spineJoints, prefix="IK_")

    for node in ik_spine_joints:
        jointLoc = mc.xform(node, query=True, worldSpace=True, translation=True)
        jointLocations.append(jointLoc)
    scurve = mc.curve(degree=1, p=jointLocations)
    BackIKHandle = mc.ikHandle(sj=ik_spine_joints[0], ee=ik_spine_joints[-1], c=scurve, roc=True, sol="ikSplineSolver",
                               ccv=False, pcv=False)[0]


    BackSetupGrp = mc.group(empty=True, name='BackSetupGroup')

    curveDegree = mc.getAttr(scurve + '.degree')
    curveSpans = mc.getAttr(scurve + '.spans')
    cvTotal = curveDegree + curveSpans
    for i in range(0, cvTotal):
        # selects curve
        mc.ls(scurve)
        # creates variable for curve cv #i
        cvSelection = (scurve + '.cv [%s]' % i)
        # selects CV
        mc.ls(cvSelection)
        # creates cluster name variable
        clusterName = ('%s_Cluster_%s' % (scurve, i))
        # creates cluster
        cluster = mc.cluster(cvSelection, name=clusterName)
        # parents cluster under the macro cluster group
        # mc.parent(clusterName, BackSetupGrp)
        # mc.parent(cluster, BackSetupGrp)

        ik_control = ru.create_control_on_node(cluster, shape_name="octahedron", control_name="IKControl%s" % i)
        mc.parentConstraint(ik_control, cluster)


    # Optional: create up locators
    start_up = mc.spaceLocator(name= BackIKHandle + "_startUp_LOC")[0]
    end_up = mc.spaceLocator(name= BackIKHandle + "_endUp_LOC")[0]


    mc.delete(mc.parentConstraint(ik_spine_joints[0], start_up))
    mc.delete(mc.parentConstraint(ik_spine_joints[-1], end_up))

    mc.move(0, 0, -3, start_up, r=True, localSpace=True)
    mc.move(0, 0, -3, end_up, r=True, localSpace=True)

        # Enable advanced twist
    mc.setAttr( BackIKHandle + ".dTwistControlEnable", 1)
    mc.setAttr( BackIKHandle + ".dWorldUpType", 4)  # "Object Rotation Up (Start/End)"
    mc.setAttr( BackIKHandle + ".dForwardAxis", 2)
    mc.setAttr( BackIKHandle + ".dWorldUpAxis", 3)
    mc.setAttr( BackIKHandle + ".dWorldUpVector", 0, 0, 1)
    mc.setAttr( BackIKHandle + ".dWorldUpVectorEnd", 0, 0, 1)


    # Connect world matrices to IK handle
    mc.connectAttr(start_up + ".worldMatrix[0]",  BackIKHandle + ".dWorldUpMatrix")
    mc.connectAttr(end_up + ".worldMatrix[0]",  BackIKHandle + ".dWorldUpMatrixEnd")



class BipedLimbs:
    def __init__(self, joint_chain = None, pv_control=None):
        self.joint_chain = joint_chain
        self.upper_joint = self.joint_chain[0]
        self.lower_joint = self.joint_chain[1]
        self.end_joint = self.joint_chain[2]

        self.ik_upper_joint = None
        self.ik_lower_joint = None
        self.ik_end_joint = None

        self.IK_control = None
        self.FK_controls = []
        self.FK_zeroGroups = []

        self.ik_handle = None

        self.pv_control = pv_control

        self.IKFK_control = None

        self.upper_constraint = None
        self.lower_constraint = None
        self.end_constraint = None


    def createAutoLimbRig(self, side = "Left", limb = "Arm"):

    #duplicate chain for Ik bone
        dup = mc.duplicate(self.upper_joint, rc=True)  # rc = rename children
        new_joints = []
        # Rename joints with suffix
        for jnt in dup:
            mc.rename(jnt, "ik_" + jnt)
            new_joints.append("ik_" + jnt)

        for i in range(3, len(new_joints)):
            if mc.objExists(new_joints[i]):
                mc.delete(new_joints[i])

        self.ik_upper_joint = new_joints[0]
        self.ik_lower_joint = new_joints[1]
        self.ik_end_joint = new_joints[2]



    # create FK controls
        for jnt in self.joint_chain:
            zero_group, control = ru.create_control_on_node(jnt, shape_name="octagonPoint")
            self.FK_controls.append(control)
            self.FK_zeroGroups.append(zero_group)

    # create IK solver
        limb_ik_result = mc.ikHandle(
            sj=self.ik_upper_joint,
            ee=self.ik_end_joint,
            solver='ikRPsolver',  # Specify the Rotate Plane solver
            n= side + limb + "RPIK"
        )

        self.ik_handle = limb_ik_result[0]


    #create Ik control
        self.IK_control = ru.create_control_on_node(self.ik_end_joint, shape_name="octahedron")[1]

    #set up FK constraints

        for index, control in enumerate(self.FK_controls):
            mc.parentConstraint(control, self.joint_chain[index])
            if index != len(self.FK_controls) - 1:
                mc.parent(self.FK_zeroGroups[index + 1], control)

    #set up IK constraints
        mc.pointConstraint(self.IK_control, self.ik_handle)

        mc.poleVectorConstraint(self.pv_control, self.ik_handle)

        mc.orientConstraint(self.IK_control, self.ik_end_joint)

    #set up constraints towards JO

        self.upper_constraint = mc.parentConstraint(self.ik_upper_joint, self.FK_controls[0], self.upper_joint)[0]

        self.lower_constraint = mc.parentConstraint(self.ik_lower_joint, self.FK_controls[1], self.lower_joint)[0]

        self.end_constraint = mc.parentConstraint(self.ik_end_joint, self.FK_controls[2], self.end_joint)[0]

        mc.setAttr(f"{self.upper_constraint}.{self.ik_upper_joint}W1", 0.0)
        mc.setAttr(f"{self.upper_constraint}.{self.FK_controls[0]}W0", 1.0)

        mc.setAttr(f"{self.lower_constraint}.{self.ik_lower_joint}W1", 0.0)
        mc.setAttr(f"{self.lower_constraint}.{self.FK_controls[1]}W0", 1.0)

        mc.setAttr(f"{self.end_constraint}.{self.ik_end_joint}W1", 0.0)
        mc.setAttr(f"{self.end_constraint}.{self.FK_controls[2]}W0", 1.0)

    #create IKFK switch control
        self.IKFK_control = ru.create_control_on_node(self.pv_control, shape_name="switch")[1]

        mc.addAttr(self.IKFK_control, ln="IkFkSwitch", at="enum", en="IK:FK:", keyable=True)

    #SDK
        #FK first
        mc.setAttr(self.IKFK_control + ".IkFkSwitch", 1)

        mc.setDrivenKeyframe('{0}.{1}W1'.format(self.upper_constraint, self.ik_upper_joint),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W0'.format(self.upper_constraint, self.FK_controls[0]),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W1'.format(self.lower_constraint, self.ik_lower_joint),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W0'.format(self.lower_constraint, self.FK_controls[1]),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W1'.format(self.end_constraint, self.ik_end_joint),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W0'.format(self.end_constraint, self.FK_controls[2]),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        #IK Then
        mc.setAttr(self.IKFK_control + ".IkFkSwitch", 0)

        mc.setAttr(f"{self.upper_constraint}.{self.ik_upper_joint}W1", 1.0)
        mc.setAttr(f"{self.upper_constraint}.{self.FK_controls[0]}W0", 0.0)

        mc.setAttr(f"{self.lower_constraint}.{self.ik_lower_joint}W1", 1.0)
        mc.setAttr(f"{self.lower_constraint}.{self.FK_controls[1]}W0", 0.0)

        mc.setAttr(f"{self.end_constraint}.{self.ik_end_joint}W1", 1.0)
        mc.setAttr(f"{self.end_constraint}.{self.FK_controls[2]}W0", 0.0)


        mc.setDrivenKeyframe('{0}.{1}W1'.format(self.upper_constraint, self.ik_upper_joint),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W0'.format(self.upper_constraint, self.FK_controls[0]),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W1'.format(self.lower_constraint, self.ik_lower_joint),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W0'.format(self.lower_constraint, self.FK_controls[1]),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W1'.format(self.end_constraint, self.ik_end_joint),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")

        mc.setDrivenKeyframe('{0}.{1}W0'.format(self.end_constraint, self.FK_controls[2]),
                             currentDriver='{0}.IkFkSwitch'.format(self.IKFK_control), inTangentType="linear",
                             outTangentType="linear")


