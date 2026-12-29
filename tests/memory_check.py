"""After every command in the middle of an advance: is what was kept what the save says?

A command that claims to have changed too little fails here at once, at the place of the mistake.
"""
import contextlib
from unittest import mock

from origin.engine import changed, rust_page
from origin.engine.desk import Desk
from origin.engine.page import last_id


def of_desk(desk, workers=None) -> dict:
    """What Python's desk remembers, in a form that two desks can be compared in."""
    def person(p):
        if p is None:
            return None
        return (p.id, p.home, p.reach, p.born, p.state, p.since, p.last_post, p.accepted, p.means,
                tuple(p.beliefs), tuple(p.aspirations), p.job and tuple(p.job), p.searching,
                sorted((o, *skill) for o, skill in p.skills.items()), sorted(p.applied))

    return {
        "vacancies": {i: (v.row(), v.occupation, v.grade, v.place, v.reach, v.workplace,
                          [a.row() for a in v.applications]) for i, v in desk.vacancies.items()},
        "of posts": {post: v.id for post, v in desk.by_post.items()},
        "notices": sorted((reach, kind, i) for reach, kinds in desk.notices.items()
                          for some in kinds.values() for kind, open_ in some.items() for i in open_),
        "known": {reach: n for reach, n in desk.known.items() if n},
        "sent": {who: {i: a.row() for i, a in sent.items()} for who, sent in desk.sent.items()
                 if sent},
        "last vacancy": desk._last_vacancy,
        "stands": {who: desk.stands(who) for who in workers or desk.standing},
        "people": {who: person(p) for who, p in desk.people.items()},
        "posts": {i: tuple(post) for i, post in desk.posts.items()},
        "marks": {key: sorted(marks) for key, marks in desk.marks.items()},
        "to write": [table for table, rows in desk.pending.items() if rows],
        "served": desk._served and desk._served._births,
    }


def of_world(world) -> dict:
    """The same for Rust, which gives its own account."""
    found = world.remembered()
    served = world.helper._served
    return found | {"served": served and served._births}


@contextlib.contextmanager
def checked(case):
    commands = []

    def compare(kept, fresh):
        for name, value in fresh.items():
            case.assertEqual(kept[name], value, f"after command {len(commands)}: {name}")

    real_desk, real_world = changed.of_desk, changed.of_world

    def desk(store, desk, what):
        real_desk(store, desk, what)
        commands.extend([1] * (what is not None))
        if desk is not None and what is not None:
            store.page.write()  # after a birth some of it is still to be written
            fresh = Desk(store, desk.rules)
            fresh.load(desk.people)
            for post in desk.posts:
                fresh.post(post)
            for key in desk.marks:
                fresh.marked(*key)
            if desk._served:
                fresh.served()
            compare(of_desk(desk, fresh.standing), of_desk(fresh))

    def world(store, config, world, what):
        following = real_world(store, config, world, what)
        commands.extend([1] * (what is not None))
        if what is not None:  # after a birth some of it is still to be written
            following.save_page(last_id(store, "queue"), last_id(store, "event"))
        fresh = rust_page._world(store, config)
        kept = of_world(following)
        fresh.look_up(sorted(kept["people"]), sorted(kept["posts"]), sorted(kept["marks"]))
        if kept["served"]:
            fresh.helper.served()
        compare(kept, of_world(fresh))
        return following

    class Commands:
        def __eq__(self, other):
            return len(commands) == other

        def __repr__(self):
            return f"{len(commands)} commands"

    with mock.patch.object(changed, "of_desk", desk), mock.patch.object(
            changed, "of_world", world):
        yield Commands()
