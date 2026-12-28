"""Every leg is held to its records (`served_leg.py::INVARIANTS`): what each data root a leg ran in
serves at the tree, the dashboard and the head-to-head, against its ledger lines and archive rows, over
every leg the offline run laid (`conftest.py::otherwise_than_filed`)."""


def test_every_leg_is_served_as_it_filed(otherwise_than_filed: dict[str, list[str]]) -> None:
    wrong = [f"{rule}: {said}" for rule, found in otherwise_than_filed.items() for said in found]
    assert not wrong, "\n".join(["served otherwise than filed:", *wrong])
