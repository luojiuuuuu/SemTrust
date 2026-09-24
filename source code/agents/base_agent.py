from contract import Contract


class BaseAgent:
    def __init__(self, args):
        self.args = args
        self.trajectory = None
        self.terminated = False
        self.cur_step = 1

    def _reset_agent(self):
        self.cur_step = 1
        self.trajectory = None
        self.terminated = False

    def select_action(self):
        pass

    def learn(self):
        pass

    def run(self, target_code: Contract):
        pass