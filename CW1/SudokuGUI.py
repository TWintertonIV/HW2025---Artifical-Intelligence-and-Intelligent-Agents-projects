from textual.app import App, ComposeResult
from textual.containers import HorizontalGroup, VerticalScroll, ItemGrid, Container, Center, Vertical
from textual.widgets import Button, Digits, Header, Static, Select
from SudokuSolvers import loadPuzzle, stringifyPuzzle, backtrackSolveIterative
import pathlib
import asyncio
import datetime
rootdir = pathlib.Path(__file__).parent.resolve()


class SudokuApp(App):
    CSS = """
    .puzzle-display {
        text-align: center;
        width: 100%;
        height: auto;
        margin-top: 1;
    }
    
    .controls-container {
        align: center middle;
        height: auto;
    }
    .step-conatiner {
        text-align: center;
        width: 100%;
        height: auto;
    }
    .puzzle-container {
        align: center middle;
        height: auto;
    }
    .time-container {
        text-align: center;
        width: 100%;
        height: auto;
    }
    .dropdown-container {
        align: center middle;
        text-align: center;
    }
    
    .label {
        text-align: center;
    }
    
    Select {
    }
    
    Button {
    }
    """
    
    BINDINGS = [
        ("q", "quit_app", "quit application"),
        ("s", "start_solve", "start solving")
    ]
    
    def __init__(self):
        super().__init__()
        self.original_puzzle = None
        self.current_puzzle = None
        self.puzzle_display = None
        self.step_display = None
        self.step = 0
        self.time_display = None
        self.time_difference = "0:00:00"
        self.time_of_start = datetime.datetime.now()
        self.solver_generator = None
        self.is_solving = False
        self.puzzle_files = self.get_puzzle_files()
        self.current_puzzle_file = None
    
    def get_puzzle_files(self):
        """Get all .txt files from the puzzles directory"""
        puzzles_dir = rootdir / "puzzles"
        puzzle_files = []
        if puzzles_dir.exists():
            for file_path in puzzles_dir.glob("*.txt"):
                puzzle_files.append((file_path.stem, str(file_path)))
        return sorted(puzzle_files)
    
    def load_puzzle_by_name(self, puzzle_name):
        """Load a puzzle by its filename (without extension)"""
        puzzle_path = rootdir / "puzzles" / f"{puzzle_name}.txt"
        if puzzle_path.exists():
            self.original_puzzle = loadPuzzle(puzzle_path)
            self.current_puzzle = [row[:] for row in self.original_puzzle]  # Deep copy
            self.current_puzzle_file = puzzle_name
            if self.puzzle_display:
                self.puzzle_display.update(stringifyPuzzle(self.current_puzzle))
            if self.step_display:
                self.step_display.update(f"Step: {0}")
            if self.time_display:
                self.time_display.update(f"Time: {self.time_difference}")
    def compose(self) -> ComposeResult:
        # Load the first available puzzle as default
        if self.puzzle_files:
            first_puzzle = self.puzzle_files[0][0]
            self.load_puzzle_by_name(first_puzzle)
        else:
            # Fallback to the original hardcoded puzzle
            self.original_puzzle = loadPuzzle(rootdir / "puzzles" / "0.txt")
            self.current_puzzle = [row[:] for row in self.original_puzzle]  # Deep copy
        
        self.puzzle_display = Static(stringifyPuzzle(self.current_puzzle), classes="puzzle-display")
        self.step_display = Static(f"Step: {0}", classes="step-conatiner")
        self.time_display = Static(f"Time: {self.time_difference}", classes="time-container")
        self.start_button = Button("Start", id="start")
        
        # Create dropdown with puzzle options
        puzzle_options = [(name, name) for name, path in self.puzzle_files] if self.puzzle_files else [("0", "0")]
        self.puzzle_select = Select(puzzle_options, prompt="Select a puzzle", id="puzzle_select")
        if self.puzzle_files:
            self.puzzle_select.value = self.puzzle_files[0][0]
        
        with Vertical():
            with Center(classes="puzzle-container"):
                yield self.puzzle_display
            with Center():
                yield self.step_display
            with Center():
                yield self.time_display
            with Center(classes="dropdown-container"):
                yield Static("Choose a puzzle:", classes="label")
                yield self.puzzle_select
            with Center(classes="controls-container"):
                yield self.start_button
    
    def on_button_pressed(self, event):
        if event.button.id == "start":
            self.action_start_solve()
    
    def on_select_changed(self, event):
        """Handle puzzle selection change"""
        if event.select.id == "puzzle_select" and event.value is not None:
            # Stop any current solving process
            if self.is_solving:
                self.is_solving = False
                self.start_button.disabled = False
                self.start_button.label = "Start"
                self.puzzle_select.disabled = False  # Re-enable dropdown
            
            # Load the selected puzzle
            self.load_puzzle_by_name(event.value)
    
    def action_start_solve(self) -> None:
        if not self.is_solving:
            self.time_of_start = datetime.datetime.now()
            self.step = 0
            self.time_difference = "0:00:00"
            self.current_puzzle = [row[:] for row in self.original_puzzle]  # type: ignore # Reset to original
            self.is_solving = True
            self.start_button.disabled = True
            self.start_button.label = "Solving..."
            self.puzzle_select.disabled = True  # Disable dropdown during solving
            # Schedule the async solving
            asyncio.create_task(self.solve_async())
    
    async def solve_async(self) -> None:
        for step, puzzle_state in enumerate(backtrackSolveIterative(self.current_puzzle)):
            self.step += 1
            self.time_difference = (str)(datetime.datetime.now() - self.time_of_start)
            self.update_display(puzzle_state)
            await asyncio.sleep(0)
        
        # Reset button and dropdown state when done
        self.is_solving = False
        self.start_button.disabled = False
        self.start_button.label = "Start"
        self.puzzle_select.disabled = False  # Re-enable dropdown after solving
    
    def update_display(self, puzzle_state):
        if self.puzzle_display:
            self.puzzle_display.update(stringifyPuzzle(puzzle_state))
        if self.step_display:
            self.step_display.update(f"Step: {self.step}")
        if self.time_display:
            self.time_display.update(f"Time: {self.time_difference}")
    
    def action_quit_app(self) -> None:
        exit()
    
if __name__ == "__main__":
    app = SudokuApp()
    app.run()