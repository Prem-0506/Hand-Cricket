import random


class HandCricketGame:
    def __init__(self):
        self.player_score = 0
        self.computer_score = 0
        self.computer_run = 0
        self.player_batting = True
        self.innings = 1
        self.target = None
        self.game_over = False
        self.winner = None

    def bowl(self):
        # Player gesture scoring only returns 0-4 runs, so the computer should match that range.
        self.computer_run = random.randint(0, 4)

    def play_turn(self, player_run):
        if self.game_over:
            return

        self.bowl()

        if self.player_batting:
            self._bat(player_run)
        else:
            self._bowl(player_run)

    def _bat(self, player_run):
        if player_run == self.computer_run:
            self._end_innings()
            return

        self.player_score += player_run
        if self.target is not None and self.player_score >= self.target:
            self.game_over = True
            self.winner = "Player"

    def _bowl(self, player_run):
        if player_run == self.computer_run:
            self._end_innings()
            return

        self.computer_score += self.computer_run
        if self.target is not None and self.computer_score >= self.target:
            self.game_over = True
            self.winner = "Computer"

    def _end_innings(self):
        if self.innings == 1:
            self.innings = 2
            self.player_batting = not self.player_batting
            self.target = self.player_score + 1
        else:
            self.game_over = True
            self._determine_winner()

    def _determine_winner(self):
        if self.player_score > self.computer_score:
            self.winner = "Player"
        elif self.computer_score > self.player_score:
            self.winner = "Computer"
        else:
            self.winner = "Tie"

    def reset(self):
        self.player_score = 0
        self.computer_score = 0
        self.computer_run = 0
        self.player_batting = True
        self.innings = 1
        self.target = None
        self.game_over = False
        self.winner = None

    def restart(self):
        self.reset()
