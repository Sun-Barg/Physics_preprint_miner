"""Shared test helpers: a small invented paper, and archives built in memory."""

import faulthandler
import gzip
import io
import tarfile
from pathlib import Path

import pytest
from mcp.types import TextContent

from hepph_paper_miner.agent.model import Reply, ToolCall
from hepph_paper_miner.agent.trace import RUNS_ENV
from hepph_paper_miner.sources.base import ErrorKind, PaperMeta
from hepph_paper_miner.sources.fixture import FixtureSource, paper_from_latex

FIXTURES = Path(__file__).parent / "fixtures"
OWN_PAPER = FIXTURES / "arxiv-2610.26648v1"
ROOT = Path(__file__).parent.parent


@pytest.fixture
def anyio_backend() -> str:
    """Run async tests on asyncio. Tests opt in with @pytest.mark.anyio."""
    return "asyncio"


@pytest.fixture(scope="session")
def _records_of_this_session(tmp_path_factory) -> Path:
    return tmp_path_factory.mktemp("private-records")


# No test takes more than a few seconds, the ones that talk to arXiv and TeX included.
LONGEST_TEST_SECONDS = 120


@pytest.fixture(autouse=True)
def _a_test_that_hangs_ends_the_run():
    """A test that is still running after LONGEST_TEST_SECONDS ends the run, with the stack of
    every thread written out.

    A mistake that makes a loop of retries endless (a scripted answer that is busy for good,
    the raise that ends the retries taken out) would otherwise keep the run waiting with
    nothing to show where. Ending it at once is all that the standard library can do here.
    """
    faulthandler.dump_traceback_later(LONGEST_TEST_SECONDS, exit=True)
    yield
    faulthandler.cancel_dump_traceback_later()


@pytest.fixture(autouse=True)
def _apart_from_this_computer(monkeypatch, _records_of_this_session) -> None:
    """Every test runs from the root of the repository and keeps its private records apart.

    The commands name their default files from the root (eval_data/questions_dev.jsonl), so
    a test that leaves one at its default failed when pytest was started in another folder.
    A command that is given no folder for its private records writes them under the home
    directory, beside the records of real runs: a test that left that at its default put
    its made-up records there, fifteen of them with every run of the tests.
    """
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv(RUNS_ENV, str(_records_of_this_session))


def only_text(result) -> str:
    """The text the model would read: exactly one text block, and no second channel."""
    assert len(result.content) == 1
    block = result.content[0]
    assert isinstance(block, TextContent)
    assert result.structured_content is None
    return block.text


async def call(client, tool: str, **arguments) -> str:
    """Call a tool that is expected to succeed, and return its text."""
    result = await client.call_tool(tool, arguments)
    assert result.is_error is False, only_text(result)
    return only_text(result)


async def failure(client, tool: str, **arguments) -> str:
    """Call a tool that is expected to fail, and return its text without the SDK's words in front."""
    result = await client.call_tool(tool, arguments)
    assert result.is_error is True
    text = only_text(result)
    assert text.startswith(f"Error executing tool {tool}: ")
    return text.removeprefix(f"Error executing tool {tool}: ")


def tar_gz(files: dict[str, bytes]) -> bytes:
    """A gzipped tar holding the given files, like an arXiv source download with several files."""
    return gzip.compress(plain_tar(files))


def plain_tar(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as bundle:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            bundle.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def filler(words: int) -> str:
    """Body text of a known size, so that an invented paper passes the minimum-length check."""
    return " ".join(f"word{index}" for index in range(words))


# An invented paper with everything the parser has to cope with.
SAMPLE_LATEX = r"""\documentclass{article}
\input{colordvi.tex}
% \section{A heading inside a comment}
\begin{document}
\title{A Sample Paper}
\begin{abstract}
The abstract.
\end{abstract}
\maketitle

\section{Introduction}\label{sec:intro}
Intro text. 100\% of it stays. % a trailing comment goes
FILLER

\section[Short]{Methods and the $\mathcal{O}(1)$ case}
Methods overview.
\subsection{Data}
Data text.
\subsection*{A side note}
Side note text.
\subsection{Fit}
Fit text.

\section*{Acknowledgements}
Thanks.

\appendix
\section{Extra tables}
Appendix text.
\subsection{More}
More text.

\bibliography{refs}
\end{document}
""".replace("FILLER", filler(300))

SAMPLE_META = PaperMeta(
    arxiv_id="2501.00001v2",
    title="A Sample Paper",
    authors=("Ada Alpha", "Ben Beta"),
    year=2025,
    primary_category="hep-ph",
    abstract="The abstract of the sample paper about galactic excess.",
)

# A paper with one section of more than 40,000 characters, to be read in pieces.
LONG_META = PaperMeta(
    "2502.00002v1",
    "A Long Paper",
    ("Cy Gamma", "Di Delta", "Ed Eps", "Flo Zeta"),
    2024,
    "astro-ph.HE",
    "Long.",
)
LONG_LATEX = (
    "\\documentclass{article}\\begin{document}\n"
    "\\section{Big}\nStart. " + filler(6000) + "\n\\subsection{Part}\nPart text.\n"
    "\\section{Small}\nSmall text.\n\\end{document}"
)

# Identifiers that fail, each in its own way.
FAILING = {
    "2503.00001v1": ErrorKind.NO_FULL_TEXT,
    "2503.00002v1": ErrorKind.PARSE_ERROR,
    "2503.00003v1": ErrorKind.UPSTREAM_BUSY,
    "2503.00004v1": ErrorKind.TIMEOUT,
}

# arXiv lists a paper also when its text cannot be read.
LISTED_ONLY = [
    PaperMeta(key, "A Paper Without Text", ("Gil Eta",), 2025, "hep-ph", "Its abstract.")
    for key, kind in FAILING.items()
    if kind in (ErrorKind.NO_FULL_TEXT, ErrorKind.PARSE_ERROR)
]


def sample_source() -> FixtureSource:
    """The two invented papers and the four failing identifiers, behind one source."""
    papers = [paper_from_latex(SAMPLE_META, SAMPLE_LATEX), paper_from_latex(LONG_META, LONG_LATEX)]
    return FixtureSource(papers, FAILING, LISTED_ONLY)


# --- a model that replies from a script, for the loop ------------------------------------


def says(text: str, stop: str | None = "end_turn", **more) -> Reply:
    """A response without tool calls."""
    usage = {"input_tokens": 100, "output_tokens": 10}
    return Reply(stop, text, (), ("text",) if text else (), usage, content=[text], **more)


def asks(*calls: tuple[str, dict]) -> Reply:
    """A response that asks for tools. Its content is an object the loop has no business opening."""
    wanted = tuple(ToolCall(f"call-{name}-{n}", name, args) for n, (name, args) in enumerate(calls))
    usage = {"input_tokens": 100, "output_tokens": 10}
    return Reply("tool_use", "", wanted, ("thinking", *["tool_use"] * len(calls)), usage, object())


class ScriptedModel:
    """Replies with what it was given, in order, and keeps what it was asked."""

    settings = {"model": "scripted"}

    def __init__(self, *replies, on_reply=lambda: None) -> None:
        self.replies = list(replies)
        self.asked: list[dict] = []
        self._on_reply = on_reply

    async def reply(self, system, messages, tools, answer_schema) -> Reply:
        self.asked.append(
            {"system": system, "messages": list(messages), "tools": tools, "schema": answer_schema}
        )
        self._on_reply()
        item = self.replies.pop(0)
        if isinstance(item, Exception):
            raise item
        return item
