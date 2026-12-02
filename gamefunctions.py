
import random


def purchase_item(itemPrice, startingMoney, quantityToPurchase=1):
    """Buy as many requested items as the player can afford.

    Args:
        itemPrice (int): Positive price of one item.
        startingMoney (int): Nonnegative amount of money available.
        quantityToPurchase (int): Nonnegative quantity, defaulting to 1.

    Returns:
        tuple: Quantity purchased and remaining money, both integers.
    """
    if itemPrice <= 0 or startingMoney < 0 or quantityToPurchase < 0:
        raise ValueError("Price must be positive; money and quantity >= 0.")
    quantity = min(quantityToPurchase, startingMoney // itemPrice)
    return quantity, startingMoney - quantity * itemPrice


def new_random_monster():
    """Create one of three monsters with type-dependent random stats.

    Args:
        None.

    Returns:
        dict: Name, description, health, power, and money of a monster.
    """
    monster_type = random.choice(["Goblin", "Wolf", "Troll"])
    if monster_type == "Goblin":
        description = "A goblin blocks the trail with a rusty dagger."
        health = random.randint(8, 12)
        power = random.randint(1, 3)
        money = random.randint(8, 15)
    elif monster_type == "Wolf":
        description = "A hungry wolf steps out from the pine trees."
        health = random.randint(12, 18)
        power = random.randint(2, 4)
        money = random.randint(12, 22)
    else:
        description = "A troll guards a bridge and demands your gold."
        health = random.randint(20, 28)
        power = random.randint(3, 5)
        money = random.randint(25, 40)
    return {"name": monster_type, "description": description,
            "health": health, "power": power, "money": money}


def print_welcome(name, width):
    """Print a centered greeting without adding quotation marks.

    Args:
        name (str): Player's name.
        width (int): Minimum width of the printed greeting.

    Returns:
        None.
    """
    print(f"Hello, {name}!".center(width))


def print_shop_menu(item1Name, item1Price, item2Name, item2Price):
    """Print two left-aligned items and right-aligned dollar prices.

    Args:
        item1Name (str): First item name, at most 12 characters.
        item1Price (float): First price, fitting the 8-character field.
        item2Name (str): Second item name, at most 12 characters.
        item2Price (float): Second price, fitting the 8-character field.

    Returns:
        None.
    """
    price1 = f"${item1Price:.2f}"
    price2 = f"${item2Price:.2f}"
    print("/" + "-" * 22 + "\\")
    print(f"| {item1Name:<12}{price1:>8} |")
    print(f"| {item2Name:<12}{price2:>8} |")
    print("\\" + "-" * 22 + "/")


def get_choice(prompt, choices):
    """Return a stripped input string that belongs to choices.

    Args:
        prompt (str): Prompt shown to the player.
        choices (list): Allowed strings.

    Returns:
        str: Valid choice. Invalid input is explained and requested again.
    """
    choice = input(prompt).strip().lower()
    while choice not in choices:
        print("Unrecognized command. Please try again.")
        choice = input(prompt).strip().lower()
    return choice


def new_game():
    """Ask for a name and return a dictionary containing player state."""
    name = input("What is your name? ").strip()
    while not name:
        print("Please enter a name.")
        name = input("What is your name? ").strip()
    print_welcome(name, 40)
    return {"player_name": name, "player_health": 30,
            "max_health": 30, "player_gold": 10, "player_power": 5}


def town_choice(state):
    """Show player state (dict) and return a valid town choice (str)."""
    print("\nYou are in Pinehaven.")
    print(f"HP: {state['player_health']}/{state['max_health']} | "
          f"Gold: {state['player_gold']}")
    print("1) Explore  2) Sleep (5 gold)  3) Quit")
    return get_choice("> ", ["1", "2", "3"])


def rest_player(state):
    """Spend five gold to restore health in the supplied state dict."""
    if state["player_health"] == state["max_health"]:
        print("You are already fully rested.")
    elif state["player_gold"] >= 5:
        state["player_gold"] -= 5
        state["player_health"] = state["max_health"]
        print("You rest at the inn. Your health is restored.")
    else:
        print("You need 5 gold to stay at the inn.")


def fight_choice(state, monster):
    """Show the state and monster dictionaries; return a combat choice."""
    print(f"Your HP: {state['player_health']} | "
          f"{monster['name']} HP: {monster['health']}")
    print("1) Attack  2) Run away")
    return get_choice("> ", ["1", "2"])


def player_damage(state):
    """Return the player's damage (int) from the supplied state dict."""
    return state["player_power"]


def combat_turn(state, monster, action):
    """Apply one chosen action to the state and monster dictionaries.

    Args:
        state (dict): Mutable player state.
        monster (dict): Mutable opponent stats.
        action (str): Valid action from fight_choice.

    Returns:
        bool: True if the player ran away, False otherwise.
    """
    if action == "2":
        print("You ran away.")
        return True
    damage = player_damage(state)
    monster["health"] = max(0, monster["health"] - damage)
    state["player_health"] = max(
        0, state["player_health"] - monster["power"])
    print(f"You deal {damage} damage and take {monster['power']} damage.")
    return False


def finish_fight(state, monster, fled):
    """Update rewards or rescue the player; return won, fled, or lost."""
    if state["player_health"] <= 0:
        print("You passed out. A traveler returns you to town with 1 HP.")
        state["player_health"] = 1
        return "lost"
    if monster["health"] <= 0:
        state["player_gold"] += monster["money"]
        print(f"You win {monster['money']} gold!")
        return "won"
    return "fled"


def fight_monster(state, monster):
    """Run combat using two mutable dicts; return won, fled, or lost."""
    print(monster["description"])
    fled = False
    while state["player_health"] > 0 and monster["health"] > 0:
        action = fight_choice(state, monster)
        fled = combat_turn(state, monster, action)
        if fled:
            break
    return finish_fight(state, monster, fled)


def handle_town_action(state, choice):
    """Apply a town choice (str) to state (dict); return whether to quit."""
    if choice == "1":
        fight_monster(state, new_random_monster())
    elif choice == "2":
        rest_player(state)
    elif choice == "3":
        return True
    return False


def test_functions():
    """Run predetermined demonstrations without user input."""
    print(purchase_item(123, 1000, 3))  # Enough money: (3, 631).
    print(purchase_item(123, 201, 3))   # Limited by money: (1, 78).
    print(purchase_item(341, 2112))    # Default quantity: (1, 1771).
    print(purchase_item(3141, 2112))   # Cannot afford one: (0, 2112).
    print(new_random_monster())
    print(new_random_monster())
    print(new_random_monster())
    print_welcome("Jeff", 20)
    print_welcome("Audrey", 30)
    print_welcome("Li", 16)
    print_shop_menu("Apple", 31, "Pear", 1.234)
    print_shop_menu("Egg", 0.23, "Bag of Oats", 12.34)
    print_shop_menu("Sword", 20.0, "Sunstone", 15.678)


if __name__ == "__main__":
    test_functions()
