"""A run cancelled inside a Parallel branch must end Parallel.aexecute_stream,
not leave its event consumer waiting for a completion that never comes."""

import asyncio

import pytest

from agno.exceptions import RunCancelledException
from agno.workflow.parallel import Parallel
from agno.workflow.step import Step
from agno.workflow.types import StepInput, StepOutput


def _cancelled(step_input: StepInput) -> StepOutput:
    raise RunCancelledException("stop")


def _ok(step_input: StepInput) -> StepOutput:
    return StepOutput(content="ok")


async def test_aexecute_stream_raises_run_cancelled_instead_of_hanging():
    parallel = Parallel(Step(name="cancelled", executor=_cancelled), Step(name="ok", executor=_ok))

    async def consume():
        async for _ in parallel.aexecute_stream(StepInput(input="x")):
            pass

    with pytest.raises(RunCancelledException):
        await asyncio.wait_for(consume(), timeout=5)
