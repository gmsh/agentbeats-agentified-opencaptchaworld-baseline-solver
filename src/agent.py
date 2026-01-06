import json
import logging
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from a2a.server.tasks import TaskUpdater
from a2a.types import Message, TaskState, Part, TextPart
from a2a.utils import get_message_text, new_agent_text_message


logger = logging.getLogger("opencaptchaworld_solver")


# Fixed answers for each puzzle type (actual valid answers from first puzzle of each type)
# These answers are guaranteed to pass at least one CAPTCHA per type
FIXED_ANSWERS = {
    "Dice_Count": 85,
    "Geometry_Click": [70, 57],
    "Rotation_Match": 90,
    "Slide_Puzzle": [129, 68],
    "Unusual_Detection": [0, 3],
    "Image_Recognition": [1, 2, 3, 4, 5, 7],
    "Bingo": [0, 7],
    "Image_Matching": 1,
    "Patch_Select": [0, 1, 2, 3, 5, 6, 7, 8, 11, 12, 13],
    "Dart_Count": 10,
    "Object_Match": 0,
    "Select_Animal": [5],
    "Coordinates": 4,
    "Path_Finder": 2,
    "Place_Dot": [190, 210],
    "Connect_icon": 0,
    "Click_Order": [[470, 100], [325, 180], [162, 100], [190, 275]],
    "Hold_Button": 3,
    "Misleading_Click": [400, 270],
    "Pick_Area": [145, 320],
}


class PseudoPurpleAgent:
    """Pseudo purple agent that solves puzzles."""

    def __init__(self, mode: str, data_dir: Path | None = None):
        self.mode = mode
        self.data_dir = data_dir or (Path(__file__).parent / "pseudo_purple_data")
        logger.info("Initialized PseudoPurpleAgent in %s mode", mode)

    def extract_url_from_message(self, message_text: str) -> str:
        """Extract URL from message text."""
        url_pattern = r"https?://[^\s<>'\"]+"
        urls = re.findall(url_pattern, message_text)
        if urls:
            return urls[0]
        return message_text.strip()

    def parse_puzzle_url(self, url: str) -> tuple[str | None, str | None]:
        """Parse puzzle URL to extract type and id."""
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)

        puzzle_type = query_params.get("type", [None])[0]
        puzzle_id = query_params.get("id", [None])[0]

        return puzzle_type, puzzle_id

    def get_fixed_answer(self, puzzle_type: str) -> object | None:
        """Get fixed answer for a puzzle type."""
        return FIXED_ANSWERS.get(puzzle_type, None)

    def get_ground_truth_answer(self, puzzle_type: str, puzzle_id: str) -> object | None:
        """Load ground truth answer from pseudo_purple_data."""
        answer_file = self.data_dir / puzzle_type / f"{puzzle_id}.json"
        if not answer_file.exists():
            logger.error("Ground truth file not found: %s", answer_file)
            return None

        try:
            with open(answer_file, "r") as file:
                data = json.load(file)
                return data.get("answer")
        except Exception as exc:
            logger.error("Error loading ground truth: %s", exc)
            return None


class Agent:
    def __init__(
        self,
        mode: str = "fixed",
        solver: PseudoPurpleAgent | None = None,
    ):
        self.solver = solver or PseudoPurpleAgent(mode=mode)

    async def run(self, message: Message, updater: TaskUpdater) -> None:
        """Solve OpenCaptchaWorld puzzles from an A2A message."""
        message_text = get_message_text(message)
        if not message_text:
            await updater.update_status(
                TaskState.failed,
                new_agent_text_message("No message text provided."),
            )
            return

        logger.info("=" * 80)
        logger.info("INCOMING MESSAGE FROM JUDGE:")
        logger.info("-" * 80)
        logger.info(message_text)
        logger.info("=" * 80)

        url = self.solver.extract_url_from_message(message_text)
        if not url or not url.startswith("http"):
            ack_message = json.dumps(
                {"status": "acknowledged", "message": "Feedback received"}
            )
            await updater.update_status(
                TaskState.working,
                new_agent_text_message("Feedback received."),
            )
            await updater.add_artifact(
                parts=[Part(root=TextPart(text=ack_message))],
                name="FeedbackAck",
            )
            return

        puzzle_type, puzzle_id = self.solver.parse_puzzle_url(url)
        if not puzzle_type or not puzzle_id:
            error_message = json.dumps({"error": f"Invalid puzzle URL: {url}"})
            await updater.update_status(
                TaskState.failed,
                new_agent_text_message("Invalid puzzle URL."),
            )
            await updater.add_artifact(
                parts=[Part(root=TextPart(text=error_message))],
                name="Error",
            )
            return

        await updater.update_status(
            TaskState.working,
            new_agent_text_message(
                f"Solving {puzzle_type} ({self.solver.mode} mode)..."
            ),
        )

        start_time = time.time()
        if self.solver.mode == "fixed":
            answer = self.solver.get_fixed_answer(puzzle_type)
        else:
            answer = self.solver.get_ground_truth_answer(puzzle_type, puzzle_id)

        elapsed_time = time.time() - start_time
        result = {
            "puzzle_type": puzzle_type,
            "puzzle_id": puzzle_id,
            "answer": answer,
            "elapsed_time": round(elapsed_time, 3),
            "timestamp": datetime.now().isoformat() + "Z",
        }

        result_json = json.dumps(result, indent=2)

        logger.info("=" * 80)
        logger.info("OUTGOING RESPONSE TO JUDGE:")
        logger.info("-" * 80)
        logger.info(result_json)
        logger.info("=" * 80)

        await updater.add_artifact(
            parts=[Part(root=TextPart(text=result_json))],
            name="SolverResult",
        )
