"""Meta Graph API (Instagram Reels) adapter. A stub: nothing is uploaded yet."""
from .. import config


def publish_reel(video_path, metadata):
    """To implement: POST /{META_IG_USER_ID}/media with media_type=REELS, poll the
    container, then /media_publish. The API needs a public URL or resumable upload."""
    if not config.autopost_enabled():
        raise RuntimeError("ENABLE_AUTOPOST is false")
    raise NotImplementedError("Instagram publishing is not implemented; upload the export by hand")
