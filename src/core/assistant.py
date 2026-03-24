class Assistant:
    def __init__(self, speech_input, speech_output, intent_recognizer, command_handler):
        self.speech_input = speech_input
        self.speech_output = speech_output
        self.intent_recognizer = intent_recognizer
        self.command_handler = command_handler

    def handle_text(self, text: str) -> str:
        intent = self.intent_recognizer.recognize(text)
        response = self.command_handler.handle(intent)
        self.speech_output.speak(response)
        return response