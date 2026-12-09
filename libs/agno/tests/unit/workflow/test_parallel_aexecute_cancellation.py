"""A run cancelled inside a Parallel branch must stop Parallel.aexecute, as it
stops the sync execute(), instead of becoming a failed step."""

import pytest

from agno.exceptions import RunCancelledException
from agno.workflow.parallel import Parallel
from agno.workflow.step import Step
from agno.workflow.types import StepInput, StepOutput


def _cancelled(step_input: StepInput) -> StepOutput:
    raise RunCancelledException("stop")


def _ok(step_input: StepInput) -> StepOutput:
    return StepOutput(content="ok")


async def test_aexecute_raises_run_cancelled():
    parallel = Parallel(Step(name="cancelled", executor=_cancelled), Step(name="ok", executor=_ok))

    with pytest.raises(RunCancelledException):
        await parallel.aexecute(StepInput(input="x"))
