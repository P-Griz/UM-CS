

import random
import json
import os

from WanderingMonster import WanderingMonster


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
    state = {"player_name": name, "player_health": 30,
            "max_health": 30, "player_gold": 300, "player_power": 5,
            "player_inventory": [], "map_state": create_map(),
            "monsters": []}
    spawn_monsters(state, 1)
    return state


def town_choice(state):
    """Show player state (dict) and return a valid town choice (str)."""
    print("\nYou are in Pinehaven.")
    print(f"HP: {state['player_health']}/{state['max_health']} | "
          f"Gold: {state['player_gold']}")
    print("1) Explore  2) Sleep (5 gold)  3) Quit")
    print("4) Shop  5) Inventory  6) Equip weapon  7) Save and quit")
    return get_choice("> ", ["1", "2", "3", "4", "5", "6", "7"])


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
    choices = ["1", "2"]
    if has_sunstone(state):
        print("3) Use Sunstone (no HP loss)")
        choices.append("3")
    return get_choice("> ", choices)


def player_damage(state):
    """Return the player's damage (int) from the supplied state dict."""
    damage = state["player_power"]
    for item in state["player_inventory"]:
        if (item["type"] == "weapon" and item["equipped"]
                and item["currentDurability"] > 0):
            damage += item["bonus"]
            item["currentDurability"] -= 1
            if item["currentDurability"] == 0:
                item["equipped"] = False
                print("Your sword becomes dull and is unequipped.")
            break
    return damage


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
    if action == "3":
        use_sunstone(state, monster)
        return False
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
        explore(state)
    elif choice == "2":
        rest_player(state)
    elif choice == "3":
        return True
    elif choice == "4":
        shop(state)
    elif choice == "5":
        show_inventory(state)
    elif choice == "6":
        equip_weapon(state)
    elif choice == "7":
        return save_game(state)
    return False


def shop(state):
    """Buy one item and add a fresh item dictionary to state inventory."""
    print_shop_menu("Sword", 20, "Sunstone", 15)
    print("Prices are in gold. 1) Sword  2) Sunstone  3) Leave shop")
    choice = get_choice("> ", ["1", "2", "3"])
    if choice == "3":
        return
    if choice == "1":
        price = 20
        item = {"name": "Sword", "type": "weapon", "bonus": 5,
                "maxDurability": 3, "currentDurability": 3,
                "equipped": False}
    else:
        price = 15
        item = {"name": "Sunstone", "type": "consumable"}
    quantity, money = purchase_item(price, state["player_gold"])
    if quantity:
        state["player_gold"] = money
        state["player_inventory"].append(item)
        print(f"Purchased {item['name']}.")
    else:
        print("You do not have enough gold.")


def show_inventory(state):
    """Print the inventory and item status from the state dictionary."""
    print("\nInventory:")
    if not state["player_inventory"]:
        print("Your pack is empty.")
    for item in state["player_inventory"]:
        if item["type"] == "weapon":
            status = "equipped" if item["equipped"] else "not equipped"
            print(f"{item['name']}: {item['currentDurability']}/"
                  f"{item['maxDurability']} durability, {status}")
        else:
            print(f"{item['name']}: defeats one monster without HP loss")


def equip_weapon(state):
    """Offer only usable weapons and None; update equipped flags."""
    weapons = []
    print("0) None")
    for item in state["player_inventory"]:
        if item["type"] == "weapon" and item["currentDurability"] > 0:
            weapons.append(item)
            print(f"{len(weapons)}) {item['name']} "
                  f"({item['currentDurability']} uses left)")
    choices = [str(number) for number in range(len(weapons) + 1)]
    choice = int(get_choice("Equip: ", choices))
    for item in state["player_inventory"]:
        if item["type"] == "weapon":
            item["equipped"] = False
    if choice > 0:
        weapons[choice - 1]["equipped"] = True
        print(f"Equipped {weapons[choice - 1]['name']}.")
    else:
        print("No weapon equipped.")


def has_sunstone(state):
    """Return True if state inventory contains an unused Sunstone."""
    for item in state["player_inventory"]:
        if item["name"] == "Sunstone":
            return True
    return False


def use_sunstone(state, monster):
    """Consume one Sunstone to defeat monster without changing HP."""
    for index, item in enumerate(state["player_inventory"]):
        if item["name"] == "Sunstone":
            state["player_inventory"].pop(index)
            monster["health"] = 0
            print("The Sunstone flashes. The monster is defeated!")
            return True
    return False


def require_int(value, minimum, maximum):
    """Raise ValueError unless value is an int within inclusive bounds."""
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError("Save contains an invalid number.")


def validate_save(data):
    """Check a loaded dictionary before using it as game state.

    Args:
        data (dict): Decoded JSON data.

    Returns:
        None. Raises ValueError or KeyError for invalid data.
    """
    if not isinstance(data, dict):
        raise ValueError("Save must contain a dictionary.")
    if not isinstance(data["player_name"], str) or not data["player_name"].strip():
        raise ValueError("Save needs a player name.")
    require_int(data["max_health"], 30, 30)
    require_int(data["player_health"], 1, data["max_health"])
    require_int(data["player_gold"], 0, 1000000000)
    require_int(data["player_power"], 5, 5)
    if not isinstance(data["player_inventory"], list):
        raise ValueError("Inventory must be a list.")
    equipped_count = 0
    for item in data["player_inventory"]:
        if not isinstance(item, dict):
            raise ValueError("Inventory items must be dictionaries.")
        if item.get("type") == "weapon" and item.get("name") == "Sword":
            require_int(item["maxDurability"], 3, 3)
            require_int(item["currentDurability"], 0, 3)
            require_int(item["bonus"], 5, 5)
            if type(item["equipped"]) is not bool:
                raise ValueError("Equipment status must be true or false.")
            if item["equipped"]:
                if item["currentDurability"] == 0:
                    raise ValueError("A dull sword cannot be equipped.")
                equipped_count += 1
        elif item.get("type") != "consumable" or item.get("name") != "Sunstone":
            raise ValueError("Unknown inventory item.")
    if equipped_count > 1:
        raise ValueError("Only one sword may be equipped.")


def state_to_data(state):
    """Return a JSON-ready copy of state (dict), without changing it."""
    data = dict(state)
    data["monsters"] = [monster.to_dict() for monster in state["monsters"]]
    return data


def data_to_state(data):
    """Validate data (dict) and return usable game state (dict)."""
    validate_save(data)
    validate_map(data)
    if not isinstance(data["monsters"], list) or not data["monsters"]:
        raise ValueError("Save must include monsters.")
    monsters = [WanderingMonster.from_dict(item)
                for item in data["monsters"]]
    occupied = []
    for monster in monsters:
        position = [monster.x, monster.y]
        validate_position(position)
        if position in occupied or position == data["map_state"]["town"]:
            raise ValueError("Monsters must occupy separate trail squares.")
        occupied.append(position)
    data["monsters"] = monsters
    return data


def save_game(state, filename="savegame.json"):
    """Save state to a JSON file; return True on success, False on error.

    Args:
        state (dict): Player, inventory, and any map information.
        filename (str): Destination path, relative to the working folder.

    Returns:
        bool: Whether the save succeeded. A failure does not quit.
    """
    try:
        data = state_to_data(state)
        data_to_state(json.loads(json.dumps(data)))
        # Replace the old save only after the new file is fully written.
        with open(str(filename) + ".tmp", "w", encoding="utf-8") as save_file:
            json.dump(data, save_file, indent=2)
        os.replace(str(filename) + ".tmp", filename)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Could not save: {error}")
        return False
    print(f"Game saved to {filename}.")
    return True


def load_game(filename="savegame.json"):
    """Return state from a JSON filename, or None with an error message."""
    try:
        with open(filename, "r", encoding="utf-8") as save_file:
            data = json.load(save_file)
        state = data_to_state(data)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Could not load: {error}")
        return None
    print(f"Welcome back, {state['player_name']}!")
    return state


def start_game():
    """Offer new, load, or quit; return state (dict), or None to quit."""
    while True:
        print("\nPINEHAVEN: 1) New game  2) Load game  3) Quit")
        choice = get_choice("> ", ["1", "2", "3"])
        if choice == "1":
            return new_game()
        if choice == "3":
            return None
        state = load_game()
        if state is not None:
            return state


def random_map_square(occupied):
    """Return a random [x, y] square not in occupied (list of pairs)."""
    available = []
    for y in range(10):
        for x in range(10):
            if [x, y] not in occupied:
                available.append([x, y])
    if not available:
        raise ValueError("The map is full.")
    return random.choice(available)


def create_map():
    """Return a fresh 10-by-10 map model with town at [0, 0]."""
    return {"player": [0, 0], "town": [0, 0]}


def move_player(game_state, direction):
    """Move one square in the map model without drawing it.

    Args:
        game_state (dict): State containing map_state.
        direction (str): up, down, left, or right.

    Returns:
        str: moved, returned_to_town, or monster_encounter. A blocked
        move returns moved with the player position unchanged.
    """
    steps = {"up": [0, -1], "down": [0, 1],
             "left": [-1, 0], "right": [1, 0]}
    if direction not in steps:
        raise ValueError("Unknown direction.")
    map_state = game_state["map_state"]
    x, y = map_state["player"]
    dx, dy = steps[direction]
    if not (0 <= x + dx < 10 and 0 <= y + dy < 10):
        return "moved"
    map_state["player"] = [x + dx, y + dy]
    if map_state["player"] == map_state["town"]:
        return "returned_to_town"
    if monster_at_player(game_state) is not None:
        return "monster_encounter"
    return "moved"


def draw_text_map(state):
    """Print a grid based only on state (dict); do not change the model."""
    map_state = state["map_state"]
    print("\nP = player, T = town, M = monster, . = trail")
    for y in range(10):
        row = ""
        for x in range(10):
            position = [x, y]
            symbol = "."
            if position == map_state["town"]:
                symbol = "T"
            for monster in state["monsters"]:
                if position == [monster.x, monster.y]:
                    symbol = "M"
            if position == map_state["player"]:
                symbol = "P"
            row += symbol
        print(row)
    print(f"Player: {map_state['player']} | Town: {map_state['town']}")


def text_map_interface(state):
    """Update state through movement; return town or monster on arrival."""
    directions = {"w": "up", "s": "down", "a": "left", "d": "right"}
    draw_text_map(state)
    while True:
        choice = get_choice("Move: w/a/s/d, then Enter: ", list(directions))
        before = list(state["map_state"]["player"])
        event = move_player(state, directions[choice])
        if before == state["map_state"]["player"]:
            print("The map ends here. Choose another direction.")
        elif event != "monster_encounter":
            move_monsters(state)
        draw_text_map(state)
        if event == "returned_to_town":
            return "town"
        if event == "monster_encounter":
            return "monster"


def load_pygame():
    """Import and return Pygame without its startup greeting."""
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    import pygame
    return pygame


def draw_text(screen, text, font, color, x_position, y_position):
    """Render a string as an image and draw it on the screen.

    Args:
        screen (pygame.Surface): Surface to draw on.
        text (str): Text to display.
        font (pygame.font.Font): Font used to render the text.
        color (tuple): Red, green, and blue color values.
        x_position (int): Horizontal pixel position.
        y_position (int): Vertical pixel position.

    Returns:
        None.
    """
    text_image = font.render(text, True, color)
    screen.blit(text_image, (x_position, y_position))


def draw_map(state):
    """Draw the 10-by-10 model in the open map window, without edits.

    Args:
        state (dict): Player, town, and WanderingMonster objects.

    Returns:
        None. Each grid square is exactly 32 by 32 pixels.
    """
    pygame = load_pygame()
    screen = pygame.display.get_surface()
    screen.fill((23, 30, 35))
    for y in range(10):
        for x in range(10):
            square = (32 * x, 32 * y, 32, 32)
            pygame.draw.rect(screen, (45, 58, 53), square)
            pygame.draw.rect(screen, (67, 81, 73), square, 1)
    town_x, town_y = state["map_state"]["town"]
    pygame.draw.circle(screen, (80, 210, 110),
                       (32 * town_x + 16, 32 * town_y + 16), 13)
    for monster in state["monsters"]:
        pygame.draw.circle(screen, (235, 80, 75),
                           (32 * monster.x + 16, 32 * monster.y + 16), 11)
    x, y = state["map_state"]["player"]
    pygame.draw.rect(screen, (100, 180, 255), (32 * x + 7, 32 * y + 7, 18, 18))
    text_font = pygame.font.SysFont("Arial", 16)
    lines = ["Arrow keys / WASD: move one square",
             "Blue square: you   Green circle: town",
             "Red circles: monsters",
             f"HP: {state['player_health']}   Gold: {state['player_gold']}",
             "Esc / close window: return to town"]
    for index, line in enumerate(lines):
        draw_text(screen, line, text_font, (235, 240, 235),
                  8, 331 + index * 22)
    pygame.display.flip()


def graphical_map_event(state, event):
    """Apply one Pygame event; return town, monster, or None.

    Args:
        state (dict): Mutable game state.
        event (pygame.event.Event): One queued window or keyboard event.

    Returns:
        str or None: A destination when exploration ends, else None.
    """
    pygame = load_pygame()
    if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
        state["map_state"]["player"] = list(state["map_state"]["town"])
        return "town"
    if event.type != pygame.KEYDOWN:
        return None
    directions = {pygame.K_UP: "up", pygame.K_w: "up",
                  pygame.K_DOWN: "down", pygame.K_s: "down",
                  pygame.K_LEFT: "left", pygame.K_a: "left",
                  pygame.K_RIGHT: "right", pygame.K_d: "right"}
    if event.key not in directions:
        return None
    before = list(state["map_state"]["player"])
    result = move_player(state, directions[event.key])
    # Detect a collision before moving monsters away from that square.
    if result == "monster_encounter":
        return "monster"
    if before != state["map_state"]["player"]:
        move_monsters(state)
    if result == "returned_to_town":
        return "town"
    return None


def map_interface(state):
    """Open the map window; return town or monster with updated state."""
    try:
        pygame = load_pygame()
    except ImportError:
        print("The map window needs Pygame. In your terminal run:")
        print("python -m pip install -r requirements.txt")
        choice = get_choice("1) Use text map  2) Return to town: ", ["1", "2"])
        if choice == "1":
            return text_map_interface(state)
        state["map_state"]["player"] = list(state["map_state"]["town"])
        return "town"
    pygame.display.init()
    pygame.font.init()
    try:
        pygame.display.set_mode((320, 448))
        pygame.display.set_caption("Pinehaven - arrow keys to explore")
        pygame.key.set_repeat()  # Holding a key does not repeat movement.
        clock = pygame.time.Clock()
        print("Explore in the map window using the arrow keys.")
        draw_map(state)
        while True:
            for event in pygame.event.get():
                destination = graphical_map_event(state, event)
                if destination is not None:
                    draw_map(state)
                    if destination == "monster":
                        print("Monster encounter! Continue combat in this terminal.")
                    return destination
            draw_map(state)
            clock.tick(30)
    finally:
        pygame.display.quit()
        pygame.font.quit()


def validate_position(position):
    """Raise ValueError if position is not a two-integer map coordinate."""
    if not isinstance(position, list) or len(position) != 2:
        raise ValueError("Invalid map position.")
    for coordinate in position:
        require_int(coordinate, 0, 9)


def validate_map(data):
    """Validate map data (dict) from JSON; raise on invalid coordinates."""
    map_state = data["map_state"]
    if not isinstance(map_state, dict):
        raise ValueError("Map must be a dictionary.")
    for key in ["player", "town"]:
        validate_position(map_state[key])


def spawn_monsters(state, count):
    """Append count (int) monsters to state, avoiding occupied squares."""
    map_state = state["map_state"]
    forbidden = [tuple(map_state["town"]), tuple(map_state["player"])]
    for unused in range(count):
        occupied = [(monster.x, monster.y) for monster in state["monsters"]]
        monster = WanderingMonster.random_spawn(occupied, forbidden, 10, 10)
        state["monsters"].append(monster)


def monster_at_player(state):
    """Return the monster at the player's position, or None."""
    for monster in state["monsters"]:
        if [monster.x, monster.y] == state["map_state"]["player"]:
            return monster
    return None


def move_monsters(state):
    """Attempt one move per monster, keeping all locations distinct."""
    map_state = state["map_state"]
    forbidden = [tuple(map_state["player"]), tuple(map_state["town"])]
    for monster in state["monsters"]:
        occupied = [(other.x, other.y) for other in state["monsters"]
                    if other is not monster]
        monster.move(occupied, forbidden, 10, 10)


def explore(state):
    """Alternate map and combat; defeated monsters are removed."""
    while map_interface(state) == "monster":
        monster = monster_at_player(state)
        opponent = {"name": monster.monster_type,
                    "description": f"A {monster.monster_type} challenges you!",
                    "health": monster.hp, "power": monster.power,
                    "money": monster.money}
        result = fight_monster(state, opponent)
        monster.hp = opponent["health"]
        if monster.hp <= 0:
            state["monsters"].remove(monster)
        if result == "lost":
            state["map_state"]["player"] = list(state["map_state"]["town"])
        if not state["monsters"]:
            spawn_monsters(state, 2)
        move_monsters(state)
        if result == "lost":
            return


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
