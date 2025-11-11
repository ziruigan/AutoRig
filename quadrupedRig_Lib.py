import maya.cmds as mc

import rigging_utils as ru
import importlib
importlib.reload(ru)

def duplicate_chain(root_joint, prefix="_dup"):
    # Duplicate the hierarchy
    dup = mc.duplicate(root_joint, rc=True)  # rc = rename children
    new_joints = []
    # Rename joints with suffix
    for jnt in dup:
        mc.rename(jnt, prefix + jnt)
        new_joints.append(prefix + jnt)
    return new_joints

class QuadrupedLimbs:
    def __init__(self, joint_chain = None, ik_control=None):
        self.joint_chain = joint_chain
        self.driver_chain = None
        self.spring_handle = None
        self.knee_ik_handle = None
        self.foot_ik_handle = None
        self.toe1_ik_handle = None
        self.toe2_ik_handle = None
        self.driver_shoulder_joint = None
        self.driver_elbow_joint = None
        self.driver_knee_joint = None
        self.driver_foot_joint = None
        self.driver_toe1_joint = None
        self.driver_toe2_joint = None

        self.ik_control = ik_control
        self.foot_control = None
        self.knee_control = None


        if joint_chain and len(joint_chain) >= 6:
            self.shoulder_joint = joint_chain[0]
            self.elbow_joint = joint_chain[1]
            self.knee_joint = joint_chain[2]
            self.foot_joint = joint_chain[3]
            self.toe1_joint = joint_chain[4]
            self.toe2_joint = joint_chain[5]



    def createAutoLimbRig(self, side= "BackLeft"):

        #duplicate the skeleton to have a driver skeleton
        self.driver_chain = duplicate_chain(self.shoulder_joint, prefix="driver_")
        self.driver_shoulder_joint = self.driver_chain[0]
        self.driver_elbow_joint = self.driver_chain[1]
        self.driver_knee_joint = self.driver_chain[2]
        self.driver_foot_joint = self.driver_chain[3]
        self.driver_toe1_joint = self.driver_chain[4]
        self.driver_toe2_joint = self.driver_chain[5]

        #create the spring IK handle
        spring_ik_result = mc.ikHandle(
            sj=self.driver_shoulder_joint,
            ee=self.driver_foot_joint,
            solver='ikRPsolver',  # Specify the Spring solver
            n= side + "SpringIK"
        )

        mc.connectAttr("ikSpringSolver.message", " %s.ikSolver" % spring_ik_result[0], force = True)

        self.spring_handle = spring_ik_result[0]

        self.foot_control = ru.create_control(shape_name="footControl", control_name=side+"FootControl1")

        mc.matchTransform(self.foot_control, self.driver_foot_joint)
        mc.parent(self.spring_handle,  self.foot_control)

        ru.create_zero_group(self.foot_control, group_name=None, group_type="joint")
        mc.setAttr(self.spring_handle + ".visibility", 0)

        #create the rotate plane IK handle for knee control
        knee_ik_result = mc.ikHandle(
            sj=self.shoulder_joint,
            ee=self.knee_joint,
            solver='ikRPsolver',  # Specify the Rotate Plane solver
            n=side + "RPIK"
        )

        self.knee_ik_handle = knee_ik_result[0]

        mc.poleVectorConstraint(self.ik_control, self.knee_ik_handle)

        self.knee_control = ru.create_control(shape_name="arrowControl", control_name=side + "KneeControl1")

        kneeIKHandleOffsetGroup = mc.group(empty=True, world=True, name=self.knee_ik_handle + "Offset")
        mc.matchTransform(kneeIKHandleOffsetGroup, self.foot_control)
        mc.matchTransform(self.knee_control, self.driver_knee_joint)
        mc.parent(self.knee_control, self.driver_knee_joint)
        mc.parent(self.knee_ik_handle, kneeIKHandleOffsetGroup)
        mc.parent(kneeIKHandleOffsetGroup, self.driver_knee_joint)
        ru.create_zero_group(self.knee_control, group_name=None, group_type="transform")
        mc.setAttr(self.knee_ik_handle + ".visibility", 0)
        mc.aimConstraint(self.knee_control, kneeIKHandleOffsetGroup, aimVector =(0, -1, 0),
                                        upVector = (1, 0, 0),
                                        worldUpType = "scene",
                                        mo=True)



        foot_ik_result = mc.ikHandle(
            sj=self.knee_joint,
            ee=self.foot_joint,
            solver='ikSCsolver',  # Specify the Single Chain solver
            n=side + "SCFootIK"
        )

        self.foot_ik_handle = foot_ik_result[0]

        toe1_ik_result = mc.ikHandle(
            sj=self.foot_joint,
            ee=self.toe1_joint,
            solver='ikSCsolver',  # Specify the Single Chain solver
            n=side + "SCToeIK1"
        )

        self.toe1_ik_handle = toe1_ik_result[0]

        toe2_ik_result = mc.ikHandle(
            sj=self.toe1_joint,
            ee=self.toe2_joint,
            solver='ikSCsolver',  # Specify the Single Chain solver
            n=side + "SCToeIK2"
        )

        self.toe2_ik_handle = toe2_ik_result[0]

        mc.parent(self.foot_ik_handle, self.foot_control)
        mc.parent(self.toe1_ik_handle, self.foot_control)
        mc.parent(self.toe2_ik_handle, self.foot_control)
        mc.setAttr(self.foot_ik_handle + ".visibility", 0)
        mc.setAttr(self.toe1_ik_handle + ".visibility", 0)
        mc.setAttr(self.toe2_ik_handle + ".visibility", 0)






