from talon import Context, Module, actions

mod = Module()
mod.apps.sublime_text = r"""
os: mac
and app.bundle: com.sublimetext.4
"""

ctx = Context()
ctx.matches = r"""
app: sublime_text
"""


@ctx.action_class("user")
class UserActions:
    def follower():
        actions.tracking.zoom_cancel()
        actions.user.grid_close()
        actions.key("ctrl:down")
        actions.mouse_click(0)
        actions.key("ctrl:up")
        actions.sleep("30ms")
        actions.key("down")
        actions.sleep("30ms")
        actions.key("enter")
