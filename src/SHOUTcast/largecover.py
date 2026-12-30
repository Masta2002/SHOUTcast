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

from Components.ActionMap import ActionMap

from . import _
from .ui import SHOUTcastTitleScreen


class SHOUTcastLargeCover(SHOUTcastTitleScreen):
	"""The cover in the full height of the screen, it follows the title."""

	LARGE_COVER = True

	skin = """
	<screen name="SHOUTcastLargeCover" position="0,0" size="1280,720" title="SHOUTcast" resolution="1280,720" flags="wfNoBorder" backgroundColor="#00000000">
		<widget name="cover" position="20,20" size="680,680" alphatest="blend" />
		<widget name="titel" position="730,150" size="520,240" font="Regular;34" foregroundColor="#00ffffff" backgroundColor="#00000000" valign="bottom" />
		<widget name="station" position="730,410" size="520,140" font="Regular;24" foregroundColor="#00a0a0a0" backgroundColor="#00000000" />
	</screen>"""

	def __init__(self, session):
		SHOUTcastTitleScreen.__init__(self, session)
		self.setTitle(_("Cover"))
		self["actions"] = ActionMap(["OkCancelActions"], {
			"ok": self.close,
			"cancel": self.close
		}, -1)
