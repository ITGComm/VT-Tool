# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'VT Transfer Tool interface.ui'
##
## Created by: Qt User Interface Compiler version 6.11.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QGroupBox, QHeaderView, QLabel,
    QLineEdit, QMainWindow, QMenuBar, QPlainTextEdit,
    QProgressBar, QPushButton, QSizePolicy, QStatusBar,
    QTableWidget, QTableWidgetItem, QWidget)

class Ui_VTTransferTool(object):
    def setupUi(self, VTTransferTool):
        if not VTTransferTool.objectName():
            VTTransferTool.setObjectName(u"VTTransferTool")
        VTTransferTool.resize(800, 600)
        self.centralwidget = QWidget(VTTransferTool)
        self.centralwidget.setObjectName(u"centralwidget")
        self.groupBox_2 = QGroupBox(self.centralwidget)
        self.groupBox_2.setObjectName(u"groupBox_2")
        self.groupBox_2.setGeometry(QRect(10, 180, 771, 111))
        self.uploadTable = QTableWidget(self.groupBox_2)
        self.uploadTable.setObjectName(u"uploadTable")
        self.uploadTable.setGeometry(QRect(10, 20, 751, 81))
        self.groupBox_3 = QGroupBox(self.centralwidget)
        self.groupBox_3.setObjectName(u"groupBox_3")
        self.groupBox_3.setGeometry(QRect(10, 330, 771, 111))
        self.tableWidget = QPlainTextEdit(self.groupBox_3)
        self.tableWidget.setObjectName(u"tableWidget")
        self.tableWidget.setGeometry(QRect(10, 23, 751, 81))
        self.tableWidget.setReadOnly(True)
        self.groupBox_5 = QGroupBox(self.centralwidget)
        self.groupBox_5.setObjectName(u"groupBox_5")
        self.groupBox_5.setGeometry(QRect(10, 0, 771, 121))
        self.folderPathEdit = QLineEdit(self.groupBox_5)
        self.folderPathEdit.setObjectName(u"folderPathEdit")
        self.folderPathEdit.setGeometry(QRect(10, 15, 751, 101))
        self.browseButton = QPushButton(self.groupBox_5)
        self.browseButton.setObjectName(u"browseButton")
        self.browseButton.setGeometry(QRect(670, 70, 81, 26))
        self.progressBar = QProgressBar(self.centralwidget)
        self.progressBar.setObjectName(u"progressBar")
        self.progressBar.setGeometry(QRect(10, 300, 771, 23))
        self.progressBar.setValue(0)
        self.startUploadButton = QPushButton(self.centralwidget)
        self.startUploadButton.setObjectName(u"startUploadButton")
        self.startUploadButton.setGeometry(QRect(20, 450, 111, 91))
        self.pauseButton = QPushButton(self.centralwidget)
        self.pauseButton.setObjectName(u"pauseButton")
        self.pauseButton.setGeometry(QRect(230, 450, 111, 31))
        self.stopButton = QPushButton(self.centralwidget)
        self.stopButton.setObjectName(u"stopButton")
        self.stopButton.setGeometry(QRect(460, 450, 111, 31))
        self.settingsButton = QPushButton(self.centralwidget)
        self.settingsButton.setObjectName(u"settingsButton")
        self.settingsButton.setGeometry(QRect(670, 450, 111, 31))
        self.photosFoundLabel = QLabel(self.centralwidget)
        self.photosFoundLabel.setObjectName(u"photosFoundLabel")
        self.photosFoundLabel.setGeometry(QRect(20, 140, 121, 31))
        self.structuresLabel = QLabel(self.centralwidget)
        self.structuresLabel.setObjectName(u"structuresLabel")
        self.structuresLabel.setGeometry(QRect(180, 140, 121, 31))
        self.uploadedLabel = QLabel(self.centralwidget)
        self.uploadedLabel.setObjectName(u"uploadedLabel")
        self.uploadedLabel.setGeometry(QRect(340, 140, 121, 31))
        self.failedLabel = QLabel(self.centralwidget)
        self.failedLabel.setObjectName(u"failedLabel")
        self.failedLabel.setGeometry(QRect(510, 140, 121, 31))
        self.remainingLabel = QLabel(self.centralwidget)
        self.remainingLabel.setObjectName(u"remainingLabel")
        self.remainingLabel.setGeometry(QRect(660, 140, 121, 31))
        VTTransferTool.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(VTTransferTool)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 800, 33))
        VTTransferTool.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(VTTransferTool)
        self.statusbar.setObjectName(u"statusbar")
        VTTransferTool.setStatusBar(self.statusbar)

        self.retranslateUi(VTTransferTool)

        QMetaObject.connectSlotsByName(VTTransferTool)
    # setupUi

    def retranslateUi(self, VTTransferTool):
        VTTransferTool.setWindowTitle(QCoreApplication.translate("VTTransferTool", u"MainWindow", None))
        self.groupBox_2.setTitle(QCoreApplication.translate("VTTransferTool", u"Upload Queue", None))
        self.groupBox_3.setTitle(QCoreApplication.translate("VTTransferTool", u"Live Log", None))
        self.groupBox_5.setTitle(QCoreApplication.translate("VTTransferTool", u"OciusX Folder", None))
        self.folderPathEdit.setText("")
        self.browseButton.setText(QCoreApplication.translate("VTTransferTool", u"Browse", None))
        self.startUploadButton.setText(QCoreApplication.translate("VTTransferTool", u"Start Upload", None))
        self.pauseButton.setText(QCoreApplication.translate("VTTransferTool", u"Pause", None))
        self.stopButton.setText(QCoreApplication.translate("VTTransferTool", u"Stop", None))
        self.settingsButton.setText(QCoreApplication.translate("VTTransferTool", u"Settings", None))
        self.photosFoundLabel.setText(QCoreApplication.translate("VTTransferTool", u"Photos Found: 0", None))
        self.structuresLabel.setText(QCoreApplication.translate("VTTransferTool", u"Structures: 0", None))
        self.uploadedLabel.setText(QCoreApplication.translate("VTTransferTool", u"Uploaded: 0", None))
        self.failedLabel.setText(QCoreApplication.translate("VTTransferTool", u"Failed: 0", None))
        self.remainingLabel.setText(QCoreApplication.translate("VTTransferTool", u"Reamaining: 0", None))
    # retranslateUi

