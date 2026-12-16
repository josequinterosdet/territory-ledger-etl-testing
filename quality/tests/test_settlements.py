from quality.repository import rows


def test_event_replay(db, batch):
    """Independent state machine versus the warehouse's latest-row SQL."""
    events = rows(db, "select distinct seq,op,sale_id,partner_ref,cents from raw_settlements order by seq")
    assert [e[0] for e in events] == list(range(1,{1:6,2:9,3:11}[batch]))
    state = {}
    for seq, op, sale, partner, value in events:
        assert op in ("I","U","D")
        assert (sale in state) == (op != "I"), (seq,op,sale)
        if op == "D":
            assert value == 0
            del state[sale]
        else:
            state[sale] = [seq,partner,value]
    assert rows(db,"select sale_id,seq,partner_ref,cents from settlement_balance order by sale_id") == [
        [key,*state[key]] for key in sorted(state)]


def test_entity_resolution(db,batch):
    mapping = {"LEGACY-A":"C1","ERP-B":"C2"}
    if batch >= 2:
        mapping.update({"ERP-A":"C1","ERP-C":"C3"})
    assert dict(rows(db,"select partner_ref,account_id from raw_crosswalk")) == mapping
    for partner, account in rows(db,"select partner_ref,account_id from settlement_balance"):
        assert mapping[partner] == account
