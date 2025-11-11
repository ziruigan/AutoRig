import os
import maya.cmds as mc
import re

from maya import OpenMayaUI as omui
from shiboken6 import wrapInstance

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QSplitter, QMainWindow, QLabel, QFrame,
                               QHBoxLayout, QGroupBox, QRadioButton, QLineEdit, QPushButton, QScrollArea, QCheckBox,
                               QSlider, QToolButton, QButtonGroup, QTableWidget, QHeaderView, QAbstractItemView,
                               QAbstractScrollArea, QTableWidgetItem, QSizePolicy, QComboBox, QListWidgetItem, QMenu,
                               QInputDialog, QMessageBox,  QFileDialog)
from PySide6.QtCore import Qt, QSize, QSettings, QPoint
from PySide6.QtGui import QIcon

import importlib

def maya_main_window():
    main_window_ptr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(main_window_ptr), QWidget)

class MyWindow(QMainWindow):
    def __init__(self):
        super(MyWindow, self).__init__(parent=maya_main_window())
        self.setWindowTitle('AutoRig')
        self.initData()
        self.initUI()
        self.connect_UI_events()

    def initData(self):
        self.Alljoints = []
        self.spine = None
        self.leftArmLimb = None
        self.rightArmLimb = None
        self.leftLegLimb = None
        self.rightLegLimb = None
        self.neckandHead = None
        self.LeftHand = None
        self.RightHand = None

        self.try_Init_Joints()

        self.checkSelections = []


    def initUI(self):
        # create central widget
        self.centralWidget = QWidget()
        # set central widget
        self.setCentralWidget(self.centralWidget)

        self.mainlayout = QVBoxLayout()

        self.RootLabel = QLabel("Skeleton Root")
        self.RootLabel.setFrameStyle(QFrame.Shape.StyledPanel)
        self.RootLabel.setAlignment(Qt.AlignCenter)
        self.RootName = QLabel('Mesh Name:')

        self.mainlayout.addWidget(self.RootLabel)
        self.mainlayout.addWidget(self.RootName)

        self.loadRootLayout = QHBoxLayout()
        self.loadRootLineEdit = QLineEdit()
        self.loadButton = QPushButton('Load in')

        self.loadRootLineEdit.setClearButtonEnabled(True)

        if len(self.Alljoints) > 0:
            self.loadRootLineEdit.setText(self.Alljoints[0])

        self.loadRootLayout.addWidget(self.loadRootLineEdit)
        self.loadRootLayout.addWidget(self.loadButton)

        self.mainlayout.addLayout(self.loadRootLayout)

        self.checkDropDown = QComboBox()
        self.checkDropDown.addItems(self.checkSelections)
        self.mainlayout.addWidget(self.checkDropDown)

        self.checkLabel = QLabel('Check related joints:')
        self.mainlayout.addWidget(self.checkLabel)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.mainlayout.addWidget(self.scroll_area)

        self.output_area = QTextEdit()
        self.output_area.setReadOnly(True)  # Make it read-only
        self.scroll_area.setWidget(self.output_area)

        self.setRigBtn = QPushButton("Setup Rig")
        self.mainlayout.addWidget(self.setRigBtn)

        self.centralWidget.setLayout(self.mainlayout)


    def connect_UI_events(self):
        self.loadButton.clicked.connect(self.root_loadin_selection)
        self.setRigBtn.clicked.connect(self.AutoRigging)



    def root_loadin_selection(self):
        selected = mc.ls(sl=True, type='joint')
        if selected:
            if len(selected) > 1:
                self.loadRootLineEdit.setText("please just select the Root joint")
            else:
                self.loadRootLineEdit.setText(selected[0])
        else:
            self.loadRootLineEdit.setText("please select the Root joint")


    def try_Init_Joints(self):
        rootJoint = mc.select("JO_Root")
        if rootJoint:
            pass


    def AutoRigging(self):
        pass




def openUI():
    global win
    try:
        win.close()
    except Exception:
        pass

    win = MyWindow()
    win.show()
    return win