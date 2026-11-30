"""What the README says under "Why the loop is written by hand", held against the code.

The note says where the loop differs from the tool runner of the anthropic SDK. What it
says of the loop is held against the loop here, and what it says of the runner against the
runner that is installed, which is the one uv.lock names. When the SDK is raised, these
tests say that the note is about another runner and has to be read against the new one.

Some tests read names of the SDK that begin with an underscore. That is on purpose: the
note is about how the runner works inside, and a runner that works differently should
stop these tests.

No network and no LLM: the runner is tried against an API that a test makes up.
"""

import inspect
import tomllib
from dataclasses import fields
from pathlib import Path

import anthropic
import httpx2
from anthropic.lib.tools import _beta_runner, _beta_session_runner
from opentelemetry import trace

from hepph_paper_miner.agent.loop import EndReason, Limits

ROOT = Path(__file__).parent.parent
WORDS = {3: "three", 4: "four", 11: "eleven"}
THINGS = ("Why a run ended.", "What counts as the answer.", "One recovery.", "A record.")


def note() -> str:
    """The text under the heading, up to the next section, on one line."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    start = readme.index("\n### Why the loop is written by hand\n")
    end = readme.index("\n## ", start + 1)
    return " ".join(readme[start:end].split())


def test_the_note_names_the_runner_of_the_version_that_is_locked():
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    locked = {package["name"]: package["version"] for package in lock["package"]}
    assert anthropic.__version__ == locked["anthropic"]
    assert (
        f"This is the runner of version {locked['anthropic']}, the version that `uv.lock` names"
        in note()
    )


def test_the_note_counts_the_steps_of_the_runner_as_its_code_does():
    steps = set(_beta_runner._STOP_REASON_STEPS.values())
    assert steps == {"run_tools", "resume", "stop"}
    assert (
        f"sorts every stop reason into one of {WORDS[len(steps)]} steps (run the tools, send "
        "the turn back, stop)" in note()
    )


def test_the_note_counts_the_reasons_and_the_limits_of_the_loop_as_the_loop_does():
    said = note()
    assert f"with one of {WORDS[len(EndReason)]} named reasons" in said
    # The loop has a limit of time for a tool call and one for the run. The limit of a
    # request is the model's (agent/model.py), which is why the note says "beside".
    in_seconds = {field.name for field in fields(Limits) if field.name.endswith("_seconds")}
    assert in_seconds == {"tool_seconds", "run_seconds"}
    assert "the loop has one for each, beside the limit of a request" in said


def test_the_four_things_of_the_note_are_the_four_at_the_head_of_the_loop():
    source = (ROOT / "src" / "hepph_paper_miner" / "agent" / "loop.py").read_text(encoding="utf-8")
    head = " ".join(source[: source.index('"""', 3)].split())
    assert "written by hand for four things the runner does not give" in head
    for thing in ("why a run ended", "what counts as", "one recovery", "a record"):
        assert thing in head
    said = note()
    assert f"for {WORDS[len(THINGS)]} things that a run of an evaluation needs" in said
    assert [said.count(f"- **{thing}**") for thing in THINGS] == [1] * len(THINGS)
    assert said.count("- **") == len(THINGS)


def test_a_run_of_the_runner_that_reaches_its_limit_ends_like_any_other():
    """Two responses that ask for a tool, and a limit of two iterations."""
    requests: list[httpx2.Request] = []
    ran: list[str] = []

    def api(request: httpx2.Request) -> httpx2.Response:
        requests.append(request)
        number = len(requests)
        call = {
            "type": "tool_use",
            "id": f"toolu_{number}",
            "name": "look_up",
            "input": {"word": "x"},
        }
        body = {
            "id": f"msg_{number}",
            "type": "message",
            "role": "assistant",
            "model": "claude-sonnet-5-5",
            "content": [call],
            "stop_reason": "tool_use",
            "stop_sequence": None,
            "usage": {"input_tokens": 10, "output_tokens": 5},
        }
        return httpx2.Response(200, json=body)

    @anthropic.beta_tool
    def look_up(word: str) -> str:
        """Look a word up.

        Args:
            word: the word
        """
        ran.append(word)
        return "nothing"

    client = anthropic.Anthropic(
        api_key="made-up",
        max_retries=0,
        http_client=httpx2.Client(transport=httpx2.MockTransport(api)),
    )
    runner = client.beta.messages.tool_runner(
        model="claude-sonnet-5-5",
        max_tokens=100,
        tools=[look_up],
        messages=[{"role": "user", "content": "a question"}],
        max_iterations=2,
    )
    last = runner.until_done()

    # Nothing is raised, and what comes back is a message like that of any other run. The
    # tools of the second response were run, and no third request took their results.
    assert last.stop_reason == "tool_use"
    assert len(requests) == 2 and ran == ["x", "x"]
    said = note()
    assert "A run cut off by its limit of iterations ends like any other" in said
    assert "the tools of the last response are run although nobody reads their results" in said
    assert "it does not run the tools of the response that reaches the limit" in said


def test_the_runner_tells_of_a_run_in_spans_and_nothing_here_takes_them():
    # The runner starts a span for a run and one for each tool call (the client starts
    # the span of a request). Without a provider of OpenTelemetry a span records nothing,
    # and the locked environment has the API of OpenTelemetry alone.
    assert callable(_beta_runner.start_tool_runner_span) and callable(_beta_runner.tool_use_span)
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    locked = {package["name"] for package in lock["package"]}
    assert "opentelemetry-api" in locked and "opentelemetry-sdk" not in locked
    assert not trace.get_tracer("this test").start_span("a span").is_recording()
    said = note()
    assert "What else it tells of a run it tells as OpenTelemetry spans" in said
    assert "nothing in this repository does" in said


def test_the_note_is_about_the_runner_of_messages_which_has_no_limit_of_time_of_its_own():
    # The one "timeout" of the module is the option of a request. The runner for Sessions
    # is another one, and it does limit a tool call.
    source = inspect.getsource(_beta_runner)
    assert source.count("timeout") == 1 and "timeout: float | httpx2.Timeout" in source
    assert _beta_session_runner.TOOL_TIMEOUT > 0
    said = note()
    assert "a tool runner for the Messages API" in said
    assert "(`anthropic/lib/tools/_beta_runner.py`)" in said
    assert "The SDK has a second runner, for Sessions, which this note is not about." in said
    assert "that runner has none for a tool call or for a whole run" in said
