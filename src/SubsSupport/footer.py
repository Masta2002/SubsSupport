class Footer:
	"""Skin of the footer of all screens: colour bars with their text on the left, the other usable keys as boxes on the right."""

	COLORS = {"red": "#00d02020", "green": "#0020a020", "yellow": "#00d0a020", "blue": "#002050d0"}
	CONDITIONAL = "<convert type='ConditionalShowHide' /></widget>"

	@classmethod
	def skin(cls, width, y, colors, keys, height=26, scale=1, line=True, labels=False, margin=5):
		"""
		width, y and height are values of the 1280x720 layout, scale converts them to the layout of the screen.
		colors: names of the colour keys, their texts are the sources key_<color> (widgets with labels=True), no bar without a text.
		keys: name of the key or (name, source which shows it).
		"""
		def area(left, top, areaWidth, areaHeight):
			return "position='%d,%d' size='%d,%d'" % (left * scale, top * scale, areaWidth * scale, max(areaHeight * scale, 1))

		parts = ["<eLabel %s backgroundColor='#999999' />" % area(margin, y - 9, width - 2 * margin, 1)] if line else []
		right = width - margin
		for key in reversed(keys):
			name, source = key if isinstance(key, tuple) else (key, None)
			boxWidth = 14 + 8 * len(name) + (3 if "M" in name else 0)
			right -= boxWidth
			# with a space: OpenViX translates the texts of a skin, German "OK" is "'OK'" there
			box = "%s text='%s ' font='Regular;%d' halign='center' valign='center' foregroundColor='#ffffff' backgroundColor='#00505050' zPosition='2'" % (area(right, y + (height - 22) / 2, boxWidth, 22), name, 14 * scale)
			parts.append("<widget source='%s' render='FixedLabel' %s>%s" % (source, box, cls.CONDITIONAL) if source else "<eLabel %s />" % box)
			right -= 5
		step = (right - margin) / max(len(colors), 2)
		for index, color in enumerate(colors):
			left = margin + index * step
			bar = "%s backgroundColor='%s' zPosition='2'" % (area(left, y + (height - 26) / 2, 5, 26), cls.COLORS[color])
			parts.append("<eLabel %s />" % bar if labels else "<widget source='key_%s' render='FixedLabel' %s>%s" % (color, bar, cls.CONDITIONAL))
			widget = "name='key_%s'" % color if labels else "source='key_%s' render='Label'" % color
			parts.append("<widget %s %s font='Regular;%d' halign='left' valign='center' foregroundColor='#ffffff' transparent='1' zPosition='2' />" % (widget, area(left + 11, y, step - 12, height), 18 * scale))
		return "\n".join(parts)
