import json
import os

class I18n:
    def __init__(self):
        self.lang = "fr"  # default language is French as per PRD
        self.strings = {}
        self.load(self.lang)

    def load(self, lang: str):
        self.lang = lang
        base_dir = os.path.dirname(os.path.abspath(__file__))
        lang_file = os.path.join(base_dir, "lang", f"{lang}.json")
        try:
            with open(lang_file, "r", encoding="utf-8") as f:
                self.strings = json.load(f)
        except Exception as e:
            print(f"Error loading language file {lang_file}: {e}")
            # Fallback empty strings dict if file load fails
            self.strings = {}

    def t(self, key: str) -> str:
        return self.strings.get(key, key)

# Singleton instance to be imported throughout the project
i18n = I18n()
