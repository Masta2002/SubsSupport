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
