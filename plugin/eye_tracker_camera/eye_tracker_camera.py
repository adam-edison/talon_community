"""Live window that shows the eye tracker's infrared camera image.

The Tobii Eye Tracker 5 sends a 280 by 280 pixel, 8-bit grayscale
infrared image on its primary image stream (stream 1294). The tracker
sends that stream while a script listens to the tracker's "vga" topic.
The tracker ignores a listener that a user script registers in the
script's own resource context. This script registers the listener in
Talon's main resource context instead.

Talon's own handler fails on each image frame. This script reads the
frames straight from the tracker's USB stream messages instead. While the
window is open, a logging filter drops the error that Talon logs for each
image frame.
"""

import logging

import talon
from talon import Module, app, canvas, ui
from talon.scripting import rctx
from talon.skia import Image, Paint
from talon.types import Rect

mod = Module()

PRIMARY_IMAGE_STREAM_ID = 1294
IMAGE_TOPIC = "vga"
IMAGE_SCALE = 2
IMAGE_SIZE = 280
WINDOW_SIZE = IMAGE_SIZE * IMAGE_SCALE
WINDOW_TOP_MARGIN = 60

TALON_STREAM_HANDLER_TEXT = "cb=TobiiEC.on_stream"
TALON_IMAGE_FRAME_ERROR_TEXT = "'skia.Image' object has no attribute 'tracker'"

BACKGROUND_COLOR = "000000ff"
TEXT_COLOR = "ff7043ff"
TEXT_SIZE = 20

_window = None
_tracker = None
_latest_image = None


def _on_image_topic(frame):
    """Keep Talon subscribed to the image stream. The frames arrive in _on_stream_message."""


def _stretched_value(value, darkest, value_range):
    offset = max(value - darkest, 0)
    return min(offset * 255 // value_range, 255)


def _contrast_table(darkest, brightest):
    """Build a byte lookup table that maps darkest to black and brightest to white."""
    value_range = max(brightest - darkest, 1)
    return bytes(_stretched_value(value, darkest, value_range) for value in range(256))


def _stretch_contrast(pixels):
    table = _contrast_table(min(pixels), max(pixels))
    return pixels.translate(table)


def _image_from_row(row):
    width = row["2"]
    stride = row["3"]
    height = row["4"]
    pixels = _stretch_contrast(row["5"])
    return Image.from_pixels(pixels, width, height, stride, Image.ColorType.GRAY_8)


def _on_stream_message(message):
    global _latest_image
    if message.get("cmd") != PRIMARY_IMAGE_STREAM_ID:
        return
    row = message["data"]["$data"][0]["$row"]
    _latest_image = _image_from_row(row)


def _is_talon_image_frame_error(record):
    message = record.getMessage()
    from_stream_handler = TALON_STREAM_HANDLER_TEXT in message
    is_image_frame_error = TALON_IMAGE_FRAME_ERROR_TEXT in message
    return from_stream_handler and is_image_frame_error


def _drop_talon_image_frame_errors(record):
    """Logging filter that drops Talon's image frame error and keeps every other record."""
    return not _is_talon_image_frame_error(record)


def _draw_waiting(c):
    c.paint.style = Paint.Style.FILL
    c.paint.textsize = TEXT_SIZE
    c.paint.color = TEXT_COLOR
    c.draw_text("Waiting for the eye tracker camera", c.rect.x + 20, c.rect.y + 40)


def _draw(c):
    image = _latest_image
    c.paint.style = Paint.Style.FILL
    c.paint.color = BACKGROUND_COLOR
    c.draw_rect(c.rect)
    if image is None:
        _draw_waiting(c)
        return
    image_rect = Rect(0, 0, image.width, image.height)
    c.draw_image_rect(image, image_rect, c.rect)


def _window_rect():
    screen = ui.main_screen().rect
    left = screen.x + (screen.width - WINDOW_SIZE) / 2
    top = screen.y + WINDOW_TOP_MARGIN
    return Rect(left, top, WINDOW_SIZE, WINDOW_SIZE)


def _first_tracker():
    trackers = list(talon.tracking_system.trackers)
    if not trackers:
        return None
    return trackers[0]


def _show():
    global _window, _tracker
    _tracker = _first_tracker()
    if _tracker is None:
        app.notify("No eye tracker connected")
        return
    logging.getLogger().addFilter(_drop_talon_image_frame_errors)
    _tracker.device.register("stream", _on_stream_message)
    with rctx.main.enter():
        _tracker.register(IMAGE_TOPIC, _on_image_topic)
    _window = canvas.Canvas.from_rect(_window_rect())
    _window.register("draw", _draw)


def _hide():
    global _window, _tracker, _latest_image
    with rctx.main.enter():
        _tracker.unregister(IMAGE_TOPIC, _on_image_topic)
    _tracker.device.unregister("stream", _on_stream_message)
    logging.getLogger().removeFilter(_drop_talon_image_frame_errors)
    _window.unregister("draw", _draw)
    _window.close()
    _window = None
    _tracker = None
    _latest_image = None


def _belongs_to_this_script(callback):
    return getattr(callback, "__module__", None) == __name__


def _leftover_image_callbacks(tracker):
    """Return image listeners that an earlier load of this script left on the tracker."""
    table = tracker.get_table(IMAGE_TOPIC)[0]
    listeners = table.get(tracker.vga_stream, [])
    callbacks = [callback for callback, _context in listeners]
    return [callback for callback in callbacks if _belongs_to_this_script(callback)]


def _remove_leftover_tracker_subscriptions(tracker):
    with rctx.main.enter():
        for callback in _leftover_image_callbacks(tracker):
            tracker.unregister(IMAGE_TOPIC, callback)


def _remove_leftover_subscriptions():
    """Stop the image stream that an earlier load of this script left running.

    The image listener lives in Talon's main resource context. Talon does
    not remove that listener when this script reloads.
    """
    for tracker in talon.tracking_system.trackers:
        _remove_leftover_tracker_subscriptions(tracker)


def _remove_leftover_log_filters():
    """Remove the log filter that an earlier load of this script left on the root logger.

    Talon does not remove that filter when this script reloads.
    """
    root_logger = logging.getLogger()
    leftover_filters = list(filter(_belongs_to_this_script, root_logger.filters))
    for leftover_filter in leftover_filters:
        root_logger.removeFilter(leftover_filter)


_remove_leftover_subscriptions()
_remove_leftover_log_filters()


@mod.action_class
class Actions:
    def eye_tracker_camera_toggle():
        """Show or hide the live window with the eye tracker's infrared camera image"""
        if _window is None:
            _show()
            return
        _hide()
