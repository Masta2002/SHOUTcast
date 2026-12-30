#
#  SHOUTcast E2
#
#  Coded by Dr.Best (c) 2010
#  Support: www.dreambox-tools.info
#
#  This plugin is licensed under the Creative Commons
#  Attribution-NonCommercial-ShareAlike 3.0 Unported
#  License. To view a copy of this license, visit
#  http://creativecommons.org/licenses/by-nc-sa/3.0/ or send a letter to Creative
#  Commons, 559 Nathan Abbott Way, Stanford, California 94305, USA.
#
#  Alternatively, this plugin may be distributed and executed on hardware which
#  is licensed by Dream Multimedia GmbH.

#  This plugin is NOT free software. It is open source, you are allowed to
#  modify it (if you keep the license), but it may not be commercially
#  distributed other than under the conditions noted above.
#

from random import randint
from sys import maxsize

from enigma import eActionMap, ePoint, eTimer

from keyids import KEYIDS

from . import _
from .ui import SHOUTcastTitleScreen


class SHOUTcastScreensaver(SHOUTcastTitleScreen):
	"""Black screen with the title that changes its place. For skinners: the three widgets are moved together."""

	MOVE_INTERVAL = 10000
	PASSED_KEYS = tuple(KEYIDS[x] for x in ("KEY_VOLUMEUP", "KEY_VOLUMEDOWN", "KEY_MUTE", "KEY_POWER"))

	skin = """
	<screen name="SHOUTcastScreensaver" position="0,0" size="1280,720" title="SHOUTcast" resolution="1280,720" flags="wfNoBorder" backgroundColor="#00000000" zPosition="10">
		<widget name="cover" position="0,0" size="200,200" alphatest="blend" />
		<widget name="titel" position="220,20" size="560,100" font="Regular;28" foregroundColor="#00c0c0c0" backgroundColor="#00000000" valign="bottom" />
		<widget name="station" position="220,130" size="560,50" font="Regular;20" foregroundColor="#00808080" backgroundColor="#00000000" />
	</screen>"""

	def __init__(self, session):
		SHOUTcastTitleScreen.__init__(self, session)
		self.setTitle(_("Screen saver"))
		self.widgets = []
		self.keyPressed = False
		self.moveTimer = eTimer()
		self.moveTimer.callback.append(self.moveWidgets)
		self.onLayoutFinish.append(self.layoutFinished)
		self.onExecBegin.append(self.bindKeys)
		self.onExecEnd.append(self.unbindKeys)
		self.onClose.append(self.moveTimer.stop)

	def layoutFinished(self):
		for name in ("cover", "titel", "station"):
			instance = self[name].instance
			self.widgets.append((instance, instance.position().x(), instance.position().y()))
		self.maxX = max(0, self.instance.size().width() - max(x + instance.size().width() for instance, x, y in self.widgets))
		self.maxY = max(0, self.instance.size().height() - max(y + instance.size().height() for instance, x, y in self.widgets))
		self.moveWidgets()
		self.moveTimer.start(self.MOVE_INTERVAL)

	def moveWidgets(self):
		left, top = randint(0, self.maxX), randint(0, self.maxY)
		for instance, x, y in self.widgets:
			instance.move(ePoint(left + x, top + y))

	def bindKeys(self):
		eActionMap.getInstance().bindAction("", -maxsize - 1, self.handleKey)

	def unbindKeys(self):
		eActionMap.getInstance().unbindAction("", self.handleKey)

	def handleKey(self, key, flag):
		if key in self.PASSED_KEYS:
			return 0
		if flag == 0:
			self.keyPressed = True
		elif flag == 1 and self.keyPressed:  # Close on release, otherwise the list would get the rest of the key.
			self.close()
		return 1
