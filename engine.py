import threading
import queue
import chess

from search import Searcher


class ChessEngine:

    def __init__(self, depth=4):

        self.depth = depth

        self.messages = queue.Queue()

        self.thread = None

        self.thinking = False

    def start(self, board):

        if self.thinking:
            return

        self.thinking = True

        board_copy = board.copy(stack=True)

        def progress(info):

            self.messages.put({
                "type": "progress",
                "info": info
            })

        def worker():

            try:

                searcher = Searcher(
                    progress_callback=progress
                )

                result = searcher.search(
                    board_copy,
                    self.depth
                )

                self.messages.put({
                    "type": "finished",
                    "result": result
                })

            except Exception as error:

                self.messages.put({
                    "type": "error",
                    "error": str(error)
                })

            finally:

                self.thinking = False

        self.thread = threading.Thread(
            target=worker,
            daemon=True
        )

        self.thread.start()

    def get_messages(self):

        messages = []

        while True:

            try:

                messages.append(
                    self.messages.get_nowait()
                )

            except queue.Empty:

                break

        return messages