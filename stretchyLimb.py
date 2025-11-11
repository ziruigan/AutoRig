import maya.cmds as mc

def setup_stretchyLimb(upperIKJoint, lowerIKJoint, endIKJoint, limbIKcontrol, limbName="RightLeg", jointOrientation = "X"):

    stretchLoc1 = mc.spaceLocator(name=limbName + "Stretch1")[0]
    stretchLoc2 = mc.spaceLocator(name=limbName + "Stretch2")[0]

    mc.delete(mc.pointConstraint(endIKJoint, stretchLoc2))
    mc.pointConstraint(limbIKcontrol, stretchLoc2)
    mc.pointConstraint(upperIKJoint, stretchLoc1)



    distance_between_node = mc.createNode("distanceBetween", name=limbName + "distanceBetween")

    condition_node = mc.createNode("condition", name=limbName + "stretchyCondition")
    #greater or equal
    mc.setAttr(f"{condition_node}.operation", 3)

    scale_node = mc.createNode("multiplyDivide", name=limbName + "multiplyDivide1")
    #divide
    mc.setAttr(f"{scale_node}.operation", 2)

    inverse_scale_node = mc.createNode("multiplyDivide", name=limbName + "multiplyDivide2")
    #divide
    mc.setAttr(f"{inverse_scale_node}.operation", 2)

    #set distance between node
    mc.connectAttr(f"{stretchLoc1}.translate", f"{distance_between_node}.point1")
    mc.connectAttr(f"{stretchLoc2}.translate", f"{distance_between_node}.point2")

    #set condition node
    mc.connectAttr(f"{distance_between_node}.distance", f"{condition_node}.colorIfFalseR")
    mc.connectAttr(f"{distance_between_node}.distance", f"{condition_node}.secondTerm")

    stretchLimit = abs(mc.getAttr(f"{lowerIKJoint}.translate"+jointOrientation)
                    + mc.getAttr(f"{endIKJoint}.translate"+jointOrientation))

    mc.setAttr(f"{condition_node}.firstTerm", stretchLimit)
    mc.setAttr(f"{condition_node}.colorIfTrueR", stretchLimit)

    #scale node
    mc.connectAttr(f"{condition_node}.outColorR", f"{scale_node}.input1X")
    mc.setAttr(f"{scale_node}.input2X", stretchLimit)

    #inverse scale node
    mc.setAttr(f"{inverse_scale_node}.input1X", 1)
    mc.connectAttr(f"{scale_node}.outputX", f"{inverse_scale_node}.input2X")

    #connect to the joint
    mc.connectAttr(f"{scale_node}.outputX", f"{upperIKJoint}.scale"+jointOrientation)
    mc.connectAttr(f"{scale_node}.outputX", f"{lowerIKJoint}.scale"+jointOrientation)

    if jointOrientation == "X":
        inverse_orient = ["Y", "Z"]
    elif jointOrientation == "Y":
        inverse_orient = ["Z", "X"]
    else:
        inverse_orient = ["X", "Y"]

    for orient in inverse_orient:
        mc.connectAttr(f"{inverse_scale_node}.outputX", f"{upperIKJoint}.scale"+orient)
        mc.connectAttr(f"{inverse_scale_node}.outputX", f"{lowerIKJoint}.scale"+orient)


