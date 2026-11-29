"""Calling family by voice (decision 19): only numbers from the family list."""

import asyncio
from types import SimpleNamespace

import family

FAMILY = [{"name": "Vinay", "relation": "mommaga (grandson)", "phone": "+91 90000 00001"},
          {"name": "Asha", "relation": "sister", "phone": "+91 90000 00002"},
          {"name": "Asha Rao", "relation": "neighbour", "phone": "+91 90000 00003"}]


def call(who, fam=FAMILY):
    told, results = [], []

    async def notify(d):
        told.append(d)

    async def result(r):
        results.append(r)

    tool = family.make_tools(fam, notify)[0]
    asyncio.run(tool(SimpleNamespace(result_callback=result), who=who))
    return told, results[0]


def test_by_name_and_by_relation():
    assert call("Vinay")[0] == [{"type": "call", "name": "Vinay", "phone": "+91 90000 00001"}]
    assert call("grandson")[0][0]["name"] == "Vinay"
    assert call("mommaga")[0][0]["name"] == "Vinay"
    assert call("asha rao")[0][0]["phone"] == "+91 90000 00003"


def test_an_exact_name_wins_over_a_partial_one():
    assert call("Asha")[0][0]["phone"] == "+91 90000 00002"
    assert call("rao")[0][0]["name"] == "Asha Rao"


def test_two_matches_ask_which_one():
    sons = [{"name": "Ramesh", "relation": "son", "phone": "+91 90000 00004"},
            {"name": "Suresh", "relation": "son", "phone": "+91 90000 00005"}]
    told, r = call("son", fam=sons)
    assert told == [] and len(r["matches"]) == 2


def test_someone_not_in_the_list_is_never_dialled():
    told, r = call("Ramesh")
    assert told == [] and "not in the family list" in r["error"]
    told, r = call("+91 99999 99999")
    assert told == []


def test_no_family_saved_yet():
    told, r = call("Vinay", fam=[])
    assert told == [] and "no family" in r["error"]
