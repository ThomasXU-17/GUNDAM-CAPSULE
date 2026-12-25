"""Release tags used for preview directories and the standalone viewer."""
import re

_PART = r'(?:0|[1-9][0-9]*)'
RELEASE_TAG = re.compile(rf'v{_PART}\.{_PART}\.{_PART}')
