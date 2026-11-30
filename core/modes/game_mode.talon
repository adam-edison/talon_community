mode: user.game
-

^command mode$:
    mode.disable("user.game")
    user.mixed_mode()
    app.notify("Mixed mode enabled")
