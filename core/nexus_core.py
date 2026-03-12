class NexusCore:
    def __init__(self):
        self.modules = []

    def register(self, module):
        self.modules.append(module)

    def run(self):
        for m in self.modules:
            m.execute()
