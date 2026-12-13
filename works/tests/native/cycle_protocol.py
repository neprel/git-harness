"""Fixed five-switch fixture context; no model or runtime authority.

Wire recipes reuse the accepted Codex/Claude/Pi/OpenCode fixtures and Antigravity
Gemini envelope. OpenCode title SHA is from TASK-013 native-tui-recorder-offline
provider-requests.json; only its fixed system prompt is fingerprinted here.
"""

import hashlib
import json
import threading
from pathlib import Path

from tests.native.antigravity import protocol as gemini
from tests.native.claude.capsule import TITLE_TOOLS_PREFIX, title_reply
from tests.native.codex.protocol import TITLE_FORMAT, TITLE_PREFIX, TITLE_REPLY

UNRELATED = "TASK015_UNRELATED_NATIVE_PROFILE_FIXTURE"
ORDER = ("codex", "claude", "opencode", "pi", "antigravity", "codex")
USERS = ("TASK015_USER_C0_世界\nrepeated λ🙂",) + tuple(
    f"TASK015_USER_C{index}_世界 repeated λ🙂" for index in range(1, 6)
)
REPLIES = tuple(f"TASK015_ASSISTANT_C{index}_世界" for index in range(6))
CLAUDE = json.loads((Path(__file__).parent / "claude/import_wire.json").read_text())
WIRE = json.loads((Path(__file__).parent / "cycle_wire.json").read_text())
OPENCODE_TITLE_SHA = "d2f45520a3d99f523c139cde9409420ed6662514b506ca4aba76df659bfe5997"
MODELS = {"codex": "fixture-model", "claude": CLAUDE["model"], "opencode": "test", "pi": "test"}


def expected(phase):
    return [
        item
        for index in range(phase + 1)
        for item in (("user", USERS[index]), ("assistant", REPLIES[index]))
    ][:-1]


def text(content):
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        raise ValueError("unknown fixture content shape")
    pieces = []
    for block in content:
        if not isinstance(block, dict):
            raise ValueError("unknown fixture text block")
        if block.get("type") in {"text", "input_text", "output_text"} and isinstance(
            block.get("text"), str
        ):
            pieces.append(block["text"])
        else:
            raise ValueError("nontext cycle context")
    return "\n".join(pieces)


def controlled(messages):
    """Keep native wrappers, but require exact controlled text, role and order."""
    result = []
    for message in messages:
        role = message.get("role")
        value = text(message.get("content", ""))
        if UNRELATED in value:
            raise ValueError("unrelated Native profile history leaked")
        found = []
        for required_role, values in (("user", USERS), ("assistant", REPLIES)):
            for marker in values:
                count = value.count(marker)
                if count:
                    if role != required_role or count != 1:
                        raise ValueError("duplicated or wrong-role controlled context")
                    found.append((value.index(marker), role, marker))
        result.extend((role, marker) for _, role, marker in sorted(found))
    return result


class State:
    def __init__(self):
        self.lock = threading.RLock()
        self.phase = 0
        self.sid = None
        self.main = [0] * 6
        self.aux = [0] * 6
        self.facts = []

    def begin(self, phase, sid):
        with self.lock:
            if not 0 <= phase < len(ORDER) or not isinstance(sid, str) or not sid:
                raise ValueError("unknown current cycle identity")
            if phase != self.phase and (
                phase != self.phase + 1 or self.main[self.phase] != int(self.phase > 0)
            ):
                raise ValueError("cycle phase not complete")
            self.phase, self.sid = phase, sid

    def _codex_identity(self, body, *, title=False):
        metadata = body.get("client_metadata", {})
        turn = json.loads(metadata["x-codex-turn-metadata"])
        sid = metadata["thread_id"]
        if (
            metadata["session_id"] != sid
            or turn["thread_id"] != sid
            or turn["session_id"] != sid
            or turn["turn_id"] != metadata["turn_id"]
            or turn["request_kind"] != "turn"
            or body.get("stream") is not True
        ):
            raise ValueError("Codex fixture identity differs")
        if title:
            if sid == self.sid or turn.get("thread_source") != "thread_title":
                raise ValueError("unknown title thread")
        elif sid != self.sid or turn.get("thread_source") not in {None, "user"}:
            # A sealed imported root may omit thread_source on this pin.
            raise ValueError("unknown current Codex root")

    def admit(self, body, protocol):
        with self.lock:
            phase, name = self.phase, ORDER[self.phase]
            if phase == 0 or self.sid is None:
                raise ValueError("initial source requires zero model requests")
            if name != "antigravity" and body.get("model") != MODELS[name]:
                raise ValueError("unknown fixture model")
            if name == "antigravity":
                if protocol != "gemini":
                    raise ValueError("unexpected Gemini wire")
                messages = [
                    {
                        "role": "assistant" if item["role"] == "model" else item["role"],
                        "content": "\n".join(part["text"] for part in item["parts"]),
                    }
                    for item in body["contents"]
                ]
            else:
                wanted = (
                    "responses" if name == "codex" else "messages" if name == "claude" else "chat"
                )
                if protocol != wanted:
                    raise ValueError("unexpected receiving protocol")
                messages = body["input" if name == "codex" else "messages"]
            title = False
            if name == "codex" and body.get("text") == TITLE_FORMAT:
                self._codex_identity(body, title=True)
                # The verified pin wraps title input in developer/environment
                # messages. Like the accepted Codex oracle, recognize its final
                # user message, not the total number of native wrappers.
                users = [message for message in messages if message.get("role") == "user"]
                if (
                    not users
                    or users[-1].get("type") != "message"
                    or users[-1].get("content")
                    != [{"type": "input_text", "text": TITLE_PREFIX + USERS[phase]}]
                ):
                    raise ValueError("unexpected Codex title payload")
                title = True
            elif name == "claude" and any(
                messages
                == [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": candidate,
                            }
                        ],
                    }
                ]
                for candidate in (
                    CLAUDE["title_template"].format(payload=USERS[phase]),
                    TITLE_TOOLS_PREFIX
                    + "\n"
                    + CLAUDE["title_template"].format(payload=USERS[phase].replace("\n", " ")),
                )
            ):
                title = True
            elif (
                name == "opencode"
                and len(messages) == 2
                and messages[0].get("role") == "system"
                and hashlib.sha256(text(messages[0]["content"]).encode()).hexdigest()
                == OPENCODE_TITLE_SHA
            ):
                if messages[1] not in [
                    {"role": "user", "content": marker} for marker in USERS[: phase + 1]
                ]:
                    raise ValueError("unexpected OpenCode title input")
                title = True
            if title:
                if self.aux[phase] != 0:
                    raise ValueError("auxiliary request ceiling")
                reply = (
                    title_reply(body, title="Cycle fixture")
                    if name == "claude"
                    else (TITLE_REPLY if name == "codex" else "Cycle fixture")
                )
                self.aux[phase] += 1
                return reply
            if name == "codex":
                self._codex_identity(body)
                if body.get("text") is not None:
                    raise ValueError("unexpected main format")
            if self.main[phase] != 0 or controlled(messages) != expected(phase):
                raise ValueError("ordered receiving context or request ceiling differs")
            self.main[phase] += 1
            self.facts.append(
                {
                    "phase": phase,
                    "harness": name,
                    "ordered_controlled_messages": len(expected(phase)),
                }
            )
            return REPLIES[phase]

    def admit_gemini_title(self, raw):
        with self.lock:
            if (
                self.phase != 4
                or len(raw) != 847
                or hashlib.sha256(raw).hexdigest() != gemini.AUX_SHA
                or self.aux[4]
            ):
                raise ValueError("unknown Gemini auxiliary request")
            self.aux[4] += 1
            return "Cycle fixture"
