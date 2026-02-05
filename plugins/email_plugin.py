from plugins import Plugin

class EmailPlugin(Plugin):
    def __init__(self):
        super().__init__("EmailPlugin")

    def on_startup(self, app_context):
        print("Email Plugin started.")

    def handle_command(self, text: str):
        if "email" in text.lower() and "check" in text.lower():
            return "You have 2 new emails: 1. Invoice from AWS. 2. Newsletter from Python Weekly."
        return None
