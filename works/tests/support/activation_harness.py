"""Stateful neutral contract model; never native compatibility evidence."""

from dataclasses import replace

from git_harness.activation import (
    ActivationState,
    InvocationResult,
    VerifyResult,
)
from tests.support.fake_harness import FakeHarness


class ActivationHarness(FakeHarness):
    capabilities = replace(FakeHarness.capabilities, activation_ownership=True)

    def __init__(self):
        super().__init__()
        self.states = {}
        self.enrollments = {}
        self.invocations = set()
        self.requests = []
        self.before_enroll = self.before_verify = self.before_authorize = None
        self.bad_ack = False
        self.last_reply = None
        self.replay = False

    def add(self, invocation):
        if invocation.key in self.states:
            raise ValueError("tokens never become current again")
        self.invocations.add(invocation)
        self.states[invocation.key] = ActivationState.CURRENT

    def retire(self, key):
        self.states[key] = ActivationState.REVOKED

    def authorize_activation(self, request):
        self.requests.append(("authorize", request))
        if self.before_authorize:
            self.before_authorize(request)
        return InvocationResult(
            request.invocation, request.challenge, request.invocation in self.invocations
        )

    def enroll_activation(self, request):
        self.requests.append(("enroll", request))
        if self.before_enroll:
            self.before_enroll(request)
        key = request.enrollment.owner.key
        old = self.enrollments.get(key)
        if old is not None and old != request.enrollment:
            return VerifyResult()
        if self.states.get(key) != ActivationState.CURRENT:
            return self._reply(request)
        self.enrollments[key] = request.enrollment
        return self._reply(request)

    def verify_activation(self, request):
        self.requests.append(("verify", request))
        if self.before_verify:
            self.before_verify(request)
        return self._reply(request)

    def _reply(self, request):
        state = self.states.get(request.enrollment.owner.key, ActivationState.UNKNOWN)
        if self.enrollments.get(request.enrollment.owner.key) != request.enrollment:
            state = ActivationState.UNKNOWN
        result = VerifyResult(state, request.enrollment, request.challenge)
        if self.replay and self.last_reply is not None:
            result = self.last_reply
        else:
            self.last_reply = result
        return replace(result, challenge="foreign") if self.bad_ack else result
