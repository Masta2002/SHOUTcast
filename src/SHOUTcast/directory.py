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

from html import unescape
from re import findall, search, sub
from requests import RequestException, get, post
from urllib.parse import quote, urlencode, urlparse
from xml.etree.ElementTree import ParseError, fromstring


class SHOUTcastGenre:
	def __init__(self, name="", genreId="", hasChilds="false", parentId="0"):
		self.name = name
		self.id = genreId
		self.hasChilds = hasChilds
		self.parentId = parentId


class SHOUTcastStation:
	def __init__(self, name="", stationId="", title="", audio="", bitrate="", listeners="", logo=""):
		self.name = name.replace("- a SHOUTcast.com member station", "")
		self.id = stationId
		self.title = title
		self.audio = audio
		self.bitrate = bitrate
		self.listeners = listeners
		self.logo = logo


class SHOUTcastDirectory:
	"""Everything that comes from the internet. The methods run in a thread, no access to the screen from here."""

	API_URL = "https://api.shoutcast.com"
	API_KEY = "fa1jo93O_raeF0v9"  # NOSONAR - no secret, public in this plugin since v1.0
	WEBSITE_URL = "https://directory.shoutcast.com"  # Works without a key: up to 200 stations, no logos

	HTTP_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0"}
	HTTP_TIMEOUT = 10
	PICTURE_BYTES = 10 * 1024 * 1024
	PICTURE_PIXELS = 16 * 1024 * 1024

	def __init__(self):
		self.useWebsite = False
		self.genreNames = {}  # The website needs the names instead of the numbers.

	def fetchUrl(self, url):
		try:
			response = get(url, headers=self.HTTP_HEADERS, timeout=self.HTTP_TIMEOUT)
		except RequestException as error:  # The full text is long and contains the URL with the API key.
			raise OSError(f"{type(error).__name__}: {urlparse(url).hostname}") from None
		if not response.ok:
			raise OSError(f"{response.status_code} {response.reason}")
		return response.content

	def fetchCover(self, title):
		page = self.fetchUrl(f"https://www.bing.com/images/search?q={quote(title)}&FORM=HDRSC2").decode("UTF-8", "replace")
		picture = search(r"murl&quot;:&quot;(https?://[^\"]+?)&quot;,&quot;turl&quot;:&quot;(https?://[^\"]+?)&quot;", page)
		if not picture:
			raise OSError("no picture found")
		original, thumbnail = (unescape(unescape(x)) for x in picture.groups())
		return original, self.fetchUrl(thumbnail)

	def fetchPicture(self, url):
		try:
			with get(url, headers=self.HTTP_HEADERS, timeout=self.HTTP_TIMEOUT, stream=True) as response:
				response.raise_for_status()
				picture = b""
				for chunk in response.iter_content(65536):
					picture += chunk
					if len(picture) > self.PICTURE_BYTES:
						raise OSError("picture is too large")
		except RequestException as error:
			raise OSError(f"{type(error).__name__}: {urlparse(url).hostname}") from None
		# A PNG is decoded in full size: 4 bytes of memory for every pixel.
		if picture.startswith(b"\x89PNG") and int.from_bytes(picture[16:20], "big") * int.from_bytes(picture[20:24], "big") > self.PICTURE_PIXELS:
			raise OSError("picture has too many pixels")
		return picture

	def callApi(self, path, **params):
		try:
			root = fromstring(self.fetchUrl(f"{self.API_URL}/{path}?{urlencode({'f': 'xml', 'k': self.API_KEY, **params})}"))
		except ParseError:
			raise OSError("invalid answer of api.shoutcast.com") from None
		status = root.findtext("statusCode", "200")
		if status != "200":  # An invalid key is only reported here, the HTTP status is 200.
			raise OSError(f"{status} {root.findtext('statusDetailText') or root.findtext('statusText')}")
		return root

	def callWebsite(self, path, **params):
		try:
			response = post(f"{self.WEBSITE_URL}/{path}", data=params, headers=self.HTTP_HEADERS, timeout=self.HTTP_TIMEOUT)
			response.raise_for_status()
			return response.json()
		except (RequestException, ValueError) as error:
			raise OSError(f"{type(error).__name__}: {urlparse(self.WEBSITE_URL).hostname}") from None

	def withFallback(self, fromApi, fromWebsite, *args):
		if self.useWebsite:
			return fromWebsite(*args)
		try:
			return fromApi(*args)
		except OSError as error:
			print(f"[SHOUTcast] api.shoutcast.com failed ({error}), trying {self.WEBSITE_URL}")
			try:
				result = fromWebsite(*args)
			except OSError:
				raise error from None
			self.useWebsite = True  # Until the plugin is opened again
			return result

	def getGenres(self):
		return self.withFallback(self.getApiGenres, self.getWebsiteGenres)

	def getApiGenres(self):
		genres = [SHOUTcastGenre(x.get("name"), x.get("id"), x.get("haschildren"), x.get("parentid")) for x in self.callApi("genre/secondary", parentid=0).iter("genre")]
		if not genres:
			raise OSError("no genres found")
		return genres

	def getWebsiteGenres(self):
		page = unescape(self.fetchUrl(self.WEBSITE_URL).decode("UTF-8", "replace"))
		page = sub(r"\\u([0-9a-fA-F]{4})", lambda x: chr(int(x.group(1), 16)), page)  # The names are JavaScript strings: R\u0026B
		genres = [SHOUTcastGenre(x[0], x[1], "true" if x[2] == "0" else "false", x[2]) for x in findall(r"loadStationsByGenre\('(.+?)', (\d+), (\d+)\)", page)]
		if not genres:
			raise OSError("no genres found")
		self.genreNames = {x.id: x.name for x in genres}
		return genres

	def getStations(self, kind, text, audioformat):
		return self.withFallback(self.getApiStations, self.getWebsiteStations, kind, text, audioformat)

	def getApiStations(self, kind, text, audioformat):
		path, params = {
			"top": ("legacy/Top500", {}),
			"genre": ("station/advancedsearch", {"genre_id": text}),
			"search": ("station/advancedsearch", {"search": text}),
			"playing": ("station/nowplaying", {"ct": text})
		}[kind]
		if audioformat:
			params["mt"] = audioformat
		return [SHOUTcastStation(x.get("name", ""), x.get("id", ""), x.get("ct", ""), x.get("mt", ""), x.get("br", ""), x.get("lc", ""), x.get("logo", "")) for x in self.callApi(path, **params).iter("station")]

	def getWebsiteStations(self, kind, text, audioformat):
		if kind == "genre" and not self.genreNames:
			self.getWebsiteGenres()
		path, params = {
			"top": ("Home/Top", {}),
			"genre": ("Home/BrowseByGenre", {"genrename": self.genreNames.get(text, "")}),
			"search": ("Search/UpdateSearch", {"query": text}),
			"playing": ("Search/UpdateAdvancedSearch", {"station": "", "artist": text, "song": "", "genre": ""})
		}[kind]
		stations = [SHOUTcastStation(x["Name"] or "", str(x["ID"]), x["CurrentTrack"] or "", x["Format"] or "", str(x["Bitrate"]), str(x["Listeners"])) for x in self.callWebsite(path, **params)]
		return [x for x in stations if audioformat in ("", x.audio)]
