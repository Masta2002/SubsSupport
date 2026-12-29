import re
from .baseparser import BaseParser, ParseError, HEX_COLORS


class MicroDVDParser(BaseParser):
    parsing = ('.sub', '.txt')
    format = "MicroDVD"

    def _removeTags(self, text):
        return re.sub(r'\{[^\}]*\}', '', text)

    # {0}{25}{c:$BBGGRR}Hello!, {C:..} is for all rows
    def _getColor(self, text, color):
        newColor = color or 'default'
        match = re.search(r'\{([cC]):([^\}]+)', text)
        if not match:
            return newColor, newColor
        bgr = re.search(r'\$([0-9a-fA-F]{6})', match.group(2))
        if bgr:
            color = bgr.group(1)[4:6] + bgr.group(1)[2:4] + bgr.group(1)[:2]
        else:
            color = HEX_COLORS.get(match.group(2).lower(), '#' + newColor)[1:]
        return color, color if match.group(1) == 'C' else newColor

    # {0}{25}{y:i}Hello!, {Y:i} is for all rows
    def _getStyle(self, text, style):
        newStyle = style or 'regular'
        match = re.search(r'\{([yY]):([ibus])', text)
        if not match:
            return newStyle, newStyle
        style = {'i': 'italic', 'b': 'bold'}.get(match.group(2), 'regular')  # no underlined or striked font
        return style, style if match.group(1) == 'Y' else newStyle

    def _parse(self, text, fps):
        subs = []
        for idx, m in enumerate(re.finditer(r"\{(\d+)\}\{(\d+)\}(.*)", text)):
            if m.group(1) == m.group(2) and re.match(r'^\s*\d+([.,]\d+)?\s*$', m.group(3)):
                # {1}{1}23.976 header, only without the fps of the video: a sped up video (23.976 -> 25) still has the same frames
                fps = fps or float(m.group(3).replace(',', '.'))
                continue
            if not fps:
                raise ParseError("cannot parse, FPS not provided")
            try:
                startTime = int(m.group(1)) / float(fps) * 1000
                endTime = int(m.group(2)) / float(fps) * 1000
                subs.append(self.createSub(m.group(3).replace('|', '\n'), startTime, endTime))
            except Exception as e:
                raise ParseError(str(e) + ', subtitle_index: %d' % idx) from e
        return subs
