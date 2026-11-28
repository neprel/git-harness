"""Enrolled reads must not ignore the exact instance in provided memory context."""
import json
from dataclasses import asdict, replace

from tests.conftest import workspace
from tests.unit.test_opencode_origin import managed
from tests.unit.test_opencode_api import history_request, server
from git_harness.harnesses.opencode import origin, read, read_context
from git_harness.session import atomic_json


def test_enrolled_memory_read_rejects_other_saved_instance(managed, monkeypatch):
    backend, environment, state, _, _, _, info = managed
    environment['OPENCODE_DB'] = ':memory:'
    with server() as (_, client):
        info['url'] = client.endpoint.url
        atomic_json(state / 'service.json', info)
        selected = origin.capture(backend, client.endpoint.url)
        request = history_request()
        enrolled = request.session.enrollment
        metadata = json.loads(enrolled.responder.identity)
        metadata.update(version=2, origin=selected, backend=asdict(backend), url=client.endpoint.url)
        enrolled = replace(enrolled, responder=replace(enrolled.responder, identity=json.dumps(metadata)))
        context = read_context.encode(selected, request.session.launch_directory, backend=replace(backend, created_at=backend.created_at + 1))
        assert read_context.parse(context, request.session.session_id).instance != backend
        request = replace(request, session=replace(request.session, enrollment=enrolled, history_context=context))
        monkeypatch.setattr(read, 'native_client', lambda captured: (client, backend))
        # Only connection acquisition is modeled. Export/codec and actual origin
        # recheck use the existing real local HTTP fixture and origin implementation.
        result = read.read(request)
        assert result.session.history_context == context
        assert result.events
        print('REPRODUCED: enrolled export accepted context for different memory instance')
