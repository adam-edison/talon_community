from talon import Module, actions

mod = Module()


@mod.action_class
class Actions:
    def mic_shortcut_off():
        """Stop face scrolling, disable speech, and turn the microphone off"""
        actions.user.face_scroll_stop_all()
        actions.speech.disable()
        actions.sound.set_microphone("None")

    def mic_shortcut_on():
        """Enable speech and turn the microphone on"""
        actions.speech.enable()
        actions.sound.set_microphone("System Default")

    def mic_shortcut_toggle():
        """Turn the microphone off when speech is enabled, and on when speech is disabled"""
        if actions.speech.enabled():
            actions.user.mic_shortcut_off()
            return
        actions.user.mic_shortcut_on()
