from bluff_agent import strategy
from bluff_agent import protocol


def test_action_helpers_are_structured():
    assert strategy.place(["h0", "h2"], "K") == {"type":"place","card_refs":["h0","h2"],"claimed_rank":"K"}
    assert strategy.challenge() == {"type":"challenge"}
    assert strategy.accept() == {"type":"accept"}


def test_protocol_rejects_bad_wire():
    assert protocol.parse_line("{bad")[1] == "response is not valid json"
    assert protocol.validate_agent_response({"type":"action","request_id":"x"}, "action", "x") == "action must be an object"
