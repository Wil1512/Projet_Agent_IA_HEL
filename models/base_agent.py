class BaseAgent:
    def __init__(self, name):
        self.name = name
    def ask(self, query):
        raise NotImplementedError