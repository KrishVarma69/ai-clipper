"""YouTube Data API (Shorts) adapter. A stub: nothing is uploaded yet."""
from .. import config


def upload_short(video_path, metadata, publish_at=None):
    """To implement: OAuth with YOUTUBE_CLIENT_SECRETS_FILE, then a resumable
    videos.insert with status.privacyStatus="private" and status.publishAt."""
    if not config.autopost_enabled():
        raise RuntimeError("ENABLE_AUTOPOST is false")
    raise NotImplementedError("YouTube upload is not implemented; upload the export by hand")
