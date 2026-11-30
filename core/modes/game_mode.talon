mode: user.game
-

^(command | mixed) mode$:
    mode.disable("user.game")
    user.mixed_mode()
    app.notify("Mixed mode enabled")
