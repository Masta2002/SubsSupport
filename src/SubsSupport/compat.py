# taken from IPTVPlayer


class eConnectCallbackObj:
	"""Removes the callback from the signal when it is deleted."""

	def __init__(self, obj, connectHandler):
		self.connectHandler = connectHandler
		self.obj = obj

	def __del__(self):
		self.obj.remove(self.connectHandler)


def eConnectCallback(obj, callbackFun):
	callbacks = obj.get() if hasattr(obj, "get") else obj
	callbacks.append(callbackFun)
	return eConnectCallbackObj(callbacks, callbackFun)


class ListMoves:
	"""Moves of a MenuList, their names differ between openATV and OpenViX."""

	def up(self):
		self.instance.moveSelection(self.instance.moveUp)

	def down(self):
		self.instance.moveSelection(self.instance.moveDown)

	def top(self):
		self.instance.moveSelection(self.instance.moveTop)

	def bottom(self):
		self.instance.moveSelection(self.instance.moveEnd)
