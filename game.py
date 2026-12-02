

import gamefunctions as game


def main():
    """Create player state and run the short town menu loop."""
    state = game.start_game()
    if state is None:
        return
    finished = False
    while not finished:
        choice = game.town_choice(state)
        finished = game.handle_town_action(state, choice)
    print("Thanks for visiting Pinehaven!")


if __name__ == "__main__":
    main()
