import argparse
from .db import get_session
from .models.operational import Goal, Activity


def create_goal(title: str):
    with get_session() as s:
        g = Goal(title=title, status="pending")
        s.add(g)
        s.flush()
        s.add(Activity(kind="goal_created", status="success", message=f"Goal created: {g.title}", context={"goal_id": g.id}))
        s.commit()
        print({"id": g.id, "title": g.title})


def main():
    parser = argparse.ArgumentParser(description="Fleev CLI")
    sub = parser.add_subparsers(dest="cmd")
    cg = sub.add_parser("create-goal")
    cg.add_argument("title", type=str)
    args = parser.parse_args()

    if args.cmd == "create-goal":
        create_goal(args.title)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

